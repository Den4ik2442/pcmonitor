#!/usr/bin/env python3
"""PC Monitor: локальная панель мониторинга.

Установка:  pip install psutil pystray pillow
Запуск:     python pc_monitor.py            (панель: http://127.0.0.1:8777)
            python pc_monitor.py --log log.csv   (+ запись истории в CSV)
Температуры на Windows: читает встроенная библиотека (папка lib, кладёт build_exe.bat),
запасной источник - веб-сервер LibreHardwareMonitor на порту 8085.
"""
import argparse
import collections
import csv
import json
import os
import platform
import re
import secrets
import shutil
import sqlite3
import sys
import socket
import subprocess
import threading
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from advice import GPU_HW, build_advice, fans_of, pick, val
from page import PAGE

try:
    import psutil
except ImportError:
    raise SystemExit("Не найден psutil. Установи: pip install psutil")

VERSION = "1.3"
IDLE_INTERVAL = 6.0  # когда панель никто не смотрит
panel_seen = threading.Event()
last_view = -1e9
LHM_URL = "http://127.0.0.1:8085/data.json"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

state = {}
static_info = {}
TOKEN = secrets.token_urlsafe(24)  # без него завершить процесс нельзя (защита от чужих сайтов)
CRITICAL = {"system", "registry", "smss.exe", "csrss.exe", "wininit.exe", "winlogon.exe",
            "services.exe", "lsass.exe", "svchost.exe", "fontdrvhost.exe", "dwm.exe",
            "memory compression", "secure system"}
# защита компьютера: завершать эти процессы через панель нельзя
PROTECTED = {"msmpeng.exe", "nissrv.exe", "securityhealthservice.exe", "securityhealthsystray.exe",
             "msseces.exe", "mpdefendercoreservice.exe", "sgrmbroker.exe", "audiodg.exe", "explorer.exe",
             "taskhostw.exe", "sihost.exe", "ctfmon.exe", "searchindexer.exe", "spoolsv.exe", "lsm.exe"}
kill_lock = threading.Lock()
last_kill = [0.0]
lock = threading.Lock()


APP_DIR = os.path.dirname(os.path.abspath(sys.argv[0] if getattr(sys, "frozen", False) else __file__))


def on_removable(path):
    """Лежит ли программа на съёмном диске (флешка)."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        return ctypes.windll.kernel32.GetDriveTypeW(os.path.splitdrive(path)[0] + "\\") == 2
    except Exception:
        return False


def pick_data_dir():
    """Портативный режим: данные рядом с программой, если она на флешке или рядом лежит файл portable.txt."""
    portable = os.path.exists(os.path.join(APP_DIR, "portable.txt")) or on_removable(APP_DIR)
    if portable:
        folder = os.path.join(APP_DIR, "PCMonitorData")
        try:
            os.makedirs(folder, exist_ok=True)
            probe = os.path.join(folder, ".write_test")
            with open(probe, "w") as f:
                f.write("1")
            os.remove(probe)
            return folder, True
        except OSError:
            pass  # флешка только для чтения: падаем на обычную папку
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~/.local/share")
    folder = os.path.join(base, "PCMonitor")
    os.makedirs(folder, exist_ok=True)
    return folder, False


DATA_DIR, PORTABLE = pick_data_dir()


def detect_os():
    """Какая система и что она умеет: программа подстраивается под это."""
    if os.name != "nt":
        return {"name": platform.system(), "build": 0, "storage": False, "tasks": False, "dotnet": False}
    build = getattr(sys.getwindowsversion(), "build", 0)
    major = getattr(sys.getwindowsversion(), "major", 0)
    minor = getattr(sys.getwindowsversion(), "minor", 0)
    if build >= 22000:
        name = "Windows 11"
    elif major >= 10:
        name = "Windows 10"
    elif (major, minor) == (6, 3):
        name = "Windows 8.1"
    elif (major, minor) == (6, 2):
        name = "Windows 8"
    elif (major, minor) == (6, 1):
        name = "Windows 7"
    else:
        name = f"Windows {major}.{minor}"
    dotnet = False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full") as key:
            dotnet = winreg.QueryValueEx(key, "Release")[0] >= 461808  # .NET Framework 4.7.2
    except OSError:
        pass
    # диагностика дисков и задачи планировщика через командлеты есть с Windows 8
    return {"name": name, "build": build, "storage": build >= 9200, "tasks": build >= 9200, "dotnet": dotnet}


OSI = detect_os()
DB = os.path.join(DATA_DIR, "history.db")
SETTINGS = os.path.join(DATA_DIR, "settings.json")
HISTORY_STEP = 30
tray = None
# имя: значение по умолчанию (True/False) или (по умолчанию, минимум, максимум)
SPEC = {
    "n_heat": True, "n_sensors": True, "n_load": True, "n_ram": True, "n_disk": True,
    "n_dtemp": True, "n_health": True, "sound": True,
    "cpu_temp": (85, 40, 110), "gpu_temp": (85, 40, 110), "disk_temp": (55, 30, 80),
    "cpu_load": (95, 50, 100), "cpu_minutes": (5, 1, 60), "ram_pct": (90, 50, 99),
    "disk_pct": (90, 50, 99), "interval": (2, 1, 10),
}
cfg = {k: v if isinstance(v, bool) else v[0] for k, v in SPEC.items()}
had_temps = False
recent = collections.deque(maxlen=300)  # (время, нагрузка CPU, температура CPU, температура GPU)
last_health = []
hot = {"cpu": 0, "gpu": 0}
last_alarm = -1e9
bucket = []


def log_error(text):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {text}"
    print(line)
    try:
        path = os.path.join(DATA_DIR, "errors.log")
        mode = "w" if os.path.exists(path) and os.path.getsize(path) > 500_000 else "a"
        with open(path, mode, encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def set_setting(key, value):
    """Проверяет значение и применяет его. False, если имя или значение неверны."""
    spec = SPEC.get(key)
    if spec is None:
        return False
    if isinstance(spec, bool):
        if not isinstance(value, bool):
            return False
        cfg[key] = value
        return True
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    if number != number:  # NaN
        return False
    cfg[key] = int(min(spec[2], max(spec[1], round(number))))
    return True


def save_settings():
    with open(SETTINGS, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)


def load_settings():
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            saved = json.load(f)
    except (OSError, ValueError):
        return
    if not isinstance(saved, dict):
        return
    saved = {{"cpu": "cpu_temp", "gpu": "gpu_temp"}.get(k, k): v for k, v in saved.items()}  # формат прошлых версий
    for key, value in saved.items():
        set_setting(key, value)


def reset_settings():
    for key, spec in SPEC.items():
        cfg[key] = spec if isinstance(spec, bool) else spec[0]
    save_settings()


def is_admin():
    if os.name != "nt":
        return False
    import ctypes
    return bool(safe(lambda: ctypes.windll.shell32.IsUserAnAdmin(), 0))


def max_temps(snap):
    found = {"cpu": [], "gpu": []}

    def add(kind, value):
        m = re.match(r"\s*(\d+(?:[.,]\d+)?)", str(value))
        if m and float(m.group(1).replace(",", ".")) > 0:
            found[kind].append(float(m.group(1).replace(",", ".")))

    for x in snap["sensors"]:
        if x["type"] != "Temperatures" or re.search("distance|limit|warning|critical|resolution", x["name"], re.I):
            continue
        if re.search("nvidia|geforce|radeon", x["hw"], re.I):
            add("gpu", x["value"])
        elif re.search("intel|amd|ryzen|xeon|pentium|celeron|coretemp|k10temp", x["hw"], re.I):
            add("cpu", x["value"])
    for g in snap["gpu"]:
        add("gpu", g["temp"])
    return {k: max(v) if v else None for k, v in found.items()}


def disk_temps(snap):
    """Самая высокая температура каждого накопителя."""
    models = [x.split(" · ")[0].lower() for x in static_info.get("Накопители", "").split("; ") if x]
    result = {}
    for x in snap["sensors"]:
        hw = x["hw"].lower()
        if x["type"] != "Temperatures" or re.search("distance|limit|warning|critical|resolution", x["name"], re.I):
            continue
        if not (any(m in hw or hw in m for m in models if hw) or re.search("ssd|hdd|nvme", hw)):
            continue
        m = re.match(r"\s*(\d+(?:[.,]\d+)?)", str(x["value"]))
        if m and float(m.group(1).replace(",", ".")) > 0:
            result[x["hw"]] = max(float(m.group(1).replace(",", ".")), result.get(x["hw"], 0))
    return result


def notify(title, text):
    try:
        if os.name == "nt" and cfg["sound"]:
            import winsound
            winsound.MessageBeep(winsound.MB_ICONHAND)
        if tray:
            tray.notify(text, title)
        else:
            print(title, text)
    except Exception as e:
        log_error(f"Уведомление: {e}")


def check_heat(snap):
    """Три замера подряд выше порога -> уведомление, не чаще раза в 2 минуты."""
    global last_alarm, had_temps
    limits = {"cpu": cfg["cpu_temp"], "gpu": cfg["gpu_temp"]}
    bad = []
    for kind, value in snap["temps"].items():
        hot[kind] = hot[kind] + 1 if value is not None and value >= limits[kind] else 0
        if hot[kind] >= 3:
            bad.append(f"{kind.upper()} {value:.0f} °C (порог {limits[kind]})")
    snap["alarm"] = ", ".join(bad)
    snap["settings"] = dict(cfg)
    if bad and cfg["n_heat"] and time.monotonic() - last_alarm > 120:
        last_alarm = time.monotonic()
        notify("Перегрев компьютера", snap["alarm"])
    # температуры были, а потом пропали: защита от перегрева тихо перестала работать
    now = time.monotonic()
    has = any(v is not None for v in snap["temps"].values())
    had_temps = had_temps or has
    lost = had_temps and not has
    if cfg["n_sensors"] and sustained("sensors", lost, 90, 3600, now):
        notify("Нет данных о температуре", "Датчики перестали отвечать. Запусти программу от администратора и перезапусти её")
    snap["temps_lost"] = bool(lost and now - high_since.get("sensors", now) >= 90)


high_since = {}
alerted = {}


def sustained(key, active, seconds, repeat, now):
    """True, если условие держится seconds секунд и об этом давно не сообщали."""
    if not active:
        high_since.pop(key, None)
        return False
    if now - high_since.setdefault(key, now) < seconds or now - alerted.get(key, -1e9) < repeat:
        return False
    alerted[key] = now
    return True


def check_load(snap):
    now = time.monotonic()
    top = max(snap["processes"], key=lambda p: p["cpu"], default=None)
    if cfg["n_load"] and sustained("cpu", snap["cpu"] >= cfg["cpu_load"], cfg["cpu_minutes"] * 60, 900, now):
        who = f", больше всех {top['name']} ({top['cpu']:.0f}%)" if top else ""
        notify("Процессор перегружен", f"Загрузка выше {cfg['cpu_load']}% уже {cfg['cpu_minutes']} мин{who}")
    if cfg["n_ram"] and sustained("ram", snap["mem"]["percent"] >= cfg["ram_pct"], 60, 900, now):
        big = max(snap["processes"], key=lambda p: p["mem"], default=None)
        who = f", больше всех {big['name']}" if big else ""
        notify("Память почти забита", f"Занято {snap['mem']['percent']:.0f}%{who}")
    for d in snap["disks"]:
        full = (d["percent"] >= cfg["disk_pct"] and d["total"] > 1024**3
                and d["fs"].upper() not in ("CDFS", "UDF", "SQUASHFS"))
        if cfg["n_disk"] and sustained("disk " + d["mount"], full, 0, 86400, now):
            notify("Диск почти полон", f"{d['mount']} заполнен на {d['percent']:.0f}%")
    for name, value in snap["disk_temps"].items():
        if cfg["n_dtemp"] and sustained("dtemp " + name, value >= cfg["disk_temp"], 60, 3600, now):
            notify("Диск перегрет", f"{name}: {value:.0f} °C (порог {cfg['disk_temp']})")


def summary(snap):
    g = snap["gpu"][0] if snap["gpu"] else {}
    gpu_name = g.get("name") or static_info.get("Видеокарта", "").split("; ")[0].split(" · ")[0]
    load = val(g.get("load")) if g else None
    if load is None:
        load = pick(snap, GPU_HW, "Load", "GPU Core")
    power = val(g.get("power")) if g else None
    if power is None:
        power = pick(snap, GPU_HW, "Powers", "Package|GPU")
    return {
        "cpu": {"name": static_info.get("Процессор (модель)", "").replace("(R)", "").replace("(TM)", ""),
                "temp": snap["temps"]["cpu"], "load": snap["cpu"], "freq": snap["freq"],
                "power": pick(snap, "intel|amd|ryzen|core", "Powers", "Package")},
        "gpu": {"name": gpu_name, "temp": snap["temps"]["gpu"], "load": load,
                "mem_used": val(g.get("mem_used")) if g else None, "mem_total": val(g.get("mem_total")) if g else None,
                "fan_pct": val(g.get("fan")) if g else None, "power": power},
        "fans": fans_of(snap),
        "disks": [{"name": n, "temp": v} for n, v in snap["disk_temps"].items()],
        "health": last_health,
    }


def make_advice(snap):
    return build_advice(snap, cfg, recent, last_health)


def analyze(snap):
    snap["advice"], snap["summary"], snap["warmup"] = [], {}, len(recent) < 20
    recent.append((time.monotonic(), snap["cpu"], snap["temps"]["cpu"], snap["temps"]["gpu"]))
    snap["summary"] = summary(snap)
    snap["advice"] = make_advice(snap)


def tray_text(snap):
    deg = lambda v: "" if v is None else f" · {v:.0f}°C"
    return (f"CPU {snap['cpu']:.0f}%{deg(snap['temps']['cpu'])}\n"
            f"GPU{deg(snap['temps']['gpu']) or ' · нет температуры'}\n"
            f"RAM {snap['mem']['percent']:.0f}%")


def update_tray(snap):
    if tray:
        tray.title = tray_text(snap)


HEALTH_PS = (
    "[Console]::OutputEncoding=[Text.Encoding]::UTF8; $ErrorActionPreference='SilentlyContinue'; "
    "Get-PhysicalDisk | ForEach-Object { $c = $_ | Get-StorageReliabilityCounter; "
    "[pscustomobject]@{name=$_.FriendlyName; type=\"$($_.MediaType)\"; health=\"$($_.HealthStatus)\"; "
    "size=$_.Size; temp=$c.Temperature; wear=$c.Wear; hours=$c.PowerOnHours; "
    "rerr=$c.ReadErrorsTotal; werr=$c.WriteErrorsTotal} } | ConvertTo-Json -Compress")


def disk_health():
    if os.name != "nt" or not OSI["storage"]:
        return []
    data = safe(lambda: json.loads(run(["powershell", "-NoProfile", "-Command", HEALTH_PS], 40)), [])
    return data if isinstance(data, list) else [data]


def health_watcher():
    global last_health
    time.sleep(30)
    while True:
        last_health = safe(disk_health, []) or []
        for d in last_health:
            if cfg["n_health"] and d.get("health") in ("Warning", "Unhealthy"):
                notify("Проблема с диском", f"{d.get('name')}: {d['health']}. Сделай копию важных файлов")
        time.sleep(6 * 3600)


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APPROVED = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved"


def startup_items():
    """Автозагрузка из реестра и папок. Только чтение."""
    if os.name != "nt":
        return []
    import winreg
    hkcu, hklm = winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE

    def values(root, path):
        out = []
        try:
            with winreg.OpenKey(root, path) as key:
                for i in range(winreg.QueryInfoKey(key)[1]):
                    out.append(winreg.EnumValue(key, i)[:2])
        except OSError:
            pass
        return out

    items = []

    def add(name, command, where, root, kind):
        flags = dict(values(root, APPROVED + "\\" + kind)).get(name)
        off = bool(flags) and flags[0] % 2 == 1
        items.append({"name": name, "command": command, "where": where, "enabled": not off})

    wow = r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run"
    for root, path, where, kind in ((hkcu, RUN_KEY, "Реестр: пользователь", "Run"),
                                    (hklm, RUN_KEY, "Реестр: все пользователи", "Run"),
                                    (hklm, wow, "Реестр: все (32 бит)", "Run32")):
        for name, command in values(root, path):
            add(name, str(command), where, root, kind)
    for env, root, where in (("APPDATA", hkcu, "Папка: пользователь"), ("PROGRAMDATA", hklm, "Папка: все пользователи")):
        folder = os.path.join(os.environ.get(env, ""), "Microsoft", "Windows", "Start Menu", "Programs", "Startup")
        for name in safe(lambda: os.listdir(folder), []):
            if name.lower() != "desktop.ini":
                add(name, os.path.join(folder, name), where, root, "StartupFolder")
    return items


def autostart_parts():
    if getattr(sys, "frozen", False):
        return sys.executable, "--no-browser"
    return sys.executable.replace("python.exe", "pythonw.exe"), f'"{os.path.abspath(__file__)}" --no-browser'


TASK_PS = r"""
$ErrorActionPreference = 'Stop'
$a = New-ScheduledTaskAction -Execute $env:PCM_EXE -Argument $env:PCM_ARGS
$t = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$p = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Highest
$s = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName PCMonitor -Action $a -Trigger $t -Principal $p -Settings $s -Force | Out-Null
"""


def task_call(cmd, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30,
                       encoding="utf-8", errors="replace", creationflags=NO_WINDOW,
                       env=dict(os.environ, **(env or {})))
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def autostart_enabled():
    """Автозапуск = задача планировщика с повышенными правами (запись в Run для таких программ Windows пропускает)."""
    return os.name == "nt" and safe(lambda: task_call(["schtasks", "/Query", "/TN", "PCMonitor"])[0], False)


def set_autostart(enable):
    """(успех, сообщение). Автозапуск = задача планировщика с повышенными правами."""
    if os.name != "nt":
        return False, "Автозапуск доступен только в Windows"
    if enable and on_removable(APP_DIR):
        return False, "С флешки автозапуск не включается: после её извлечения он перестанет работать. Скопируй программу на диск ПК"
    try:
        if not enable:
            ok, out = task_call(["schtasks", "/Delete", "/TN", "PCMonitor", "/F"])
            ok = ok or not autostart_enabled()
            text = "Автозапуск выключен"
        else:
            exe, args = autostart_parts()
            if OSI["tasks"]:
                ok, out = task_call(["powershell", "-NoProfile", "-Command", TASK_PS], {"PCM_EXE": exe, "PCM_ARGS": args})
            else:  # Windows 7: командлетов планировщика нет, берём schtasks
                ok, out = task_call(["schtasks", "/Create", "/TN", "PCMonitor", "/SC", "ONLOGON", "/RL", "HIGHEST",
                                     "/TR", f'"{exe}" {args}', "/F"])
            text = "Автозапуск включен"
            if ok:  # старая запись из прошлых версий больше не нужна
                import winreg
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
                    safe(lambda: winreg.DeleteValue(key, "PCMonitor"))
        if not ok:
            raise OSError(out)
        return True, text
    except (OSError, subprocess.SubprocessError) as e:
        log_error(f"Автозапуск: {e}")
        return False, "Не удалось изменить автозапуск. Запусти программу от имени администратора"


def toggle_autostart():
    notify("PC Monitor", set_autostart(not autostart_enabled())[1])


def clear_history():
    con = db()
    try:
        with con:
            con.execute("DELETE FROM h")
    finally:
        con.close()
    bucket.clear()


def db():
    con = sqlite3.connect(DB, timeout=5)
    con.execute("CREATE TABLE IF NOT EXISTS h (t REAL, cpu REAL, ram REAL, tcpu REAL, tgpu REAL, net REAL, top TEXT)")
    return con


def save_history(snap):
    """Раз в 30 секунд: средняя нагрузка и максимальные температуры. Хранятся сутки."""
    now = time.time()
    top = max(snap["processes"], key=lambda p: p["cpu"], default=None)
    bucket.append((now, snap["cpu"], snap["mem"]["percent"], snap["temps"]["cpu"], snap["temps"]["gpu"],
                   snap["net"]["down"], top["cpu"] if top else 0, top["name"] if top else ""))
    if now - bucket[0][0] < HISTORY_STEP:
        return
    cols = list(zip(*bucket))
    avg = lambda v: round(sum(v) / len(v), 1)
    peak = lambda v: max((x for x in v if x is not None), default=None)
    busiest = max(bucket, key=lambda r: r[6])
    row = (now, avg(cols[1]), avg(cols[2]), peak(cols[3]), peak(cols[4]), avg(cols[5]), busiest[7])
    bucket.clear()
    con = db()
    try:
        with con:
            con.execute("INSERT INTO h VALUES (?,?,?,?,?,?,?)", row)
            con.execute("DELETE FROM h WHERE t < ?", (now - 86400,))
    finally:
        con.close()


def read_history():
    con = db()
    try:
        return con.execute("SELECT * FROM h WHERE t >= ? ORDER BY t", (time.time() - 86400,)).fetchall()
    finally:
        con.close()


def safe(fn, default=None):
    try:
        return fn()
    except Exception:
        return default


def run(cmd, timeout=15):
    return subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=timeout,
                          encoding="utf-8", errors="replace",
                          creationflags=NO_WINDOW).stdout.strip()


def collect_static():
    """Сведения о железе и ОС, собираются один раз."""
    info = {
        "Компьютер": socket.gethostname(),
        "ОС": f"{OSI['name']} ({platform.version()})",
        "Архитектура": platform.machine(),
        "Процессор": platform.processor(),
        "Ядра / потоки": f"{psutil.cpu_count(False)} / {psutil.cpu_count()}",
        "Включен с": time.strftime("%d.%m.%Y %H:%M", time.localtime(psutil.boot_time())),
    }
    if os.name == "nt":
        queries = {
            "Процессор (модель)": ("Win32_Processor", ["Name"]),
            "Материнская плата": ("Win32_BaseBoard", ["Manufacturer", "Product"]),
            "BIOS": ("Win32_BIOS", ["Manufacturer", "SMBIOSBIOSVersion"]),
            "Видеокарта": ("Win32_VideoController", ["Name", "DriverVersion"]),
            "Планки памяти": ("Win32_PhysicalMemory", ["Manufacturer", "PartNumber", "Speed", "Capacity"]),
            "Накопители": ("Win32_DiskDrive", ["Model", "Size", "Status"]),
        }
        for title, (cls, fields) in queries.items():
            ps = ("[Console]::OutputEncoding=[Text.Encoding]::UTF8; "
                  f"Get-CimInstance {cls} | Select-Object {','.join(fields)} | ConvertTo-Json -Compress")
            data = safe(lambda: json.loads(run(["powershell", "-NoProfile", "-Command", ps])))
            if not data:
                continue
            rows = data if isinstance(data, list) else [data]
            lines = []
            for row in rows:
                parts = []
                for f in fields:
                    v = row.get(f)
                    if v is None:
                        continue
                    if f in ("Size", "Capacity"):
                        v = f"{int(v) / 1024**3:.0f} ГБ"
                    if f == "Speed":
                        v = f"{v} МГц"
                    parts.append(str(v).strip())
                lines.append(" · ".join(parts))
            info[title] = "; ".join(lines)
    return info


def lhm_sensors():
    """Датчики из LibreHardwareMonitor: температуры, вентиляторы, напряжения и т.д."""
    with urllib.request.urlopen(LHM_URL, timeout=1.5) as r:
        root = json.load(r)
    out = []

    def walk(node, path):
        children = node.get("Children") or []
        if not children and node.get("Value"):
            out.append({"hw": " / ".join(path[2:-1]), "type": path[-1] if path else "",
                        "name": node.get("Text", ""), "value": node["Value"],
                        "max": node.get("Max", "")})
        for child in children:
            walk(child, path + [node.get("Text", "")])

    walk(root, [])
    return out


# ---------- встроенные датчики (LibreHardwareMonitorLib.dll внутри exe, без отдельной программы) ----------
BUILTIN_PS = r"""
param($lib)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -Path (Join-Path $lib 'LibreHardwareMonitorLib.dll')
$c = New-Object LibreHardwareMonitor.Hardware.Computer
$c.IsCpuEnabled = $true; $c.IsGpuEnabled = $true; $c.IsMotherboardEnabled = $true
$c.IsControllerEnabled = $true; $c.IsStorageEnabled = $true; $c.IsMemoryEnabled = $true
$c.Open()
$units = @{Temperature='°C'; Fan='RPM'; Load='%'; Clock='MHz'; Voltage='V'; Power='W'; Control='%'; Level='%'; Data='GB'}
$types = @{Temperature='Temperatures'; Fan='Fans'; Load='Load'; Clock='Clocks'; Voltage='Voltages'; Power='Powers'; Control='Controls'; Level='Levels'; Data='Data'}
function Esc($t) { ([string]$t).Replace('\', '\\').Replace('"', '\"') }
function Walk($hw, $path, $out) {
  $hw.Update()
  $p = if ($path) { $path + ' / ' + $hw.Name } else { $hw.Name }
  foreach ($s in $hw.Sensors) {
    if ($s.Value -eq $null) { continue }
    $k = [string]$s.SensorType
    $u = $units[$k]; $t = $types[$k]
    if (-not $t) { $t = $k }
    $v = ([double]$s.Value).ToString('0.0', [Globalization.CultureInfo]::InvariantCulture) + ' ' + $u
    $m = ''
    if ($s.Max -ne $null) { $m = ([double]$s.Max).ToString('0.0', [Globalization.CultureInfo]::InvariantCulture) + ' ' + $u }
    [void]$out.Add('{"hw":"' + (Esc $p) + '","type":"' + $t + '","name":"' + (Esc $s.Name) + '","value":"' + (Esc $v) + '","max":"' + (Esc $m) + '"}')
  }
  foreach ($sub in $hw.SubHardware) { Walk $sub $p $out }
}
while ($true) {
  $out = New-Object System.Collections.ArrayList
  foreach ($h in $c.Hardware) { Walk $h '' $out }
  [Console]::Out.WriteLine('[' + ($out -join ',') + ']')
  [Console]::Out.Flush()
  Start-Sleep -Milliseconds 1500
}
"""

builtin = {"rows": [], "t": -1e9, "proc": None, "error": ""}


def lib_dir():
    """Папка с LibreHardwareMonitorLib.dll: внутри exe, рядом с ним или рядом со скриптом."""
    here = os.path.dirname(os.path.abspath(sys.argv[0] if getattr(sys, "frozen", False) else __file__))
    for base in (getattr(sys, "_MEIPASS", None), here):
        if base and os.path.isfile(os.path.join(base, "lib", "LibreHardwareMonitorLib.dll")):
            return os.path.join(base, "lib")
    return None


def builtin_loop(lib):
    script = os.path.join(DATA_DIR, "sensors.ps1")
    with open(script, "w", encoding="utf-8-sig") as f:
        f.write(BUILTIN_PS)
    cmd = ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
           "-File", script, "-lib", lib]
    flags = 0x08000000 if os.name == "nt" else 0  # CREATE_NO_WINDOW
    failures = 0
    while True:
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    creationflags=flags)
            builtin["proc"] = proc
            for raw in proc.stdout:
                try:
                    rows = json.loads(raw.decode("utf-8", "replace"))
                except ValueError:
                    continue
                builtin.update(rows=rows, t=time.monotonic(), error="")
                failures = 0
            err = (proc.stderr.read() or b"").decode("utf-8", "replace").strip()
            if err:
                builtin["error"] = err[:500]
                log_error("Встроенные датчики: " + err[:500])
        except Exception as e:
            builtin["error"] = str(e)
            log_error(f"Встроенные датчики: {e}")
        failures += 1
        if failures >= 3:
            return  # не получается: остаёмся на запасных источниках
        time.sleep(5)


def start_builtin():
    if os.name != "nt":
        return
    lib = lib_dir()
    if lib and not OSI["dotnet"]:
        log_error("Встроенные датчики: нужен .NET Framework 4.7.2 или новее, его нет в этой системе")
    elif lib:
        threading.Thread(target=builtin_loop, args=(lib,), daemon=True).start()
    else:
        log_error("Встроенные датчики: папка lib с LibreHardwareMonitorLib.dll не найдена")


def stop_builtin():
    proc = builtin.get("proc")
    if proc and proc.poll() is None:
        try:
            proc.kill()
        except Exception:
            pass


def builtin_sensors():
    if time.monotonic() - builtin["t"] > 10:
        return []
    return builtin["rows"]


def sensors():
    mine = builtin_sensors()
    if any(x["type"] == "Temperatures" for x in mine):
        return mine, "встроенные"
    found = safe(lhm_sensors)
    if found:
        return found, "LibreHardwareMonitor (запасной)"
    if mine:
        return mine, "встроенные"
    out = []
    # Linux: psutil умеет читать датчики сам
    for chip, items in (safe(lambda: psutil.sensors_temperatures(), {}) or {}).items():
        for i, t in enumerate(items):
            out.append({"hw": chip, "type": "Temperatures", "name": t.label or f"#{i + 1}",
                        "value": f"{t.current:.1f} °C", "max": ""})
    return out, "psutil" if out else ""


def nvidia_query():
    if not shutil.which("nvidia-smi"):
        return []
    fields = "name,temperature.gpu,utilization.gpu,memory.used,memory.total,fan.speed,power.draw"
    text = safe(lambda: run(["nvidia-smi", f"--query-gpu={fields}",
                             "--format=csv,noheader,nounits"], 5), "")
    result = []
    for line in (text or "").splitlines():
        v = [x.strip() for x in line.split(",")]
        if len(v) == 7:
            result.append(dict(zip(["name", "temp", "load", "mem_used", "mem_total", "fan", "power"], v)))
    return result


nv_cache = {"t": -1e9, "v": []}


def nvidia():
    if time.monotonic() - nv_cache["t"] > 10:
        nv_cache.update(t=time.monotonic(), v=nvidia_query())
    return nv_cache["v"]


def processes(prev_io, dt):
    cpus = psutil.cpu_count() or 1
    result, new_io = [], {}
    attrs = ["pid", "name", "username", "status", "num_threads", "memory_info", "create_time", "exe"]
    for p in psutil.process_iter(attrs):
        i = p.info
        if i["pid"] == 0:  # "Бездействие системы" только путает
            continue
        cpu = safe(lambda: p.cpu_percent(None), 0.0) / cpus
        io = safe(p.io_counters)
        speed = None
        if io:
            key = (i["pid"], i["create_time"])
            total = io.read_bytes + io.write_bytes
            new_io[key] = total
            if key in prev_io:
                speed = max(0, total - prev_io[key]) / dt
        result.append({
            "pid": i["pid"], "name": i["name"] or "?", "user": i["username"] or "",
            "status": i["status"] or "", "threads": i["num_threads"] or 0,
            "mem": i["memory_info"].rss if i["memory_info"] else 0,
            "cpu": round(cpu, 1), "io": speed, "created": i["create_time"], "exe": i["exe"] or "",
        })
    return result, new_io


def connections():
    names = {}
    result = []
    for c in safe(lambda: psutil.net_connections("inet"), []) or []:
        if c.status not in ("ESTABLISHED", "LISTEN"):
            continue
        if c.pid and c.pid not in names:
            names[c.pid] = safe(lambda: psutil.Process(c.pid).name(), "?")
        result.append({
            "proc": names.get(c.pid, ""), "pid": c.pid or "",
            "local": f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else "",
            "remote": f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else "",
            "status": c.status,
        })
    return result


def disks():
    result = []
    for part in psutil.disk_partitions():
        u = safe(lambda: psutil.disk_usage(part.mountpoint))
        if u:
            result.append({"mount": part.mountpoint, "fs": part.fstype,
                           "used": u.used, "total": u.total, "percent": u.percent})
    return result


def safe_step(title, fn, *args):
    try:
        fn(*args)
    except Exception as e:
        log_error(f"{title}: {e}")


def sampler(log_path):
    prev_io, prev_net, prev_disk = {}, psutil.net_io_counters(), safe(psutil.disk_io_counters)
    prev_t = time.monotonic()
    psutil.cpu_percent(percpu=True)
    while True:
        time.sleep(cfg["interval"])
        idle = time.monotonic() - last_view > 5 and not log_path
        if idle:
            panel_seen.clear()
            panel_seen.wait(max(0.0, IDLE_INTERVAL - cfg["interval"]))  # открытие панели будит сразу
            idle = time.monotonic() - last_view > 5
        try:
            now = time.monotonic()
            dt, prev_t = now - prev_t, now
            cores = psutil.cpu_percent(percpu=True)
            mem, swap = psutil.virtual_memory(), psutil.swap_memory()
            net, dio = psutil.net_io_counters(), safe(psutil.disk_io_counters)
            procs, prev_io = processes(prev_io, dt)
            sens, source = sensors()
            freq, bat = safe(psutil.cpu_freq), safe(psutil.sensors_battery)
            snap = {
                "cpu": round(sum(cores) / len(cores), 1), "cores": cores,
                "freq": freq.current if freq else None,
                "mem": {"percent": mem.percent, "used": mem.total - mem.available, "total": mem.total},
                "swap": {"percent": swap.percent, "used": swap.used, "total": swap.total},
                "net": {"down": (net.bytes_recv - prev_net.bytes_recv) / dt,
                        "up": (net.bytes_sent - prev_net.bytes_sent) / dt},
                "disk_io": {"read": (dio.read_bytes - prev_disk.read_bytes) / dt,
                            "write": (dio.write_bytes - prev_disk.write_bytes) / dt}
                           if dio and prev_disk else None,
                "battery": {"percent": round(bat.percent), "plugged": bat.power_plugged} if bat else None,
                "uptime": time.time() - psutil.boot_time(),
                "disks": disks(), "gpu": nvidia(), "sensors": sens, "sensor_source": source,
                "processes": procs, "connections": [] if idle else connections(),
            }
            prev_net, prev_disk = net, dio
            snap["temps"] = max_temps(snap)
            snap["disk_temps"] = disk_temps(snap)
            check_heat(snap)
            safe_step("Уведомления", check_load, snap)
            safe_step("Советы", analyze, snap)
            safe_step("Подсказка в трее", update_tray, snap)
            with lock:
                state.clear()
                state.update(snap)
            safe_step("История", save_history, snap)
            if log_path:
                write_log(log_path, snap)
        except Exception as e:
            log_error(f"Сбор данных: {e}")


def write_log(path, s):
    new = not os.path.exists(path)
    temps = [f"{x['hw']} {x['name']}={x['value']}" for x in s["sensors"] if x["type"] == "Temperatures"]
    top = max(s["processes"], key=lambda p: p["cpu"], default=None)
    with open(path, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
        w = csv.writer(f, delimiter=";")
        if new:
            w.writerow(["время", "cpu_%", "ram_%", "прием_байт_с", "отдача_байт_с",
                        "топ_процесс", "топ_cpu_%", "температуры"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), s["cpu"], s["mem"]["percent"],
                    round(s["net"]["down"]), round(s["net"]["up"]),
                    top["name"] if top else "", top["cpu"] if top else "", " | ".join(temps)])




def confirm_native(title, text):
    """Подтверждение в окне Windows. Окно администратора недоступно обычным программам (UIPI),
    поэтому чужой код не может нажать «Да» за пользователя."""
    if os.name != "nt":
        return True
    try:
        import ctypes
        # YESNO | ICONWARNING | DEFBUTTON2 | SETFOREGROUND | TOPMOST
        return ctypes.windll.user32.MessageBoxW(0, text, title, 0x4 | 0x30 | 0x100 | 0x10000 | 0x40000) == 6
    except Exception as e:
        log_error(f"Окно подтверждения: {e}")
        return False


def kill_process(pid, created):
    if not kill_lock.acquire(blocking=False):
        return False, "Подтверждение уже открыто"
    try:
        return kill_process_locked(pid, created)
    finally:
        kill_lock.release()


def kill_process_locked(pid, created):
    if time.monotonic() - last_kill[0] < 2:
        return False, "Слишком часто: подожди пару секунд"
    try:
        p = psutil.Process(pid)
        # PID мог достаться другому процессу, пока пользователь подтверждал
        if abs(p.create_time() - created) > 0.01:
            return False, "Этот процесс уже закрылся"
        own = {os.getpid()}
        parent = psutil.Process().parent()
        if parent and parent.name() == psutil.Process().name():
            own.add(parent.pid)  # у onefile .exe два процесса
        if pid in own:
            return False, "Это сама программа мониторинга: закрой ее окно"
        name = p.name()
        if pid <= 4 or name.lower() in CRITICAL:
            return False, "Системный процесс: завершать нельзя, Windows может упасть"
        if name.lower() in PROTECTED:
            return False, "Защищённый процесс (антивирус или оболочка Windows): через панель его не завершить"
        if is_admin() and not confirm_native("PC Monitor", f"Завершить процесс {name} (PID {pid})?\n\nНесохранённые данные в нём пропадут."):
            return False, "Отменено"
        last_kill[0] = time.monotonic()
        log_error(f"Завершён процесс {name} (PID {pid}) по запросу из панели")
        p.kill()
        p.wait(3)
        return True, f"{name} завершен"
    except psutil.NoSuchProcess:
        return False, "Этот процесс уже закрылся"
    except psutil.AccessDenied:
        return False, "Нет доступа: запусти программу от имени администратора"
    except psutil.TimeoutExpired:
        return False, "Процесс не завершился за 3 секунды"
    except Exception as e:
        return False, f"Ошибка: {e}"


class Handler(BaseHTTPRequestHandler):
    def send(self, body, ctype="application/json", code=200):
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        except OSError:
            pass  # браузер закрыл вкладку, не дождавшись ответа

    def local(self):
        # Принимаем только локальные имена: защита от чтения данных чужими сайтами
        return (self.headers.get("Host") or "").rsplit(":", 1)[0] in ("127.0.0.1", "localhost")

    def do_POST(self):
        token = (self.headers.get("X-Token") or "").encode()
        routes = ("/kill", "/settings", "/reset-settings", "/test-notify", "/autostart", "/clear-history")
        if not self.local() or self.path not in routes or not secrets.compare_digest(token, TOKEN.encode()):
            return self.send_error(403)
        origin = self.headers.get("Origin")
        port = self.server.server_address[1]
        if origin and origin not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
            return self.send_error(403)
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            if self.path == "/kill":
                ok, message = kill_process(int(req["pid"]), float(req["created"]))
            elif self.path == "/settings":
                ok = all([set_setting(k, v) for k, v in req.items()])
                save_settings()
                message = "Сохранено" if ok else "Часть значений не принята"
            elif self.path == "/reset-settings":
                reset_settings()
                ok, message = True, "Настройки сброшены"
            elif self.path == "/test-notify":
                notify("PC Monitor", "Уведомления работают")
                ok, message = True, "Уведомление отправлено"
            elif self.path == "/autostart":
                ok, message = set_autostart(bool(req["enable"]))
            else:
                clear_history()
                ok, message = True, "История очищена"
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.send_error(400)
        except Exception as e:
            log_error(f"{self.path}: {e}")
            ok, message = False, "Ошибка, подробности в errors.log"
        self.send(json.dumps({"ok": ok, "message": message, "settings": cfg}).encode())

    def do_GET(self):
        global last_view
        if not self.local():
            return self.send_error(403)
        if self.path == "/":
            return self.send(PAGE.replace("__TOKEN__", TOKEN).encode(), "text/html; charset=utf-8")
        if self.path == "/api":
            last_view = time.monotonic()
            panel_seen.set()
            with lock:
                body = {"data": state, "info": static_info,
                        "meta": {"version": VERSION, "data_dir": DATA_DIR, "admin": is_admin(), "settings": cfg,
                         "portable": PORTABLE, "os": OSI["name"], "builtin": bool(builtin["rows"])}}
            return self.send(json.dumps(body).encode())
        if self.path == "/autostart":
            body = {"enabled": autostart_enabled(), "supported": os.name == "nt"}
        elif self.path == "/health":
            body = safe(disk_health, [])
        elif self.path == "/startup":
            body = safe(startup_items, [])
        elif self.path == "/history":
            body = read_history()
        else:
            return self.send_error(404)
        self.send(json.dumps(body).encode())

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    # на Windows иначе две копии могут занять один порт
    allow_reuse_address = os.name != "nt"


def already_running():
    if os.name != "nt":
        return False  # здесь вторую копию остановит занятый порт
    import ctypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.restype = ctypes.c_void_p
    already_running.handle = kernel.CreateMutexW(None, False, "Local\\PCMonitorSingleInstance")
    # 183: уже существует; 5: запущена копия от администратора
    return ctypes.get_last_error() in (183, 5)


def make_tray(url, server):
    try:
        import pystray
        from PIL import Image, ImageDraw
        image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(image)
        d.rounded_rectangle((2, 2, 62, 62), 14, fill=(43, 95, 217))
        d.line([(9, 36), (21, 36), (28, 18), (37, 48), (44, 31), (55, 31)], fill="white", width=5)
        menu = pystray.Menu(
            pystray.MenuItem("Запускать вместе с Windows", lambda: toggle_autostart(),
                             checked=lambda item: autostart_enabled(), visible=os.name == "nt"),
            pystray.MenuItem("Открыть панель", lambda: webbrowser.open(url), default=True),
            pystray.MenuItem("Проверить уведомление", lambda: notify("PC Monitor", "Уведомления работают")),
            pystray.MenuItem("Выход", lambda icon: icon.stop()))
        return pystray.Icon("PCMonitor", image, "PC Monitor", menu)
    except Exception as e:
        log_error(f"Значок в трее недоступен: {e}")
        return None


def main():
    global tray
    ap = argparse.ArgumentParser(description="Мониторинг компьютера")
    ap.add_argument("--port", type=int, default=8777)
    ap.add_argument("--log", help="CSV-файл для записи истории")
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    url = f"http://127.0.0.1:{args.port}"
    server = None
    if not already_running():
        try:
            server = Server(("127.0.0.1", args.port), Handler)
        except OSError as e:
            log_error(f"Порт {args.port} занят: {e}")
    if server is None:
        # вторая копия: просто показываем панель уже запущенной
        if not args.no_browser:
            webbrowser.open(url)
        return
    load_settings()
    start_builtin()
    tray = make_tray(url, server)
    threading.Thread(target=lambda: static_info.update(collect_static()), daemon=True).start()
    threading.Thread(target=sampler, args=(args.log,), daemon=True).start()
    threading.Thread(target=health_watcher, daemon=True).start()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print("Панель:", url, "(остановить: Ctrl+C)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        if tray:
            try:
                tray.run()  # до пункта "Выход"
                return
            except Exception as e:
                log_error(f"Трей: {e}")
                tray = None
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
    finally:
        stop_builtin()
        server.shutdown()


if __name__ == "__main__":
    main()

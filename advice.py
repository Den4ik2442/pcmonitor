"""Советы: только из измеренных данных. Чистые функции без состояния, их легко проверять тестами."""
import re
import time


def val(v):
    m = re.match(r"\s*(-?\d+(?:[.,]\d+)?)", str(v))
    return float(m.group(1).replace(",", ".")) if m else None


def pick(snap, hw, typ, name):
    for x in snap["sensors"]:
        if x["type"] == typ and re.search(hw, x["hw"], re.I) and re.search(name, x["name"], re.I):
            v = val(x["value"])
            if v is not None:
                return v
    return None


GPU_HW = "nvidia|geforce|radeon"


def fans_of(snap):
    out = []
    for x in snap["sensors"]:
        rpm = val(x["value"]) if x["type"] == "Fans" else None
        if rpm is None:
            continue
        top = val(x["max"])
        if rpm == 0 and not top:
            continue  # вентилятор не подключен
        out.append({"name": x["name"], "hw": x["hw"], "rpm": rpm, "max": top,
                    "gpu": bool(re.search(GPU_HW, x["hw"], re.I))})
    return out


def median(values):
    values = sorted(values)
    return values[len(values) // 2]


def build_advice(snap, cfg, recent, last_health):
    """Советы только из измеренных данных: у каждого есть цифры, на которых он основан."""
    out = []
    now = time.monotonic()
    rows = [r for r in recent if now - r[0] <= 300]
    tcpu, tgpu, load = snap["temps"]["cpu"], snap["temps"]["gpu"], snap["cpu"]
    fans = [f for f in fans_of(snap) if not f["gpu"]]
    gpu = snap["summary"]["gpu"]

    def add(level, key, title, facts, why, todo):
        out.append({"level": level, "id": key, "title": title, "facts": facts, "why": why, "todo": todo})

    if tcpu is None and tgpu is None:
        add("info", "nodata", "Нет данных о температуре", [],
            "Без датчиков программа не видит перегрев и не может дать советы по охлаждению.",
            ["Запусти программу от администратора (ПКМ → от имени администратора)", "Проверь на вкладке «Датчики» и в файле errors.log, почему датчики не читаются"])

    idle = [r[2] for r in rows if r[1] < 15 and r[2] is not None]
    if len(idle) >= 15 and median(idle) >= 60:
        add("warn", "cpu_idle_hot", "Процессор греется без нагрузки",
            [f"{median(idle):.0f} °C при нагрузке меньше 15%", "за последние 5 минут"],
            "В простое процессор обычно держится на 30–50 °C. Если выше, охлаждение справляется хуже, чем должно.",
            ["Проверь, что вентилятор кулера вращается", "Почисти радиатор и корпус от пыли",
             "Если компьютеру больше 3–4 лет, замени термопасту", "Проверь, что обдув корпуса ничем не закрыт"])

    if tcpu is not None and tcpu >= cfg["cpu_temp"]:
        add("bad", "cpu_hot", "Процессор перегрет",
            [f"{tcpu:.0f} °C (порог {cfg['cpu_temp']} °C)", f"нагрузка {load:.0f}%"],
            "При такой температуре процессор снижает частоту, а компьютер может выключиться.",
            ["Сними нагрузку: закрой тяжёлые программы", "Проверь вентилятор и почисти радиатор от пыли",
             "Проверь, что кулер плотно прижат, при необходимости замени термопасту"])
    elif tcpu is not None and tcpu >= cfg["cpu_temp"] - 10 and load >= 50:
        add("warn", "cpu_warm", "Процессор сильно нагрет под нагрузкой",
            [f"{tcpu:.0f} °C при нагрузке {load:.0f}%"],
            "Это ещё допустимо, но запаса до порога мало.",
            ["Следи за температурой в долгих нагрузках (игры, рендер)", "Почисти пыль, проверь обороты вентилятора"])

    if tcpu is not None and tcpu >= 70 and fans:
        f = next((x for x in fans if re.search("cpu", x["name"], re.I)), max(fans, key=lambda x: x["rpm"]))
        if f["rpm"] == 0:
            add("bad", "fan_stopped", "Вентилятор процессора не вращается",
                [f"{f['name']}: 0 об/мин при {tcpu:.0f} °C"],
                "Процессор остаётся без обдува.",
                ["Выключи компьютер и проверь, не застрял ли вентилятор и подключён ли он", "Замени вентилятор, если не крутится"])
        elif f["rpm"] < 1000 or (f["max"] and f["rpm"] < 0.5 * f["max"]):
            add("warn", "fan_slow", "Вентилятор процессора крутится медленно при высокой температуре",
                [f"{f['name']}: {f['rpm']:.0f} об/мин при {tcpu:.0f} °C"],
                "Обороты не растут вместе с температурой: кривая вентилятора слишком мягкая или вентилятор изношен.",
                ["Открой BIOS (Del или F2 при включении), раздел Smart Fan или Hardware Monitor, и сделай кривую круче",
                 "Если обороты не меняются совсем, проверь подключение и состояние вентилятора"])
    elif tcpu is not None and tcpu >= cfg["cpu_temp"] - 10 and not fans:
        add("info", "nofan", "Нет данных об оборотах вентилятора",
            [f"процессор {tcpu:.0f} °C"], "Программа не видит датчик оборотов, поэтому не может проверить, справляется ли вентилятор.",
            ["Проверь обороты в BIOS (Hardware Monitor)"])

    if tgpu is not None and tgpu >= cfg["gpu_temp"]:
        add("bad", "gpu_hot", "Видеокарта перегрета", [f"{tgpu:.0f} °C (порог {cfg['gpu_temp']} °C)"],
            "При перегреве видеокарта снижает частоты, в играх появляются просадки и сбои.",
            ["Почисти радиатор и вентиляторы видеокарты от пыли", "Улучши обдув корпуса", "Снизь графику или ограничь FPS"])
    elif tgpu is not None and tgpu >= cfg["gpu_temp"] - 8:
        add("warn", "gpu_warm", "Видеокарта сильно нагрета", [f"{tgpu:.0f} °C"],
            "Запас до порога небольшой.", ["Проверь обдув корпуса и пыль на радиаторе видеокарты"])
    if tgpu is not None and tgpu >= 75 and gpu["fan_pct"] is not None and gpu["fan_pct"] < 40:
        add("warn", "gpu_fan_low", "Вентилятор видеокарты крутится слабо при высокой температуре",
            [f"{gpu['fan_pct']:.0f}% оборотов при {tgpu:.0f} °C"],
            "Кривая вентиляторов видеокарты слишком мягкая.",
            ["Подними кривую в MSI Afterburner (вкладка Fan) или в утилите производителя"])
    if tgpu is not None and tgpu >= 60 and gpu["load"] is not None and gpu["load"] < 10:
        add("warn", "gpu_idle_hot", "Видеокарта греется без нагрузки",
            [f"{tgpu:.0f} °C при загрузке {gpu['load']:.0f}%"],
            "В простое видеокарта обычно холоднее 50 °C.",
            ["Проверь, что вентиляторы вращаются", "Закрой программы, использующие видеокарту (браузер, игры)"])

    for name, value in snap["disk_temps"].items():
        if value >= cfg["disk_temp"]:
            add("warn", "disk_hot_" + name, "Диск перегрет", [f"{name}: {value:.0f} °C (порог {cfg['disk_temp']} °C)"],
                "Горячий диск изнашивается быстрее.", ["Улучши обдув зоны дисков", "Не ставь жёсткие диски вплотную друг к другу"])
    for d in last_health:
        if d.get("health") in ("Warning", "Unhealthy"):
            add("bad", "health_" + str(d.get("name")), "Windows считает диск неисправным",
                [f"{d.get('name')}: {d['health']}"], "Диск может отказать в любой момент.",
                ["Сразу скопируй важные файлы на другой носитель", "Проверь диск в CrystalDiskInfo"])
        elif d.get("wear") is not None and d["wear"] >= 80:
            add("warn", "wear_" + str(d.get("name")), "Сильный износ SSD", [f"{d.get('name')}: износ {d['wear']}%"],
                "Ресурс записи почти исчерпан.", ["Сделай копию важных данных", "Планируй замену диска"])
    for d in snap["disks"]:
        if d["percent"] >= cfg["disk_pct"] and d["total"] > 1024**3 and d["fs"].upper() not in ("CDFS", "UDF", "SQUASHFS"):
            add("warn", "full_" + d["mount"], "Диск почти заполнен", [f"{d['mount']}: {d['percent']:.0f}%"],
                "Мало свободного места замедляет систему и обновления.",
                ["Удали ненужное или перенеси файлы", "Очисти диск через «Параметры → Память»"])

    if snap["mem"]["percent"] >= 85:
        big = max(snap["processes"], key=lambda p: p["mem"], default=None)
        add("warn", "ram", "Память почти забита",
            [f"занято {snap['mem']['percent']:.0f}%"] + ([f"больше всех: {big['name']} ({big['mem'] / 1024**2:.0f} МБ)"] if big else []),
            "Когда память кончается, Windows уходит в файл подкачки и всё тормозит.",
            ["Закрой лишние программы и вкладки браузера", "Если так всегда, рассмотри добавление памяти"])
    busy = [r for r in rows if r[1] >= 90]
    if len(busy) >= 60:
        top = max(snap["processes"], key=lambda p: p["cpu"], default=None)
        add("info", "cpu_busy", "Процессор долго загружен почти полностью",
            [f"нагрузка выше 90% в большинстве замеров за 5 минут"] + ([f"больше всех: {top['name']} ({top['cpu']:.0f}%)"] if top else []),
            "Постоянная высокая нагрузка греет компьютер.", ["Посмотри на вкладке «Процессы», какая программа грузит процессор"])

    order = {"bad": 0, "warn": 1, "info": 2}
    return sorted(out, key=lambda a: order[a["level"]])

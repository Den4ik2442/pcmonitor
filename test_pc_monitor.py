"""Проверки PC Monitor. Запуск: python test_pc_monitor.py  (или run_tests.bat)."""
import http.client
import json
import os
import sys
import tempfile
import threading
import time
import unittest

# данные тестов не должны попадать в настоящую папку программы
_tmp = tempfile.mkdtemp(prefix="pcm_test_")
os.environ["LOCALAPPDATA"] = _tmp
os.environ["HOME"] = _tmp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import advice  # noqa: E402
import pc_monitor as pm  # noqa: E402


def sensor(hw, typ, name, value, top=""):
    return {"hw": hw, "type": typ, "name": name, "value": value, "max": top}


def make_snap(cpu_t=45.0, gpu_t=None, load=10.0, sensors=None, mem=40.0, disks=None, disk_temps=None, procs=None):
    return {"temps": {"cpu": cpu_t, "gpu": gpu_t}, "cpu": load, "sensors": sensors or [],
            "summary": {"gpu": {"name": "", "temp": gpu_t, "load": None, "mem_used": None, "mem_total": None, "fan_pct": None, "power": None}}, "disk_temps": disk_temps or {}, "disks": disks or [],
            "mem": {"percent": mem}, "processes": procs or []}


def advise(snap, cfg=None, recent=(), health=()):
    return advice.build_advice(snap, cfg or dict(pm.cfg), list(recent), list(health))


def ids(items):
    return {a["id"] for a in items}


class Parsing(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(advice.val("61,5 °C"), 61.5)
        self.assertEqual(advice.val("1200.0 RPM"), 1200.0)
        self.assertIsNone(advice.val("нет"))
        self.assertIsNone(advice.val(None))

    def test_fans_skip_unplugged(self):
        snap = {"sensors": [sensor("Board", "Fans", "Fan 1", "0 RPM"),
                            sensor("Board", "Fans", "Fan 2", "900 RPM", "1500 RPM"),
                            sensor("NVIDIA GeForce GTX", "Fans", "GPU Fan", "1500 RPM", "3000 RPM")]}
        fans = advice.fans_of(snap)
        self.assertEqual([f["name"] for f in fans], ["Fan 2", "GPU Fan"])
        self.assertTrue(fans[1]["gpu"])


class Advice(unittest.TestCase):
    def test_no_temperature_data(self):
        self.assertIn("nodata", ids(advise(make_snap(cpu_t=None))))

    def test_cool_pc_has_no_warnings(self):
        out = advise(make_snap(cpu_t=40, gpu_t=40))
        self.assertFalse([a for a in out if a["level"] in ("bad", "warn")])

    def test_cpu_over_threshold_is_bad_and_first(self):
        snap = make_snap(cpu_t=90, load=80, mem=88)
        out = advise(snap)
        self.assertEqual(out[0]["level"], "bad")
        self.assertIn("90", out[0]["facts"][0])

    def test_threshold_follows_settings(self):
        cfg = dict(pm.cfg, cpu_temp=60)
        self.assertEqual(advise(make_snap(cpu_t=62, load=20), cfg)[0]["level"], "bad")
        cfg = dict(pm.cfg, cpu_temp=100)
        self.assertFalse([a for a in advise(make_snap(cpu_t=62, load=20), cfg) if a["level"] == "bad"])

    def test_idle_hot_needs_enough_history(self):
        now = time.monotonic()
        few = [(now - i, 5.0, 66.0, None) for i in range(10)]
        many = [(now - i, 5.0, 66.0, None) for i in range(20)]
        self.assertNotEqual(ids(advise(make_snap(cpu_t=66, load=5), recent=many)),
                            ids(advise(make_snap(cpu_t=66, load=5), recent=few)))

    def test_old_samples_ignored(self):
        old = [(time.monotonic() - 1000 - i, 5.0, 70.0, None) for i in range(30)]
        self.assertEqual(ids(advise(make_snap(cpu_t=40), recent=old)), ids(advise(make_snap(cpu_t=40))))

    def test_slow_fan_when_cpu_hot(self):
        sensors = [sensor("Board", "Fans", "CPU Fan", "400 RPM", "2000 RPM")]
        self.assertTrue(advise(make_snap(cpu_t=75, load=60, sensors=sensors)))
        quiet = advise(make_snap(cpu_t=45, load=10, sensors=sensors))
        self.assertFalse([a for a in quiet if a["level"] in ("bad", "warn")])

    def test_gpu_hot(self):
        out = advise(make_snap(gpu_t=92))
        self.assertTrue([a for a in out if a["id"] == "gpu_hot"])

    def test_disk_hot_and_health(self):
        out = advise(make_snap(disk_temps={"WD": 70.0}), health=[{"name": "WD", "health": "Warning"}])
        self.assertTrue([a for a in out if a["id"].startswith("disk_hot_")])
        self.assertGreaterEqual(len([a for a in out if a["level"] in ("bad", "warn")]), 2)

    def test_disk_full_and_ram(self):
        disks = [{"mount": "C:", "fs": "NTFS", "percent": 97.0, "total": 500 * 1024**3, "used": 485 * 1024**3}]
        procs = [{"name": "chrome.exe", "mem": 3 * 1024**3, "cpu": 2.0}]
        out = advise(make_snap(disks=disks, mem=93, procs=procs))
        self.assertGreaterEqual(len(out), 2)
        self.assertTrue(any("chrome.exe" in " ".join(a["facts"]) for a in out))

    def test_optical_drive_not_reported_full(self):
        disks = [{"mount": "D:", "fs": "CDFS", "percent": 100.0, "total": 700 * 1024**2, "used": 700 * 1024**2}]
        self.assertFalse(advise(make_snap(disks=disks)))

    def test_every_advice_has_facts_why_todo(self):
        snap = make_snap(cpu_t=95, gpu_t=95, mem=95, disk_temps={"WD": 80.0})
        for a in advise(snap):
            self.assertIn(a["level"], ("bad", "warn", "info"))
            self.assertTrue(a["title"] and a["why"] and a["todo"])


class Settings(unittest.TestCase):
    def setUp(self):
        pm.reset_settings()

    def test_range_clamped(self):
        self.assertTrue(pm.set_setting("cpu_temp", 500))
        self.assertEqual(pm.cfg["cpu_temp"], 110)
        self.assertTrue(pm.set_setting("cpu_temp", 1))
        self.assertEqual(pm.cfg["cpu_temp"], 40)

    def test_bad_values_rejected(self):
        for key, value in [("cpu_temp", "abc"), ("cpu_temp", float("nan")), ("nope", 1), ("sound", 1), ("sound", "yes")]:
            self.assertFalse(pm.set_setting(key, value), (key, value))

    def test_bool_setting(self):
        self.assertTrue(pm.set_setting("sound", False))
        self.assertFalse(pm.cfg["sound"])

    def test_save_load_and_legacy_keys(self):
        with open(pm.SETTINGS, "w", encoding="utf-8") as f:
            json.dump({"cpu": 70, "gpu": 75, "interval": 3, "junk": 1}, f)
        pm.load_settings()
        self.assertEqual((pm.cfg["cpu_temp"], pm.cfg["gpu_temp"], pm.cfg["interval"]), (70, 75, 3))

    def test_broken_file_keeps_defaults(self):
        with open(pm.SETTINGS, "w", encoding="utf-8") as f:
            f.write("{не json")
        pm.load_settings()
        self.assertEqual(pm.cfg["cpu_temp"], 85)

    def test_reset(self):
        pm.set_setting("cpu_temp", 50)
        pm.reset_settings()
        self.assertEqual(pm.cfg["cpu_temp"], 85)


class PortableMode(unittest.TestCase):
    def test_portable_flag_file(self):
        folder = tempfile.mkdtemp()
        open(os.path.join(folder, "portable.txt"), "w").close()
        old = pm.APP_DIR
        pm.APP_DIR = folder
        try:
            path, portable = pm.pick_data_dir()
        finally:
            pm.APP_DIR = old
        self.assertTrue(portable)
        self.assertEqual(path, os.path.join(folder, "PCMonitorData"))

    def test_normal_mode_uses_user_folder(self):
        folder = tempfile.mkdtemp()
        old = pm.APP_DIR
        pm.APP_DIR = folder
        try:
            path, portable = pm.pick_data_dir()
        finally:
            pm.APP_DIR = old
        self.assertFalse(portable)
        self.assertNotIn(folder, path)

    def test_read_only_flash_falls_back(self):
        folder = tempfile.mkdtemp()
        open(os.path.join(folder, "portable.txt"), "w").close()
        if os.name == "nt":
            self.skipTest("права на папки в Windows работают иначе")
        os.makedirs(os.path.join(folder, "PCMonitorData"))
        os.chmod(os.path.join(folder, "PCMonitorData"), 0o500)
        old = pm.APP_DIR
        pm.APP_DIR = folder
        try:
            path, portable = pm.pick_data_dir()
        finally:
            pm.APP_DIR = old
            os.chmod(os.path.join(folder, "PCMonitorData"), 0o700)
        if os.geteuid() != 0:  # root пишет и в закрытую папку
            self.assertFalse(portable)


class KillProtection(unittest.TestCase):
    def setUp(self):
        pm.last_kill[0] = 0.0

    def test_own_process_protected(self):
        import psutil
        created = psutil.Process(os.getpid()).create_time()
        ok, message = pm.kill_process(os.getpid(), created)
        self.assertFalse(ok)

    def test_wrong_creation_time_refused(self):
        import subprocess
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            ok, message = pm.kill_process(p.pid, 12345.0)
            self.assertFalse(ok)
            self.assertIsNone(p.poll())  # процесс жив
        finally:
            p.kill()

    def test_admin_needs_native_confirmation(self):
        import subprocess
        import psutil
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        old = (pm.is_admin, pm.confirm_native)
        try:
            pm.is_admin = lambda: True
            pm.confirm_native = lambda *a: False
            ok, message = pm.kill_process(p.pid, psutil.Process(p.pid).create_time())
            self.assertEqual((ok, message), (False, "Отменено"))
            self.assertIsNone(p.poll())
            pm.confirm_native = lambda *a: True
            ok, message = pm.kill_process(p.pid, psutil.Process(p.pid).create_time())
            self.assertTrue(ok, message)
            p.wait(3)
        finally:
            pm.is_admin, pm.confirm_native = old
            if p.poll() is None:
                p.kill()

    def test_rate_limit(self):
        pm.last_kill[0] = time.monotonic()
        ok, message = pm.kill_process(1, 0.0)
        self.assertFalse(ok)
        self.assertIn("часто", message)

    def test_protected_names(self):
        for name in ("msmpeng.exe", "explorer.exe", "lsass.exe"):
            self.assertTrue(name in pm.PROTECTED or name in pm.CRITICAL, name)


class HttpSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = pm.Server(("127.0.0.1", 0), pm.Handler)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def call(self, method, path, headers=None, body=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.putrequest(method, path, skip_host=True)
        h = {"Host": f"127.0.0.1:{self.port}"}
        h.update(headers or {})
        data = json.dumps(body).encode() if body is not None else b""
        h["Content-Length"] = str(len(data))
        for k, v in h.items():
            c.putheader(k, v)
        c.endheaders(data)
        r = c.getresponse()
        return r.status, r.read()

    def test_page_has_token(self):
        status, body = self.call("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(pm.TOKEN.encode(), body)
        self.assertNotIn(b"__TOKEN__", body)

    def test_foreign_host_rejected(self):
        self.assertEqual(self.call("GET", "/api", {"Host": "evil.example"})[0], 403)
        self.assertEqual(self.call("GET", "/", {"Host": "evil.example:80"})[0], 403)

    def test_post_without_token_rejected(self):
        self.assertEqual(self.call("POST", "/settings", body={"sound": False})[0], 403)
        self.assertEqual(self.call("POST", "/kill", {"X-Token": "wrong"}, {"pid": 1, "created": 0})[0], 403)

    def test_post_from_foreign_origin_rejected(self):
        status, _ = self.call("POST", "/settings", {"X-Token": pm.TOKEN, "Origin": "http://evil.example"}, {"sound": False})
        self.assertEqual(status, 403)

    def test_post_with_token_and_own_origin_works(self):
        origin = f"http://127.0.0.1:{self.port}"
        status, body = self.call("POST", "/settings", {"X-Token": pm.TOKEN, "Origin": origin}, {"interval": 4})
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body)["ok"])
        pm.reset_settings()

    def test_unknown_post_route_rejected(self):
        self.assertEqual(self.call("POST", "/exec", {"X-Token": pm.TOKEN}, {})[0], 403)

    def test_bad_json_is_400(self):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.request("POST", "/kill", b"{{{", {"X-Token": pm.TOKEN, "Host": f"127.0.0.1:{self.port}"})
        self.assertEqual(c.getresponse().status, 400)


class OsProfile(unittest.TestCase):
    def test_profile_shape(self):
        for key in ("name", "build", "storage", "tasks", "dotnet"):
            self.assertIn(key, pm.OSI)

    def test_version_format(self):
        self.assertRegex(pm.VERSION, r"^\d+\.\d+(\.\d+)?$")


if __name__ == "__main__":
    unittest.main(verbosity=1)

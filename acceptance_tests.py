"""HTTP acceptance tests against the real built ASP.NET application; no pip packages."""
import json
import os
from pathlib import Path
import subprocess
import time
import unittest
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

BASE = "http://127.0.0.1:5080"


def request(path, method="GET", payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(BASE + path, data=data, method=method,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=5) as response:
            return response.status, response.read(), response.headers
    except HTTPError as response:
        return response.code, response.read(), response.headers


class ApiTests(unittest.TestCase):
    def test_home_has_russian_title(self):
        status, body, headers = request("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        self.assertIn("Обучение продуктам", body.decode())

    def test_health(self):
        status, body, _ = request("/health")
        self.assertEqual((status, json.loads(body)["status"]), (200, "ok"))

    def test_tutorial_catalog(self):
        status, body, _ = request("/api/tutorials")
        self.assertEqual(status, 200)
        items = json.loads(body)
        self.assertEqual(len(items), 3)
        self.assertEqual(len({t["id"] for t in items}), len(items))
        self.assertTrue(all(t["minutes"] > 0 for t in items))

    def test_tutorial_lookup_and_missing_id(self):
        status, body, _ = request("/api/tutorials/2")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["title"], "Осваиваем дашборды")
        self.assertEqual(request("/api/tutorials/999")[0], 404)

    def test_recent_is_subset_of_catalog(self):
        status, body, _ = request("/api/recent")
        self.assertEqual(status, 200)
        recent = json.loads(body)
        all_items = json.loads(request("/api/tutorials")[1])
        self.assertEqual(recent, all_items[:2])

    def test_create_and_read_material_request(self):
        status, body, headers = request("/api/material-requests", "POST", {"topic": "  Фильтры дашборда  "})
        self.assertEqual(status, 201)
        created = json.loads(body)
        self.assertEqual(created["topic"], "Фильтры дашборда")
        status, body, _ = request(headers["Location"])
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), created)

    def test_invalid_request_topics(self):
        for topic in [None, "", "   ", "x" * 201]:
            with self.subTest(topic=topic):
                self.assertEqual(request("/api/material-requests", "POST", {"topic": topic})[0], 400)

    def test_missing_request_returns_404(self):
        self.assertEqual(request("/api/material-requests/00000000-0000-0000-0000-000000000000")[0], 404)


class XmlResult(unittest.TextTestResult):
    def startTest(self, test):
        super().startTest(test)
        self.started = time.monotonic()

    def stopTest(self, test):
        case = ET.SubElement(self.xml, "testcase", name=str(test),
                             time=f"{time.monotonic() - self.started:.3f}")
        for kind, outcomes in (("failure", self.failures), ("error", self.errors)):
            for failed_test, detail in outcomes:
                if failed_test is test or getattr(failed_test, "test_case", None) is test:
                    ET.SubElement(case, kind).text = detail
        super().stopTest(test)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.xml = ET.Element("testsuite", name="HTTP acceptance")


if __name__ == "__main__":
    Path("artifacts").mkdir(exist_ok=True)
    Path("artifacts/test-results.xml").unlink(missing_ok=True)
    env = dict(os.environ, ASPNETCORE_URLS=BASE, ASPNETCORE_ENVIRONMENT="Production")
    with open("artifacts/application.log", "w", encoding="utf-8") as log:
        app = subprocess.Popen(["dotnet", "bin/Release/net10.0/Lab.Web.dll"], env=env,
                               stdout=log, stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                if app.poll() is not None:
                    raise RuntimeError("Application exited before readiness; see artifacts/application.log")
                try:
                    if request("/health")[0] == 200:
                        break
                except (URLError, TimeoutError):
                    pass
                time.sleep(0.1)
            else:
                raise RuntimeError("Application did not become ready in 10 seconds")
            result = unittest.TextTestRunner(verbosity=2, resultclass=XmlResult).run(
                unittest.defaultTestLoader.loadTestsFromTestCase(ApiTests))
            result.xml.set("tests", str(result.testsRun))
            result.xml.set("failures", str(len(result.failures)))
            result.xml.set("errors", str(len(result.errors)))
            ET.ElementTree(result.xml).write("artifacts/test-results.xml", encoding="utf-8", xml_declaration=True)
            raise SystemExit(0 if result.wasSuccessful() else 1)
        finally:
            app.terminate()
            try:
                app.wait(timeout=5)
            except subprocess.TimeoutExpired:
                app.kill()
                app.wait()

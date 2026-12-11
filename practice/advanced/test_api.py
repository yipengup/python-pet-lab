import json
import tempfile
import unittest
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from practice.advanced.server import create_server, parse_action
from practice.advanced.store import events, get_pet


class ApiTests(unittest.TestCase):
    def test_validation(self):
        self.assertEqual(parse_action({"action": "buy", "item": "berry"}), {"action": "buy", "item": "berry"})
        self.assertEqual(parse_action({"action": "rest"}), {"action": "rest", "item": None})
        for value in ([], {}, {"action": 1}, {"action": "delete"}, {"action": "buy"}, {"action": "buy", "item": []}, {"action": "rest", "coins": 999}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_action(value)

    def test_http_settlement_and_failed_action(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "town.sqlite3"
            instant = [1000]
            server = create_server(path, port=0, clock=lambda: instant[0])
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{server.server_port}"
            try:
                instant[0] = 2800
                with urlopen(base + "/api/pet", timeout=5) as response:
                    self.assertEqual(json.load(response)["hunger"], 65)
                with urlopen(base + "/api/pet", timeout=5) as response:
                    self.assertEqual(json.load(response)["hunger"], 65)
                for payload in ({"action": "buy", "item": []}, {"action": "rest", "coins": 999}, []):
                    request = Request(base + "/api/actions", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
                    with self.assertRaises(HTTPError) as error:
                        urlopen(request, timeout=5)
                    self.assertEqual(error.exception.code, 400)
                    self.assertEqual(json.load(error.exception)["error"]["code"], "invalid_action")
                self.assertEqual(events(path), [])
                request = Request(base + "/api/actions", data=b'{"action":"buy","item":"berry"}', headers={"Content-Type": "application/json"})
                with urlopen(request, timeout=5) as response:
                    self.assertEqual(json.load(response)["coins"], 8)
                self.assertEqual(len(events(path)), 1)
                self.assertEqual(get_pet(path, now=2800)["inventory"]["berry"], 3)
                for route in ("/", "/api/catalog", "/api/events", "/health"):
                    with urlopen(base + route, timeout=5) as response:
                        self.assertEqual(response.status, 200)
                with self.assertRaises(HTTPError) as error:
                    urlopen(base + "/missing", timeout=5)
                self.assertEqual(error.exception.code, 404)
            finally:
                server.shutdown()
                server.server_close()
                thread.join()

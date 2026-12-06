import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from practice.petworld.rules import apply_action
from practice.petworld.store import init_db, get_pet, act, events
from practice.petworld.server import create_server


class RuleTests(unittest.TestCase):
    def test_pure_rules_and_boundaries(self):
        pet = dict(name="小芽",energy=95,hunger=10,berries=1,mood="好奇")
        self.assertEqual(apply_action(pet,"feed")["hunger"],0)
        self.assertEqual(pet["berries"],1)
        self.assertEqual(apply_action(pet,"rest")["energy"],100)
        with self.assertRaises(ValueError): apply_action({**pet,"berries":0},"feed")
        with self.assertRaises(ValueError): apply_action({**pet,"energy":0},"play")


class StoreAndHttpTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = Path(self.directory.name)/"world.sqlite3"
        init_db(self.path,"O'Leaf")

    def tearDown(self):
        self.directory.cleanup()

    def test_persistence_and_failed_actions(self):
        act(self.path,"feed")
        init_db(self.path,"另一个名字")
        before = get_pet(self.path)
        self.assertEqual(before["name"],"O'Leaf")
        self.assertEqual(before["berries"],4)
        with self.assertRaises(ValueError): act(self.path,"delete")
        self.assertEqual(get_pet(self.path),before)
        self.assertEqual(len(events(self.path)),1)

    def test_concurrent_actions_do_not_lose_updates(self):
        with ThreadPoolExecutor(max_workers=4) as executor:
            list(executor.map(lambda _:act(self.path,"rest"),range(10)))
        self.assertEqual(get_pet(self.path)["berries"],15)
        self.assertEqual(len(events(self.path)),10)

    def test_http_contract(self):
        server = create_server(self.path,port=0)
        thread = Thread(target=server.serve_forever,daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            for path in ("/", "/health", "/api/pet", "/api/events"):
                with urlopen(base+path,timeout=5) as response: self.assertEqual(response.status,200)
            request = Request(base+"/api/actions",data=b'{"action":"feed"}',headers={"Content-Type":"application/json"})
            with urlopen(request,timeout=5) as response: self.assertEqual(json.load(response)["berries"],4)
            for payload in (b'{"action":"delete"}',b'[]',b'not json'):
                request = Request(base+"/api/actions",data=payload,headers={"Content-Type":"application/json"})
                with self.assertRaises(HTTPError) as error: urlopen(request,timeout=5)
                self.assertEqual(error.exception.code,400)
            self.assertEqual(get_pet(self.path)["berries"],4)
            self.assertEqual(len(events(self.path)),1)
        finally:
            server.shutdown(); server.server_close(); thread.join()


if __name__ == "__main__": unittest.main()

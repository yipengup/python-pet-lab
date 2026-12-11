import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from practice.advanced.store import act, events, get_pet, init_db


class ReleaseTests(unittest.TestCase):
    def test_reopen_and_concurrent_refresh_do_not_double_settle(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "town.sqlite3"
            init_db(path, "小芽", now=1000)
            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(lambda _: get_pet(path, now=2800), range(8)))
            self.assertTrue(all(pet["hunger"] == 65 for pet in results))
            init_db(path, "不应该覆盖", now=3000)
            self.assertEqual(get_pet(path, now=2800), results[0])
            self.assertEqual(events(path), [])

    def test_concurrent_purchases_do_not_overspend(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "town.sqlite3"
            init_db(path, now=1000)
            def buy(_):
                try:
                    act(path, "buy", "berry", now=1000)
                    return True
                except ValueError:
                    return False
            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(buy, range(10)))
            self.assertEqual(sum(results), 5)
            pet = get_pet(path, now=1000)
            self.assertEqual((pet["coins"], pet["inventory"]["berry"]), (0, 7))
            self.assertEqual(len(events(path)), 5)

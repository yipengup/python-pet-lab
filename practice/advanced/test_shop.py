import tempfile
import unittest
from copy import deepcopy
from contextlib import closing
from pathlib import Path
from practice.advanced.rules import buy_item, new_pet, use_item
from practice.advanced.store import act, connect, events, get_pet, init_db


class ShopTests(unittest.TestCase):
    def test_buy_and_use_without_mutation(self):
        pet = new_pet("小芽", 0)
        before = deepcopy(pet)
        bought = buy_item(pet, "berry")
        self.assertEqual((bought["coins"], bought["inventory"]["berry"]), (8, 3))
        used = use_item(bought, "berry")
        self.assertEqual((used["hunger"], used["inventory"]["berry"]), (40, 2))
        mushroom = use_item(buy_item(pet, "mushroom"), "mushroom")
        self.assertEqual(mushroom["energy"], 65)
        self.assertEqual(pet, before)

    def test_limits_and_rejected_purchase(self):
        pet = new_pet("小芽", 0)
        pet["coins"] = 1
        with self.assertRaises(ValueError):
            buy_item(pet, "berry")
        with self.assertRaises(ValueError):
            use_item(pet, "mushroom")
        with self.assertRaises(ValueError):
            buy_item(pet, "unknown")
        pet["coins"] = 20
        pet["inventory"]["berry"] = 20
        with self.assertRaises(ValueError):
            buy_item(pet, "berry")
        pet["energy"] = 95
        pet["inventory"]["mushroom"] = 1
        self.assertEqual(use_item(pet, "mushroom")["energy"], 100)

    def test_transaction_rolls_back_everything(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "town.sqlite3"
            init_db(path, now=1000)
            for _ in range(5):
                act(path, "buy", "berry", now=1000)
            before = get_pet(path, now=1000)
            with self.assertRaises(ValueError):
                act(path, "buy", "berry", now=2800)
            # Inspect persisted state WITHOUT invoking settlement through get_pet.
            with closing(connect(path)) as connection:
                import json
                saved = json.loads(connection.execute("SELECT state FROM town").fetchone()[0])
            self.assertEqual(saved, before)
            self.assertEqual(len(events(path)), 5)


if __name__ == "__main__":
    unittest.main()

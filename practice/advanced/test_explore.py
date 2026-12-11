import unittest
from copy import deepcopy
from practice.advanced.rules import explore, new_pet


class ExploreTests(unittest.TestCase):
    def test_all_outcomes_with_controlled_randomness(self):
        pet = new_pet("小芽", 0)
        before = deepcopy(pet)
        for roll in (0.0, 0.4999):
            result = explore(pet, roll)
            self.assertEqual((result["coins"], result["energy"], result["hunger"]), (13, 40, 65))
        for roll in (0.5, 0.7999):
            self.assertEqual(explore(pet, roll)["inventory"]["mushroom"], 1)
        self.assertEqual(explore(pet, 0.8)["coins"], 10)
        self.assertEqual(explore(pet, 0.9999)["inventory"]["mushroom"], 0)
        self.assertEqual(pet, before)

    def test_insufficient_energy_and_invalid_roll(self):
        pet = new_pet("小芽", 0)
        with self.assertRaises(ValueError):
            explore({**pet, "energy": 9}, 0.1)
        self.assertEqual(explore({**pet, "energy": 10}, 0.1)["energy"], 0)
        for roll in (-0.1, 1.0, True, float("nan")):
            with self.subTest(roll=roll), self.assertRaises(ValueError):
                explore(pet, roll)

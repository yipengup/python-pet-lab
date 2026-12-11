import unittest
from practice.advanced.rules import advance_time, explore, exploration_cost, new_pet


class PersonalityTests(unittest.TestCase):
    def test_personality_changes_cost_not_the_action_flow(self):
        for key, cost in (("gentle", 10), ("curious", 8), ("sleepy", 12)):
            with self.subTest(key=key):
                self.assertEqual(exploration_cost(key), cost)
                pet = new_pet("小芽", 0, key)
                self.assertEqual(explore(pet, 0.1)["energy"], 50 - cost)
        with self.assertRaises(ValueError):
            exploration_cost("unknown")

    def test_sleepy_pet_gets_hungry_more_slowly(self):
        pet = new_pet("小芽", 0, "sleepy")
        self.assertEqual(advance_time(pet, 1800)["hunger"], 63)

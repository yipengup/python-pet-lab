import unittest
from copy import deepcopy
from practice.advanced.rules import advance_time, new_pet


class TimeTests(unittest.TestCase):
    def setUp(self):
        self.pet = new_pet("小芽", 1000)

    def test_half_hour_and_no_mutation(self):
        before = deepcopy(self.pet)
        result = advance_time(self.pet, 2800)
        self.assertEqual((result["hunger"], result["energy"], result["last_tick"]), (65, 48, 2800))
        self.assertEqual(self.pet, before)
        result["inventory"]["berry"] = 0
        self.assertEqual(self.pet["inventory"]["berry"], 2)

    def test_partial_time_and_repeated_refresh(self):
        first = advance_time(self.pet, 2799)
        self.assertEqual(first, self.pet)
        second = advance_time(first, 2800)
        self.assertEqual(advance_time(second, 2800), second)
        partial = advance_time(self.pet, 3000)
        self.assertEqual(partial["last_tick"], 2800)
        self.assertEqual(advance_time(partial, 4600)["hunger"], 70)

    def test_long_absence_consumes_capped_intervals(self):
        pet = {**self.pet, "hunger": 0, "energy": 100}
        result = advance_time(pet, 1000 + 100 * 1800 + 23)
        self.assertEqual((result["hunger"], result["energy"]), (100, 4))
        self.assertEqual(result["last_tick"], 1000 + 100 * 1800)
        self.assertEqual(advance_time(result, 1000 + 100 * 1800 + 24), result)

    def test_clock_rollback_and_validation(self):
        self.assertEqual(advance_time(self.pet, 999), self.pet)
        for value in (-1, True, "2800", 2800.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                advance_time(self.pet, value)


if __name__ == "__main__":
    unittest.main()

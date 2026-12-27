import unittest
from datetime import date

from app.menu.streak import compute_streak


class ComputeStreakTests(unittest.TestCase):
    def test_first_ever_cook_starts_streak_at_one(self):
        current, longest = compute_streak(None, 0, 0, date(2026, 1, 15))
        self.assertEqual((current, longest), (1, 1))

    def test_consecutive_day_increments_streak(self):
        current, longest = compute_streak("2026-01-14", 5, 5, date(2026, 1, 15))
        self.assertEqual((current, longest), (6, 6))

    def test_longest_streak_is_not_lowered_by_a_shorter_current_one(self):
        current, longest = compute_streak("2026-01-14", 5, 20, date(2026, 1, 15))
        self.assertEqual((current, longest), (6, 20))

    def test_same_day_second_cook_does_not_double_count(self):
        current, longest = compute_streak("2026-01-15", 6, 6, date(2026, 1, 15))
        self.assertEqual((current, longest), (6, 6))

    def test_same_day_cook_with_zero_current_streak_recovers_to_one(self):
        # защита от испорченных данных: last_activity_date есть, а current_streak почему-то 0
        current, longest = compute_streak("2026-01-15", 0, 6, date(2026, 1, 15))
        self.assertEqual((current, longest), (1, 6))

    def test_gap_of_two_or_more_days_resets_streak(self):
        current, longest = compute_streak("2026-01-10", 12, 12, date(2026, 1, 15))
        self.assertEqual((current, longest), (1, 12))

    def test_new_streak_after_reset_can_beat_old_record(self):
        current, longest = compute_streak(None, 0, 2, date(2026, 1, 15))
        self.assertEqual((current, longest), (1, 2))

    def test_garbage_last_activity_date_is_treated_as_no_history(self):
        current, longest = compute_streak("not-a-date", 9, 9, date(2026, 1, 15))
        self.assertEqual((current, longest), (1, 9))


if __name__ == "__main__":
    unittest.main()

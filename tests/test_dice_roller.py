"""Tests for gm_tools.dice_roller module."""

import pytest

from gm_tools.dice_roller import parse_notation, roll, roll_cp2020_check, RollResult


class TestParseNotation:
    def test_simple(self):
        assert parse_notation("1d6") == (1, 6, 0)

    def test_multiple_dice(self):
        assert parse_notation("3d10") == (3, 10, 0)

    def test_positive_modifier(self):
        assert parse_notation("2d6+3") == (2, 6, 3)

    def test_negative_modifier(self):
        assert parse_notation("1d10-2") == (1, 10, -2)

    def test_case_insensitive(self):
        assert parse_notation("2D6") == (2, 6, 0)

    def test_invalid_no_d(self):
        with pytest.raises(ValueError):
            parse_notation("2x6")

    def test_invalid_empty(self):
        with pytest.raises(ValueError):
            parse_notation("")

    def test_invalid_zero_dice(self):
        with pytest.raises(ValueError):
            parse_notation("0d6")

    def test_too_many_dice(self):
        with pytest.raises(ValueError):
            parse_notation("101d6")

    def test_sides_too_large(self):
        with pytest.raises(ValueError):
            parse_notation("1d1001")

    def test_one_side_invalid(self):
        with pytest.raises(ValueError):
            parse_notation("1d1")


class TestRoll:
    def test_returns_roll_result(self):
        result = roll("1d6")
        assert isinstance(result, RollResult)

    def test_single_die_in_range(self):
        for _ in range(50):
            result = roll("1d10")
            assert 1 <= result.total <= 10

    def test_modifier_applied(self):
        for _ in range(20):
            result = roll("1d10+5")
            assert 6 <= result.total <= 15

    def test_negative_modifier(self):
        for _ in range(20):
            result = roll("1d10-1")
            assert 0 <= result.total <= 9

    def test_multiple_dice(self):
        for _ in range(20):
            result = roll("3d6")
            assert 3 <= result.total <= 18

    def test_notation_preserved(self):
        result = roll("2d6+1")
        assert result.notation == "2d6+1"

    def test_rolls_count(self):
        result = roll("4d6")
        assert len(result.rolls) == 4

    def test_str_contains_total(self):
        result = roll("1d10")
        assert str(result.total) in str(result)

    def test_invalid_notation_raises(self):
        with pytest.raises(ValueError):
            roll("bad")


class TestRollCp2020Check:
    def test_returns_dict_keys(self):
        result = roll_cp2020_check(stat=6, skill=4)
        assert set(result.keys()) == {"roll", "stat", "skill", "total", "difficulty", "success"}

    def test_total_calculation(self):
        result = roll_cp2020_check(stat=5, skill=3, difficulty=10)
        assert result["total"] == result["roll"] + result["stat"] + result["skill"]

    def test_success_when_meets_difficulty(self):
        # Stat=10, skill=10 guarantees total 21-30, always >= 15
        result = roll_cp2020_check(stat=10, skill=10, difficulty=15)
        assert result["success"] is True

    def test_fail_when_below_difficulty(self):
        # Stat=0, skill=0, difficulty=100 — always fails
        result = roll_cp2020_check(stat=0, skill=0, difficulty=100)
        assert result["success"] is False

    def test_roll_in_range(self):
        for _ in range(30):
            result = roll_cp2020_check(stat=5, skill=5)
            assert 1 <= result["roll"] <= 10

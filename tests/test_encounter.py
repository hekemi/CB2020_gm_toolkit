"""Tests for gm_tools.encounter module."""

from gm_tools.encounter import generate_encounter, Encounter, DANGER_LEVELS


class TestGenerateEncounter:
    def test_returns_encounter(self):
        enc = generate_encounter()
        assert isinstance(enc, Encounter)

    def test_danger_level_valid(self):
        enc = generate_encounter()
        assert enc.danger_level in DANGER_LEVELS

    def test_specific_danger_level(self):
        for level in DANGER_LEVELS:
            enc = generate_encounter(danger_level=level)
            assert enc.danger_level == level

    def test_invalid_level_uses_random(self):
        enc = generate_encounter(danger_level="apocalypse")
        assert enc.danger_level in DANGER_LEVELS

    def test_description_not_empty(self):
        enc = generate_encounter()
        assert len(enc.description) > 0

    def test_location_not_empty(self):
        enc = generate_encounter()
        assert len(enc.location) > 0

    def test_time_of_day_not_empty(self):
        enc = generate_encounter()
        assert len(enc.time_of_day) > 0

    def test_weather_not_empty(self):
        enc = generate_encounter()
        assert len(enc.weather) > 0

    def test_summary_contains_danger_level(self):
        enc = generate_encounter(danger_level="warzone")
        assert "WARZONE" in enc.summary()

    def test_summary_returns_string(self):
        enc = generate_encounter()
        assert isinstance(enc.summary(), str)

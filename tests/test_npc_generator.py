"""Tests for gm_tools.npc_generator module."""

from gm_tools.npc_generator import generate_npc, NPC, ROLES, STATS, NPC_RANKS


class TestGenerateNpc:
    def test_returns_npc(self):
        npc = generate_npc()
        assert isinstance(npc, NPC)

    def test_has_name(self):
        npc = generate_npc()
        assert len(npc.name.split()) == 2

    def test_role_valid(self):
        npc = generate_npc()
        assert npc.role in ROLES

    def test_specific_role(self):
        npc = generate_npc(role="Solo")
        assert npc.role == "Solo"

    def test_invalid_role_uses_random(self):
        npc = generate_npc(role="Wizard")
        assert npc.role in ROLES

    def test_rank_valid(self):
        npc = generate_npc()
        assert npc.rank in NPC_RANKS

    def test_specific_rank(self):
        npc = generate_npc(rank="Elite")
        assert npc.rank == "Elite"

    def test_stats_present(self):
        npc = generate_npc()
        for stat in STATS:
            assert stat in npc.stats

    def test_stats_in_range(self):
        for _ in range(10):
            npc = generate_npc()
            for stat, value in npc.stats.items():
                assert 1 <= value <= 10, f"{stat}={value} out of range"

    def test_gear_not_empty(self):
        npc = generate_npc()
        assert len(npc.gear) >= 1

    def test_summary_returns_string(self):
        npc = generate_npc()
        summary = npc.summary()
        assert isinstance(summary, str)
        assert npc.role in summary

    def test_all_roles_generate(self):
        for role in ROLES:
            npc = generate_npc(role=role)
            assert npc.role == role

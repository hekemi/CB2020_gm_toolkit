"""NPC generator for Cyberpunk 2020.

Generates fully randomised Non-Player Characters for use at the table.
Each NPC includes:
  - Full name and street handle (nickname)
  - Role (one of the 10 official CP2020 roles)
  - Rank (reflects combat experience / threat level)
  - All 9 core stats (INT, REF, TECH, COOL, ATTR, LUCK, MA, BODY, EMP)
  - Personality trait and personal motivation
  - Physical description (build, hair, eyes, cyberware)
  - Role-appropriate gear loadout

Calling ``generate_npc()`` with no arguments produces a completely random NPC.
Optional keyword arguments allow the GM to pin specific role or rank values
while keeping everything else random.
"""

import random
from dataclasses import dataclass, field
from typing import Dict, List

# ---------------------------------------------------------------------------
# CP2020 ROLES
# The ten playable character archetypes from the core rulebook (p. 26–63).
# Each role has a unique Special Ability that no other role can acquire.
# ---------------------------------------------------------------------------
ROLES = [
    "Solo",       # Combat specialist; Special Ability: Combat Sense
    "Netrunner",  # Hacker; Special Ability: Interface
    "Techie",     # Engineer; Special Ability: Jury Rig
    "Medtechie",  # Field surgeon; Special Ability: Medical Tech
    "Media",      # Journalist; Special Ability: Credibility
    "Cop",        # Law enforcement; Special Ability: Authority
    "Corporate",  # Executive; Special Ability: Resources
    "Fixer",      # Broker; Special Ability: Streetdeal
    "Nomad",      # Road warrior; Special Ability: Family
    "Rockerboy",  # Musician/rebel; Special Ability: Charismatic Leadership
]

# ---------------------------------------------------------------------------
# CORE STATS
# Every character has all nine stats. Values typically range from 1 to 10,
# with 10 being the peak of human (or enhanced) capability.
#   INT  — Intelligence     REF  — Reflexes       TECH — Technical Aptitude
#   COOL — Composure        ATTR — Attractiveness  LUCK — Luck
#   MA   — Movement Allowance  BODY — Physique    EMP  — Empathy
# ---------------------------------------------------------------------------
STATS = ["INT", "REF", "TECH", "COOL", "ATTR", "LUCK", "MA", "BODY", "EMP"]

# ---------------------------------------------------------------------------
# NAME POOLS
# Cyberpunk 2020 Night City is a cultural melting pot; names reflect
# diverse Eastern-European, Asian, Latino, and English-speaking backgrounds.
# ---------------------------------------------------------------------------
FIRST_NAMES_MALE = [
    "Viktor", "Dmitri", "Johnny", "Morgan", "Rico", "Dante", "Kenji",
    "Carlos", "Rafe", "Zed", "Ash", "Buck", "Leon", "Rex", "Cole",
    "Spike", "Nero", "Ghost", "Razor", "Tank",
]
FIRST_NAMES_FEMALE = [
    "Nadia", "Sable", "Kira", "Vera", "Lyra", "Mira", "Zara", "Roxy",
    "Jade", "Vex", "Anya", "Faye", "Nova", "Lena", "Cass",
    "Raven", "Echo", "Viper", "Blade", "Siren",
]
LAST_NAMES = [
    "Volkov", "Cross", "Tanaka", "Reyes", "Flynn", "Kovacs", "Drake",
    "Malone", "Holt", "Vance", "Stone", "Black", "Gray", "Wolf",
    "Sharp", "Hunter", "Crane", "Price", "Ford", "Kane",
]

# Street handles — short, punchy nicknames used instead of real names on the street.
# Using your real name is considered naive or suicidal in most districts.
HANDLES = [
    "Razor", "Ghost", "Shadow", "Viper", "Tank", "Sparks", "Ice",
    "Chrome", "Neon", "Static", "Glitch", "Fuse", "Doc", "Scar",
    "Ace", "Byte", "Pixel", "Wrench", "Bolt", "Ricochet",
]

# ---------------------------------------------------------------------------
# PERSONALITY & MOTIVATION
# Quick behavioural tags that help a GM roleplay an NPC convincingly without
# extensive preparation.
# ---------------------------------------------------------------------------
PERSONALITY_TRAITS = [
    "aggressive", "cautious", "greedy", "loyal", "cynical",
    "idealistic", "paranoid", "reckless", "calculating", "charming",
    "stoic", "volatile", "cunning", "compassionate", "ruthless",
]

# What the NPC ultimately wants — drives their decisions and alliances
MOTIVATIONS = [
    "survival", "revenge", "wealth", "power", "freedom",
    "family protection", "thrills", "justice", "fame", "escape",
]

# ---------------------------------------------------------------------------
# PHYSICAL DESCRIPTION POOLS
# Enough variety to make each NPC feel distinct at a glance without requiring
# the GM to invent details on the spot.
# ---------------------------------------------------------------------------
BUILDS = ["lean", "muscular", "stocky", "wiry", "average"]
HAIR_COLORS = [
    "black", "bleached white", "neon blue", "chrome-silver",
    "red", "dark brown", "shaved",
]
EYE_COLORS = [
    "brown", "blue", "green", "cybernetic red",
    "yellow (cyber)", "grey",
]

# Cyberware list — "none" appears three times to make it the most common
# outcome, reflecting that heavy modification is expensive.
CYBERWARE = [
    "neural interface port",
    "subdermal armor plating",
    "cybereyes with targeting HUD",
    "reinforced skeleton",
    "smartgun link",
    "reflex booster chips",
    "hidden blade implant",
    "voice modulator",
    "cyberarm with concealed weapon",
    "none",  # weight = 3× to increase probability
    "none",
    "none",
]

# ---------------------------------------------------------------------------
# GEAR BY ROLE
# Each role has a small curated pool of equipment that makes narrative sense.
# The generator picks 2–3 items from this pool at random.
# ---------------------------------------------------------------------------
GEAR_BY_ROLE: Dict[str, List[str]] = {
    "Solo":      ["heavy pistol", "assault rifle", "body armor", "grenades"],
    "Netrunner": ["cyberdeck", "monofilament whip", "light pistol", "interface cables"],
    "Techie":    ["toolkit", "medium pistol", "EMP grenade", "spare parts"],
    "Medtechie": ["medkit", "trauma pack", "light pistol", "surgical tools"],
    "Media":     ["vidcam", "press pass", "light pistol", "recorder"],
    "Cop":       ["medium pistol", "handcuffs", "badge", "body armor"],
    "Corporate": ["light pistol", "expensive suit", "credchip", "personal communicator"],
    "Fixer":     ["light pistol", "contacts list", "luxury car", "encrypted phone"],
    "Nomad":     ["shotgun", "truck", "tools", "road leathers"],
    "Rockerboy": ["guitar (weapon)", "light pistol", "stage outfit", "reputation"],
}

# Rank reflects overall lethality and experience level.
# Civilians are bystanders; Elites are seasoned professionals.
NPC_RANKS = ["Civilian", "Street punk", "Ganger", "Veteran", "Elite"]


def _random_stat_value(rank: str) -> int:
    """Return a stat value drawn uniformly from the range appropriate for rank.

    Higher-ranked NPCs have broader and higher stat ranges, reflecting greater
    experience, augmentation, or natural ability.

    Args:
        rank: One of the strings in NPC_RANKS.

    Returns:
        An integer in the rank-appropriate range.
    """
    # Map each rank to an inclusive (low, high) range for stat generation
    ranges = {
        "Civilian":    (2, 6),   # unremarkable baseline
        "Street punk": (3, 7),   # slightly above average in one or two areas
        "Ganger":      (4, 8),   # street-hardened, unpredictable
        "Veteran":     (5, 9),   # experienced and capable
        "Elite":       (6, 10),  # peak human or enhanced
    }
    lo, hi = ranges.get(rank, (2, 8))
    return random.randint(lo, hi)


@dataclass
class NPC:
    """A fully described Cyberpunk 2020 non-player character.

    All fields are populated by ``generate_npc()``. You can also construct
    one manually for pre-planned NPCs.

    Attributes:
        name:        Full "real" name (first + last).
        handle:      Street nickname used on the job.
        role:        CP2020 character role (see ROLES).
        rank:        Experience/threat tier (see NPC_RANKS).
        stats:       Dict mapping each stat name to its value.
        personality: Single-word behavioural trait.
        motivation:  What drives this NPC's actions.
        build:       Body type descriptor.
        hair:        Hair colour / style.
        eyes:        Eye colour (may be cybernetic).
        cyberware:   Installed augmentation (or "none").
        gear:        List of carried equipment items.
    """

    name: str
    handle: str
    role: str
    rank: str
    stats: Dict[str, int]
    personality: str
    motivation: str
    build: str
    hair: str
    eyes: str
    cyberware: str
    gear: List[str]

    def summary(self) -> str:
        """Return a Markdown-formatted summary suitable for a Telegram message.

        The output includes all fields organised into logical sections so the
        GM can absorb the key details at a glance mid-session.
        """
        # Compact stats line: "INT:7  REF:8  TECH:4 …"
        stats_str = "  ".join(f"{k}:{v}" for k, v in self.stats.items())
        gear_str = ", ".join(self.gear)

        lines = [
            f"🔫 **{self.name}** aka *{self.handle}*",
            f"Role: {self.role}  |  Rank: {self.rank}",
            f"",
            f"📊 Stats: {stats_str}",
            f"",
            f"👤 Build: {self.build}, {self.hair} hair, {self.eyes} eyes",
            f"🔩 Cyberware: {self.cyberware}",
            f"🎒 Gear: {gear_str}",
            f"",
            f"🧠 Personality: {self.personality}",
            f"🎯 Motivation: {self.motivation}",
        ]
        return "\n".join(lines)


def generate_npc(role: str | None = None, rank: str | None = None) -> NPC:
    """Generate a random Cyberpunk 2020 NPC.

    All parameters are optional. Unspecified (or invalid) values are chosen
    at random, so you can call ``generate_npc()`` with no arguments for a
    fully random result, or pin specific attributes while randomising the rest.

    Args:
        role: Optional role from ROLES (e.g. "Solo"). Falls back to random
              if None or unrecognised.
        rank: Optional rank from NPC_RANKS (e.g. "Elite"). Falls back to
              random if None or unrecognised.

    Returns:
        A fully populated NPC instance ready to use at the table.
    """
    # Validate role; silently fall back to random for unknown values
    if role is None or role not in ROLES:
        role = random.choice(ROLES)

    # Validate rank; silently fall back to random for unknown values
    if rank is None or rank not in NPC_RANKS:
        rank = random.choice(NPC_RANKS)

    # Build a full name from independent first- and last-name pools
    gender = random.choice(["male", "female"])
    first = random.choice(FIRST_NAMES_MALE if gender == "male" else FIRST_NAMES_FEMALE)
    last = random.choice(LAST_NAMES)
    name = f"{first} {last}"

    # Pick a street handle independently of the name
    handle = random.choice(HANDLES)

    # Generate all nine stats with values appropriate for the NPC's rank
    stats = {stat: _random_stat_value(rank) for stat in STATS}

    # Select 2–3 items from the role's gear pool (sampling without replacement)
    base_gear = GEAR_BY_ROLE.get(role, ["light pistol"])
    gear = random.sample(base_gear, k=min(len(base_gear), random.randint(2, 3)))

    return NPC(
        name=name,
        handle=handle,
        role=role,
        rank=rank,
        stats=stats,
        personality=random.choice(PERSONALITY_TRAITS),
        motivation=random.choice(MOTIVATIONS),
        build=random.choice(BUILDS),
        hair=random.choice(HAIR_COLORS),
        eyes=random.choice(EYE_COLORS),
        cyberware=random.choice(CYBERWARE),
        gear=gear,
    )

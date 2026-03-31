"""Loot generator for Cyberpunk 2020.

Generates random loot appropriate for the wealth level of the defeated enemy
or the location being searched.  Wealth levels map to real in-world contexts:
  poor         — street homeless, desperate gangers, empty apartments
  street       — typical street gang member, courier, fixer's runner
  professional — veteran Solo, Cop, mid-level Corporate
  wealthy      — senior Corporate, elite mercenary, ripperdoc

Each loot result contains:
  - 1–3 physical items drawn from weapons, armour, cyberware, gear, or drugs
  - A cash amount in Eurodollars (eb) appropriate to the wealth level

All item prices are approximate "street value" — the GM can adjust for
condition, rarity, or narrative reasons.
"""

import random
from dataclasses import dataclass
from typing import List


# ---------------------------------------------------------------------------
# ITEM TABLES
# Each table is a list of (name, approximate_street_value_in_eb) tuples.
# Prices are based on the CP2020 core rulebook equipment lists.
# ---------------------------------------------------------------------------

_WEAPONS = [
    ("Light Pistol", 50),
    ("Medium Pistol", 100),
    ("Heavy Pistol", 150),
    ("Shotgun", 200),
    ("SMG", 400),
    ("Assault Rifle", 600),
    ("Sniper Rifle", 700),
    ("Monofilament Whip", 300),
    ("Combat Knife", 50),
    ("Grenade (frag)", 30),
    ("Grenade (EMP)", 80),
]

_ARMOR = [
    ("Leather jacket (SP 4)", 50),
    ("Light armor jacket (SP 8)", 100),
    ("Medium armor jacket (SP 12)", 200),
    ("Heavy armor jacket (SP 15)", 350),
    ("Body armor (SP 18)", 500),
    ("Helmet (SP 10)", 150),
    ("Kevlar vest (SP 10)", 120),
]

# Used/damaged cyberware found on defeated enemies or salvaged from scrapyards.
# Condition and legality vary — the GM decides whether it is functional.
_CYBERWARE = [
    ("Used neural interface port", 100),
    ("Scratched cyberoptic", 200),
    ("Worn chipware socket", 150),
    ("Damaged subdermal armor plate", 250),
    ("Black-market smartgun link", 350),
    ("Second-hand voice modulator", 100),
]

_GEAR = [
    ("Medkit (basic)", 100),
    ("Trauma patch", 50),
    ("Encrypted phone", 80),
    ("Credchip (loaded)", 0),    # actual value determined from wealth range at generation time
    ("Fake SIN card", 200),
    ("Stolen vehicle key", 0),   # value depends on which vehicle the GM assigns
    ("EMP bomb", 150),
    ("Hacking tool (basic)", 200),
    ("Road flares (x4)", 20),
    ("Binoculars", 30),
    ("Body bag", 10),
    ("Duct tape (2 rolls)", 5),
    ("Bolt cutters", 20),
    ("Gas mask", 60),
    ("Night vision goggles", 150),
]

# Combat and medical drugs are common in Night City — everyone needs an edge
_DRUGS = [
    ("Speedheal (x2)", 150),
    ("Stim patch", 40),
    ("Timewarp (black market)", 60),
    ("Boost (combat drug)", 50),
]

# ---------------------------------------------------------------------------
# EURODOLLAR CASH RANGES  (lo, hi)  — random.randint(lo//4, hi//4) is used
# so that the cash component is a fraction of the full range, reflecting
# that most people don't walk around with their life savings.
# ---------------------------------------------------------------------------
_EURODOLLAR_RANGES = {
    "poor":         (5,    50),
    "street":       (50,   300),
    "professional": (300,  1500),
    "wealthy":      (1500, 5000),
}


@dataclass
class LootResult:
    """The outcome of a loot roll.

    Attributes:
        items:        List of item description strings (name + value hint).
        eurodollars:  Cash found, in Eurodollars.
    """

    items: List[str]
    eurodollars: int

    def summary(self) -> str:
        """Return a Markdown-formatted loot card for a Telegram message.

        Produces a bullet-pointed list of items followed by the cash amount.
        If nothing of value is found, a flavourful empty-pockets message is
        returned instead.
        """
        if not self.items and self.eurodollars == 0:
            return "💸 **Loot**: Nothing of value. Just empty pockets."

        lines = ["💰 **Loot Found:**"]
        for item in self.items:
            lines.append(f"  • {item}")
        lines.append(f"  • {self.eurodollars}eb (cash)")
        return "\n".join(lines)


def generate_loot(wealth_level: str = "street", num_items: int | None = None) -> LootResult:
    """Generate a random loot result.

    Builds a weighted item pool suited to the specified wealth tier, then
    samples from it without replacement to avoid duplicate items in the same
    haul.  Credchips receive a dynamic value drawn from the wealth range.

    Args:
        wealth_level: One of 'poor', 'street', 'professional', 'wealthy'.
                      Falls back to 'street' for unrecognised values.
        num_items:    Number of items to include (random 1–3 if not specified).

    Returns:
        A LootResult with a list of items and an Eurodollar cash amount.
    """
    # Silently normalise unknown wealth levels to the default
    if wealth_level not in _EURODOLLAR_RANGES:
        wealth_level = "street"

    # Choose a random item count when the caller does not specify one
    if num_items is None:
        num_items = random.randint(1, 3)

    # Build a weighted pool: higher-quality wealth levels include more
    # weapons, armour, and cyberware; poorer levels lean on gear and drugs.
    # Multiplying a list by an integer repeats its entries, acting as a
    # simple weight (higher weight = more chances to be picked).
    pool: List[tuple[str, int]] = []
    if wealth_level == "poor":
        pool = _gear_pool(1) + _weapons_pool(0) + _drugs_pool(1)
    elif wealth_level == "street":
        pool = _gear_pool(2) + _weapons_pool(1) + _armor_pool(1) + _drugs_pool(1)
    elif wealth_level == "professional":
        pool = _gear_pool(2) + _weapons_pool(2) + _armor_pool(2) + _cyberware_pool(1)
    else:  # wealthy
        pool = _gear_pool(2) + _weapons_pool(2) + _armor_pool(2) + _cyberware_pool(2)

    # Sample from the pool without repeating the same item name.
    # The attempt limit prevents an infinite loop when the pool is smaller
    # than num_items (e.g. "poor" with num_items=3).
    selected_names = set()
    items: List[str] = []
    attempts = 0
    while len(items) < num_items and attempts < 50:
        attempts += 1
        name, value = random.choice(pool)
        if name not in selected_names:
            selected_names.add(name)
            if "Credchip" in name:
                # Credchip value is a random draw within the wealth range
                chip_value = random.randint(*_EURODOLLAR_RANGES[wealth_level])
                items.append(f"{name} ({chip_value}eb)")
            else:
                items.append(f"{name} (~{value}eb)")

    # Cash on hand is one quarter of the full wealth range (on average)
    lo, hi = _EURODOLLAR_RANGES[wealth_level]
    eurodollars = random.randint(lo // 4, hi // 4)

    return LootResult(items=items, eurodollars=eurodollars)


# ---------------------------------------------------------------------------
# POOL HELPER FUNCTIONS
# Centralise the table × weight multiplication so the pool-building logic
# in generate_loot() reads cleanly.
# ---------------------------------------------------------------------------

def _gear_pool(weight: int) -> List[tuple[str, int]]:
    """Return the gear table repeated *weight* times."""
    return _GEAR * weight


def _weapons_pool(weight: int) -> List[tuple[str, int]]:
    """Return the weapons table repeated *weight* times."""
    return _WEAPONS * weight


def _armor_pool(weight: int) -> List[tuple[str, int]]:
    """Return the armour table repeated *weight* times."""
    return _ARMOR * weight


def _cyberware_pool(weight: int) -> List[tuple[str, int]]:
    """Return the cyberware table repeated *weight* times."""
    return _CYBERWARE * weight


def _drugs_pool(weight: int) -> List[tuple[str, int]]:
    """Return the drugs table repeated *weight* times."""
    return _DRUGS * weight



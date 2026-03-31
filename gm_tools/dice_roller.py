"""Dice roller for Cyberpunk 2020.

Supports standard dice notation: NdX+Y or NdX-Y
  N     — number of dice to roll (1–100)
  X     — number of sides per die (2–1000)
  +Y/-Y — optional flat modifier added to the sum

Examples: 1d10, 2d6, 3d10+5, 1d10-2

In Cyberpunk 2020, most rolls use a single ten-sided die (1d10).
The core resolution mechanic is:  1d10 + STAT + SKILL  vs.  Difficulty Number
"""

import random
import re
from dataclasses import dataclass
from typing import List


# ---------------------------------------------------------------------------
# Regular expression that parses standard dice notation.
#
# Named capture groups:
#   num   — number of dice (must appear before the letter 'd')
#   sides — number of sides on each die (appears after 'd')
#   mod   — optional signed integer modifier, e.g. "+3" or "-2"
#
# The IGNORECASE flag lets players type "2D6" or "2d6" interchangeably.
# ---------------------------------------------------------------------------
_DICE_PATTERN = re.compile(
    r"^(?P<num>\d+)d(?P<sides>\d+)(?P<mod>[+-]\d+)?$",
    re.IGNORECASE,
)

# Hard limits to prevent abuse (e.g. rolling 9999d9999)
MAX_DICE = 100    # maximum number of dice per roll
MAX_SIDES = 1000  # maximum number of sides per die


@dataclass
class RollResult:
    """Holds every piece of information produced by a single dice roll.

    Attributes:
        notation:  The original notation string provided by the caller (e.g. "2d6+3").
        rolls:     List of individual die results before the modifier is applied.
        modifier:  Flat integer added to (or subtracted from) the sum of rolls.
        total:     Final result: sum(rolls) + modifier.
    """

    notation: str
    rolls: List[int]
    modifier: int
    total: int

    def __str__(self) -> str:
        """Format the result as a human-readable string for display in chat.

        Example output:
            2d6+3: [4 + 2] + 3 = **9**
        """
        # Join individual die results with " + " for readability
        rolls_str = " + ".join(str(r) for r in self.rolls)

        # Build the modifier suffix only when it is non-zero
        if self.modifier > 0:
            mod_str = f" + {self.modifier}"
        elif self.modifier < 0:
            # Use abs() so we get "- 2" instead of "+ -2"
            mod_str = f" - {abs(self.modifier)}"
        else:
            mod_str = ""

        dice_part = f"[{rolls_str}]"
        # Wrap the total in Markdown bold markers (**) for Telegram formatting
        return f"{self.notation}: {dice_part}{mod_str} = **{self.total}**"


def parse_notation(notation: str) -> tuple[int, int, int]:
    """Parse a dice notation string into its numeric components.

    Args:
        notation: A string like "2d6", "1d10+3", or "3d8-1".

    Returns:
        A three-tuple (num_dice, sides, modifier).

    Raises:
        ValueError: If the notation does not match the expected pattern,
                    or if any component falls outside allowed bounds.
    """
    notation = notation.strip()

    # Attempt to match the notation against our compiled regex
    match = _DICE_PATTERN.match(notation)
    if not match:
        raise ValueError(
            f"Invalid dice notation '{notation}'. Use format like 1d10, 2d6+3, 1d10-2."
        )

    num_dice = int(match.group("num"))
    sides = int(match.group("sides"))

    # The modifier group is optional; default to 0 when absent
    mod_str = match.group("mod")
    modifier = int(mod_str) if mod_str else 0

    # Validate bounds to prevent unreasonably large rolls
    if num_dice < 1 or num_dice > MAX_DICE:
        raise ValueError(f"Number of dice must be between 1 and {MAX_DICE}.")
    if sides < 2 or sides > MAX_SIDES:
        raise ValueError(f"Number of sides must be between 2 and {MAX_SIDES}.")

    return num_dice, sides, modifier


def roll(notation: str) -> RollResult:
    """Roll dice described by the given notation string.

    Each individual die is rolled with ``random.randint(1, sides)``, which
    produces a cryptographically-appropriate uniform distribution for game use.
    All individual results are collected in a list so the caller (and player)
    can see every die outcome, not just the final total.

    Args:
        notation: Dice notation string (e.g. '2d6', '1d10+3').

    Returns:
        RollResult with individual rolls, modifier, and total.

    Raises:
        ValueError: If the notation is invalid or out of bounds.
    """
    # Delegate parsing to parse_notation so validation logic lives in one place
    num_dice, sides, modifier = parse_notation(notation)

    # Roll each die independently and collect results
    rolls = [random.randint(1, sides) for _ in range(num_dice)]

    # Sum all dice results and apply the flat modifier
    total = sum(rolls) + modifier

    return RollResult(notation=notation, rolls=rolls, modifier=modifier, total=total)


def roll_cp2020_check(stat: int, skill: int, difficulty: int = 15) -> dict:
    """Perform a Cyberpunk 2020 skill check.

    Core resolution mechanic (CP2020 rulebook, p. 47):
        Roll 1d10, then add the relevant STAT value and SKILL rank.
        If the result meets or exceeds the Difficulty Number (DN), the
        action succeeds.

    Common difficulty numbers:
        9  — Simple       (pick a lock you've done before)
        13 — Average      (drive through light traffic)
        15 — Difficult    (repair a damaged cyberlimb in the field)
        20 — Very Hard    (hack a top-tier corporate ICE)
        25 — Heroic       (shoot a target at 300 m in the dark)

    Args:
        stat:       The relevant stat value (typical range 1–10).
        skill:      The relevant skill rank (typical range 0–10).
        difficulty: The target Difficulty Number to meet or exceed (default 15).

    Returns:
        A dict with the following keys:
            roll       — the raw d10 result (1–10)
            stat       — the stat value that was added
            skill      — the skill rank that was added
            total      — roll + stat + skill
            difficulty — the target number
            success    — True if total >= difficulty, False otherwise
    """
    # Single d10 roll — the heart of every CP2020 resolution
    die_roll = random.randint(1, 10)
    total = die_roll + stat + skill

    return {
        "roll": die_roll,
        "stat": stat,
        "skill": skill,
        "total": total,
        "difficulty": difficulty,
        "success": total >= difficulty,
    }

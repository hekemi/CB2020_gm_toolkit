"""Random encounter generator for Cyberpunk 2020.

Generates flavourful street encounters based on the danger level of the
district the players are moving through.  Each encounter includes:
  - A descriptive event (the actual encounter hook)
  - A specific location type within the district
  - Time of day (affects tone and NPC behaviour)
  - Current weather (Night City's weather is rarely pleasant)

Danger levels mirror the district tiers described in the CP2020 sourcebooks:
  safe       — Corporate or tourist zones with active security presence
  moderate   — Mixed commercial/residential areas; police respond eventually
  dangerous  — Gang-controlled turf; law enforcement mostly absent
  warzone    — Active conflict zones; enter at your own risk
"""

import random
from dataclasses import dataclass
from typing import List

# The four danger tiers that can be requested or generated randomly
DANGER_LEVELS = ["safe", "moderate", "dangerous", "warzone"]

# ---------------------------------------------------------------------------
# ENCOUNTER TABLES
# Each key maps to a list of encounter descriptions for that danger tier.
# All descriptions are written in present-tense to drop the GM straight into
# the moment — read them aloud or paraphrase as needed.
# ---------------------------------------------------------------------------
_ENCOUNTERS: dict[str, List[str]] = {
    # Safe zone — still grimy, but the corps keep a lid on overt violence
    "safe": [
        "A corpo exec walks by flanked by two bodyguards — he's on the phone, oblivious.",
        "Street vendor selling pirated braindances from a beat-up cart.",
        "A media crew is filming a human interest piece on the corner.",
        "NCPD patrol passes by without stopping.",
        "Teenager tags a corporate building with graffiti, then bolts.",
        "A drunk Rockerboy singing outside a closed bar.",
        "A fixer's runner picks up a mysterious package from a drop box.",
        "A food stand owner yells at a customer who tried to run without paying.",
        "A techie is doing repairs on a public terminal, muttering to herself.",
        "Two salary men argue loudly over a missed deadline.",
    ],
    # Moderate — opportunistic crime is the norm; witnesses look away
    "moderate": [
        "Two gangers are shaking down a small shop owner for protection money.",
        "A chase on foot — someone just snatched a courier's bag and is running.",
        "A Ripperdoc's back-alley clinic is operating out of a converted van.",
        "Street dealer offers the party 'something special' — looks nervous.",
        "A fixer approaches with a job offer — 500eb upfront, no questions asked.",
        "Scavengers picking apart an abandoned vehicle; one looks up and stares.",
        "Booster gang tags on every surface — this is their turf.",
        "A netrunner sits jacked in, totally vulnerable in an alley.",
        "Freelance muscle looking for work, prices are 'negotiable'.",
        "Somebody's been shot — witnesses scatter before NCPD arrives.",
    ],
    # Dangerous — life is cheap and everyone knows it
    "dangerous": [
        "A gang of Boosters blocks the road demanding tolls.",
        "Gunshots nearby — two rival gangs are settling a score.",
        "Ambush! A group of scavengers targets the party.",
        "A rogue drone patrols the area, weapons hot.",
        "An NCPD AV hovers overhead — there's a warrant in this district.",
        "A Maelstrom gang member tests a new cyberlimb on a random passerby.",
        "Corpo hit squad moving through the area — someone's being hunted.",
        "An IED left by a gang explodes two blocks away. Chaos erupts.",
        "A Nomad outrider demands the party state their business.",
        "Sniper fire from a rooftop — someone wants someone dead.",
    ],
    # Warzone — uncontrolled, apocalyptic; every decision matters
    "warzone": [
        "Full gang war in progress — automatic fire from multiple sides.",
        "Burning barricades block every exit from this block.",
        "A military-grade combat drone patrols for targets.",
        "Militia checkpoint — heavily armed, shoot first policy.",
        "Mortar rounds land nearby — someone is shelling the district.",
        "Mass brawl involving 20+ combatants spills into the street.",
        "A rogue Arasaka security squad executes anyone on sight.",
        "The buildings are rigged — proximity mines everywhere.",
        "A psychotic full-cyborg (cyberpsycho) tears through the area.",
        "MAX-TAC is inbound — they kill everything in the blast radius.",
    ],
}

# Location types that give each encounter a concrete physical anchor
_LOCATIONS = [
    "a dark alley", "a busy market street", "an underpass",
    "a corporate plaza", "a rooftop", "a collapsed overpass",
    "a neon-lit intersection", "a parking garage", "a bar entrance",
    "a metro station", "a ruined apartment block", "a scrapyard",
]

# Time of day affects NPC density, visibility, and ambient mood
_TIMES_OF_DAY = ["early morning", "noon", "dusk", "midnight", "3 AM"]

# Night City weather — rarely comfortable, always atmospheric
_WEATHER = [
    "acid rain", "heavy smog", "clear but cold", "electrical storm",
    "dense fog", "scorching heat", "light drizzle",
]


@dataclass
class Encounter:
    """A fully described random street encounter.

    Attributes:
        danger_level:  The tier this encounter was generated for.
        description:   The narrative hook — what the players see/hear.
        location:      Where within the district this is taking place.
        time_of_day:   Current time, affecting visibility and activity.
        weather:       Current atmospheric conditions.
    """

    danger_level: str
    description: str
    location: str
    time_of_day: str
    weather: str

    def summary(self) -> str:
        """Return a Markdown-formatted encounter card for a Telegram message.

        Layout groups contextual details (location, time, weather) above the
        narrative description so the GM can set the scene before revealing
        what is happening.
        """
        lines = [
            f"⚠️ **Encounter** [{self.danger_level.upper()}]",
            f"",
            f"📍 Location: {self.location}",
            f"🕐 Time: {self.time_of_day}",
            f"🌧 Weather: {self.weather}",
            f"",
            f"📋 {self.description}",
        ]
        return "\n".join(lines)


def generate_encounter(danger_level: str | None = None) -> Encounter:
    """Generate a random street encounter.

    If a valid danger level is provided, the encounter is drawn only from
    that tier's table.  An invalid or missing value causes the level itself
    to be chosen at random, giving a fully unpredictable result.

    Args:
        danger_level: One of 'safe', 'moderate', 'dangerous', 'warzone'.
                      Chosen randomly if None or unrecognised.

    Returns:
        An Encounter dataclass instance ready to display or use at the table.
    """
    # Fall back to random if the caller passed an unknown level
    if danger_level is None or danger_level not in DANGER_LEVELS:
        danger_level = random.choice(DANGER_LEVELS)

    # Draw independently from each pool so combinations are maximally varied
    description = random.choice(_ENCOUNTERS[danger_level])
    location = random.choice(_LOCATIONS)
    time_of_day = random.choice(_TIMES_OF_DAY)
    weather = random.choice(_WEATHER)

    return Encounter(
        danger_level=danger_level,
        description=description,
        location=location,
        time_of_day=time_of_day,
        weather=weather,
    )

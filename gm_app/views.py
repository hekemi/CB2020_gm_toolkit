"""GM web interface views for CP20-toolkit.

All views except the login page require the GM to be authenticated via
Django's built-in @login_required decorator.  Authentication uses the
standard Django User model — create a GM account with:
    python manage.py createsuperuser

Routes (defined in gm_app/urls.py):
    GET  /gm/             → dashboard (stats overview)
    GET  /gm/players/     → list all registered Telegram users
    GET  /gm/players/<id>/→ a specific player's characters
    GET  /gm/tools/       → GM tools: NPC, encounter, loot, dice (GET params)
    GET  /gm/login/       → login page
    POST /gm/login/       → authenticate
    GET  /gm/logout/      → logout
"""

from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from gm_tools.dice_roller import roll
from gm_tools.encounter import generate_encounter, DANGER_LEVELS
from gm_tools.loot import generate_loot
from gm_tools.npc_generator import generate_npc, ROLES

from .models import Character, TgUser


# ---------------------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------------------

@login_required
def dashboard(request):
    """Show an overview: player count, character count, recent activity."""
    context = {
        "player_count": TgUser.objects.count(),
        "character_count": Character.objects.count(),
        "recent_characters": Character.objects.select_related("tg_user").order_by("-created_at")[:5],
    }
    return render(request, "gm_app/dashboard.html", context)


# ---------------------------------------------------------------------------
# PLAYERS
# ---------------------------------------------------------------------------

@login_required
def players(request):
    """List every registered Telegram user with their character count."""
    user_list = TgUser.objects.prefetch_related("characters").all()
    context = {"players": user_list}
    return render(request, "gm_app/players.html", context)


@login_required
def player_detail(request, telegram_id):
    """Show all characters belonging to a specific Telegram user."""
    player = get_object_or_404(TgUser, telegram_id=telegram_id)
    characters = player.characters.order_by("-created_at")
    context = {"player": player, "characters": characters}
    return render(request, "gm_app/player_detail.html", context)


# ---------------------------------------------------------------------------
# GM TOOLS
# ---------------------------------------------------------------------------

@login_required
def tools(request):
    """GM tools page — NPC generator, encounter, loot, dice roller.

    All tools are triggered via GET query parameters so the GM can bookmark
    specific results and the page stays simple (no JS required).

    Query params:
        tool=npc      [&role=Solo]
        tool=encounter [&danger=dangerous]
        tool=loot     [&wealth=professional]
        tool=roll     &notation=2d6+3
    """
    result = None
    error = None
    tool = request.GET.get("tool")

    if tool == "npc":
        role = request.GET.get("role") or None
        if role and role not in ROLES:
            role = None
        npc = generate_npc(role=role)
        result = {"type": "npc", "data": npc}

    elif tool == "encounter":
        danger = request.GET.get("danger") or None
        enc = generate_encounter(danger_level=danger)
        result = {"type": "encounter", "data": enc}

    elif tool == "loot":
        wealth = request.GET.get("wealth", "street")
        loot = generate_loot(wealth_level=wealth)
        result = {"type": "loot", "data": loot}

    elif tool == "roll":
        notation = request.GET.get("notation", "").strip()
        if notation:
            try:
                roll_result = roll(notation)
                result = {"type": "roll", "data": roll_result}
            except ValueError as exc:
                error = str(exc)

    context = {
        "result": result,
        "error": error,
        "roles": ROLES,
        "danger_levels": DANGER_LEVELS,
        "wealth_levels": ["poor", "street", "professional", "wealthy"],
        "tool": tool,
    }
    return render(request, "gm_app/tools.html", context)


# ---------------------------------------------------------------------------
# ROOT REDIRECT
# ---------------------------------------------------------------------------

def index(request):
    """Redirect / to the dashboard (or login if not authenticated)."""
    return redirect("gm_app:dashboard")

"""The name a person's meeting bot shows up as when they have chosen none.

`VEXA_BOT_NAME_TEMPLATE` is the deployment's default, with `{name}` standing for the person the
bot joins for: `{name} - notetaker` puts "Jana Novakova - notetaker" in the participant list.
A template without the placeholder is one name for everybody; unset, it is "Vexa".

The result fits every platform's guest-name rule. Microsoft Teams is the strictest: letters (of
any script), digits, spaces and `- ' . _ @`. A character outside that set keeps Teams' Join
button disabled, so it is replaced by a space here, where the name is made.
"""
from __future__ import annotations

import os
import re

FALLBACK = "Vexa"
MAX_LEN = 100
_REFUSED = re.compile(r"[^\w \-'.@]", re.UNICODE)


def _person(name: str | None, email: str | None) -> str:
    """The person's display name, or one read off their address: jana.novakova@ → Jana Novakova."""
    if (name or "").strip():
        return name.strip()
    local = (email or "").split("@", 1)[0]
    return " ".join(part.capitalize() for part in re.split(r"[._+]+", local) if part)


def default_bot_name(name: str | None, email: str | None, template: str | None = None) -> str:
    template = (os.getenv("VEXA_BOT_NAME_TEMPLATE") if template is None else template) or ""
    template = template.strip() or FALLBACK
    made = template.replace("{name}", _person(name, email))
    made = re.sub(r"\s+", " ", _REFUSED.sub(" ", made)).strip(" -._'@")
    return made[:MAX_LEN].rstrip() or FALLBACK

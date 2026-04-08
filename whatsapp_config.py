#!/usr/bin/env python3
"""
WhatsApp Auto-Reply Configuration
Contact whitelist, per-contact tone settings, and matching utilities
"""

# Tone instruction map - used by Claude to style replies
TONE_INSTRUCTIONS = {
    "match_sender": (
        "Match the sender's tone and language style. "
        "If they write casually, reply casually. "
        "If they use Urdu/Roman Urdu, reply in the same. "
        "Mirror their energy and formality level."
    ),
    "humorous": (
        "Be light-hearted and funny. Use witty remarks, "
        "playful banter, and casual humor. Keep it friendly "
        "and never offensive. Emojis are welcome."
    ),
    "professional_helpful": (
        "Be professional yet approachable. Provide clear, "
        "helpful answers. Stay on-topic and concise. "
        "Use proper grammar but keep it conversational."
    ),
}

# Whitelisted contacts with per-contact configuration
WHITELISTED_CONTACTS = {
    "ismat baji ufone": {
        "tone": "match_sender",
        "chat_type": "individual",
        "strict_approval": False,
    },
    "chunu abu": {
        "tone": "match_sender",
        "chat_type": "individual",
        "strict_approval": False,
    },
    "nisha2": {
        "tone": "match_sender",
        "chat_type": "individual",
        "strict_approval": False,
    },
    "waqar new": {
        "tone": "match_sender",
        "chat_type": "individual",
        "strict_approval": False,
    },
    "saeed": {
        "tone": "match_sender",
        "chat_type": "individual",
        "strict_approval": True,
    },
    "maslay masael": {
        "tone": "humorous",
        "chat_type": "group",
        "strict_approval": False,
    },
    "sunday afternoon ai": {
        "tone": "professional_helpful",
        "chat_type": "group",
        "strict_approval": False,
    },
}


# Default config applied to contacts NOT in the whitelist.
# Every reply still requires owner approval via the terminal prompt.
DEFAULT_CONTACT_CONFIG = {
    "tone": "match_sender",
    "chat_type": "individual",
    "strict_approval": False,
}


def find_whitelisted_contact(chat_name: str) -> dict | None:
    """
    Look up a chat name in the whitelist using case-insensitive partial matching.

    Returns a dict with keys (name, tone, chat_type, strict_approval) or None.
    """
    if not chat_name:
        return None

    chat_lower = chat_name.strip().lower()

    # Exact match first
    if chat_lower in WHITELISTED_CONTACTS:
        cfg = WHITELISTED_CONTACTS[chat_lower]
        return {"name": chat_lower, **cfg}

    # Partial / substring match (whitelist key found inside chat_name or vice-versa)
    for key, cfg in WHITELISTED_CONTACTS.items():
        if key in chat_lower or chat_lower in key:
            return {"name": key, **cfg}

    return None


def get_contact_config(chat_name: str) -> dict:
    """
    Return contact config for ANY chat name.
    Uses whitelisted config if available, otherwise falls back to DEFAULT_CONTACT_CONFIG.
    Always returns a valid config dict (never None).
    """
    cfg = find_whitelisted_contact(chat_name)
    if cfg:
        return cfg
    return {"name": chat_name.strip().lower(), **DEFAULT_CONTACT_CONFIG}

"""
Raffle detection logic.

A message is considered a raffle announcement when it contains at least one
keyword from ``RAFFLE_KEYWORDS`` (case-insensitive).  The matched keywords are
returned so callers can persist them alongside the message.
"""

import re
import unicodedata

RAFFLE_KEYWORDS: list[str] = [
    "raffle",
    "giveaway",
    "giveaways",
    "win",
    "winner",
    "prize",
    "lucky draw",
    "contest",
    "sweepstake",
    "sweepstakes",
    "airdrop",
    "free",
    "抽奖",   # Chinese: lottery
    "赠送",   # Chinese: giveaway
]


def _is_cjk(keyword: str) -> bool:
    """Return True if ``keyword`` contains CJK (Chinese/Japanese/Korean) characters."""
    return any(unicodedata.category(ch).startswith("Lo") for ch in keyword)


def _build_pattern(keyword: str) -> re.Pattern[str]:
    """Build a compiled regex pattern for ``keyword``.

    ASCII keywords are matched with word boundaries (``\\b``).
    CJK keywords are matched as plain substrings (no word-boundary support in Python
    regex for ideographic scripts).
    """
    escaped = re.escape(keyword)
    if _is_cjk(keyword):
        return re.compile(escaped, re.IGNORECASE)
    return re.compile(r"\b" + escaped + r"\b", re.IGNORECASE)


# Pre-compile patterns once for performance
_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (kw, _build_pattern(kw)) for kw in RAFFLE_KEYWORDS
]


def detect_raffle(text: str) -> list[str]:
    """
    Analyse ``text`` and return a list of matched raffle keywords.

    Returns an empty list when no raffle keywords are found.
    """
    if not text:
        return []
    return [kw for kw, pattern in _PATTERNS if pattern.search(text)]


def is_raffle(text: str) -> bool:
    """Return ``True`` if the message looks like a raffle announcement."""
    return bool(detect_raffle(text))

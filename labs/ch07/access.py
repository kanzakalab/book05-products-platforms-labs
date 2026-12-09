"""Chapter 7, cross-book topic: the offline screen must be readable by everyone. Contrast is the ratio
defined in the Web Content Accessibility Guidelines; every status needs a spoken label in Bangla and
English for screen readers.

    python3 labs/ch07/access.py
"""

from __future__ import annotations


def luminance(hex_colour: str) -> float:
    def channel(c: int) -> float:
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(fore: str, back: str) -> float:
    a, b = sorted((luminance(fore), luminance(back)), reverse=True)
    return round((a + 0.05) / (b + 0.05), 2)


STATES = {   # what the screen shows, the colour of its age text, and its screen-reader labels
    "recent copy": {"age colour": "#9AA0A6", "labels": {"en": "Offline. Updated 2 days ago.", "bn": ""}},
    "old copy": {"age colour": "#B3261E", "labels": {"en": "Too old to answer. Connect to update.",
                                                     "bn": "উত্তর দেওয়া যাবে না"}},
    "waiting to send": {"age colour": "#5F6368", "labels": {"en": "3 notes waiting to send.", "bn": ""}},
}


def problems(states: dict = STATES, background: str = "#FFFFFF", minimum: float = 4.5) -> list[str]:
    out = []
    for name, s in states.items():
        ratio = contrast(s["age colour"], background)
        if ratio < minimum:
            out.append(f"{name}: contrast {ratio} below {minimum}")
        out += [f"{name}: no {lang} label" for lang in ("bn", "en") if not s["labels"].get(lang)]
    return out


if __name__ == "__main__":
    for p in problems():
        print(p)

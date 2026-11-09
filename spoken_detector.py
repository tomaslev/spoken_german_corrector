import re

FILLER = re.compile(r"\b(äh+m*|ähm+|um+|uh+|erm+|ehm+|hm+|mhm)\b", re.IGNORECASE)
REPEATED_WORD = re.compile(r"\b(\w+)\s+\1\b", re.IGNORECASE)
ELLIPSIS = re.compile(r"\.\.\.|…")

def spoken_signals(text):
    signals = []
    if FILLER.search(text):
        signals.append("filler")
    if REPEATED_WORD.search(text):
        signals.append("repeated_word")
    if ELLIPSIS.search(text):
        signals.append("ellipsis")
    if "\n" in text:
        signals.append("line_break")
    return signals

def is_spoken(text):
    signals = spoken_signals(text)
    if "line_break" in signals:
        return False
    return len(signals) > 0
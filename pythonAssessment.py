
import re
import sys
from collections import Counter


# Treat alphabetic sequences as words and use the same rule for all word metrics.
WORD_PATTERN = re.compile(r"[A-Za-z]+")


def _extract_words(text: str) -> list[str]:
    """Return all words in lowercase, ignoring numbers and punctuation."""
    return WORD_PATTERN.findall(text.lower())


def count_specific_word(text: str, search_word: str) -> int:
    """Count case-insensitive, non-overlapping occurrences of a substring.

    This deliberately uses substring matching: searching for "art" also
    matches the "art" in "article". An empty search string returns 0.
    """
    if not text or not search_word:
        return 0
    return text.lower().count(search_word.lower())


def identify_most_common_word(text: str) -> str:
    """Return the most frequent word, or an empty string if there are no words.

    If multiple words share the highest count, the word appearing first in
    the text is returned.
    """
    words = _extract_words(text)
    if not words:
        return ""
    return Counter(words).most_common(1)[0][0]


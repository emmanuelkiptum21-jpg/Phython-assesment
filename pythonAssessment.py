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


def calculate_average_word_length(text: str) -> float:
    """Return the average number of letters per word as a float."""
    words = _extract_words(text)
    if not words:
        return 0.0
    total_letters = sum(len(word) for word in words)
    return total_letters / len(words)


def count_paragraphs(text: str) -> int:
    """Count non-empty body paragraphs, ignoring standalone Markdown headings."""
    if not text or not text.strip():
        return 0

    blocks = re.split(r"(?:\r?\n[ \t]*){2,}", text.strip())
    count = 0
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        # A standalone Markdown title/section heading is not a body paragraph.
        if all(re.match(r"^#{1,6}\s+", line) for line in lines):
            continue
        count += 1
    return count


def count_sentences(text: str) -> int:
    """Count sentence-ending punctuation while accounting for common abbreviations.

    This lightweight approach handles repeated punctuation and quotation marks.
    It ignores standalone Markdown headings, protects titles such as "Dr.",
    and treats "Inc." as an abbreviation when followed by a lowercase word.
    It is a practical heuristic, not a full NLP sentence parser.
    """
    if not text or not text.strip():
        return 0

    # Headings are labels, not sentences in the article body.
    cleaned_text = "\n".join(
        line for line in text.strip().splitlines()
        if not re.match(r"^\s*#{1,6}\s+", line)
    )

    # Protect abbreviations that do not normally signal sentence boundaries.
    abbreviations = re.compile(
        r"\b(?:Mr|Mrs|Ms|Dr|Prof|Ltd|Co|Jr|Sr|St|No|etc)\.",
        flags=re.IGNORECASE,
    )
    cleaned_text = abbreviations.sub(
        lambda match: match.group().replace(".", "<DOT>"), cleaned_text
    )

    # In this context, "Inc." is an abbreviation before a lowercase continuation,

    cleaned_text = re.sub(
        r"(?i:\bInc)\.(?=\s+[a-z])", "Inc<DOT>", cleaned_text)
    sentence_endings = re.findall(
        r"[.!?]+(?:['\"”’)]*|\s+|$)", cleaned_text
    )
    return len(sentence_endings)


def read_article() -> str:
    """Read a multi-line article; enter END on its own line when finished."""
    print("Type your news article below.")
    print("Press Enter for blank lines between paragraphs, then type END on its own line.")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break

        if line.strip().upper() == "END":
            break
        lines.append(line)

    return "\n".join(lines).strip()


def run_tests() -> None:
    """Run sample checks for normal cases and edge cases."""
    assert count_specific_word("News news NEWS", "news") == 3
    assert count_specific_word("newspaper and news", "news") == 2
    assert count_specific_word("No matching term", "football") == 0
    assert count_specific_word("some text", "") == 0

    assert identify_most_common_word("AI helps. AI grows!") == "ai"
    assert identify_most_common_word("cat dog") == "cat"  # first word wins a tie
    assert identify_most_common_word("123 !!!") == ""

    assert calculate_average_word_length("AI is useful") == 10 / 3
    assert calculate_average_word_length("... 123") == 0.0

    assert count_paragraphs("First paragraph.\n\nSecond paragraph.") == 2
    assert count_paragraphs("# Title\n\nBody paragraph.") == 1
    assert count_paragraphs("  \n\n  ") == 0

    assert count_sentences("Hello! How are you? I am fine.") == 3
    assert count_sentences("The value is 3.14. It is pi.") == 2
    assert count_sentences("Dr. Lee works at ACME Inc. She studies AI.") == 2
    assert count_sentences("   ") == 0

    print("All sample tests passed.")


def main() -> None:
    """Collect an article and display all five text-analysis results."""
    article = read_article()

    if not article:
        print("No article text was entered. Please run the program again and paste an article.")
        return

    search_word = input("Enter the word or substring you want to count: ").strip()
    if not search_word:
        print("No search word was entered; its count will be 0.")

    results = [
        ("Specific word/substring count", count_specific_word(article, search_word)),
        ("Most common word", identify_most_common_word(article) or "No words found"),
        ("Average word length", f"{calculate_average_word_length(article):.2f}"),
        ("Paragraph count", count_paragraphs(article)),
        ("Sentence count", count_sentences(article)),
    ]

    print("\n--- News Article Analysis ---")
    for label, result in results:
        print(f"{label}: {result}")


if __name__ == "__main__":
    if "--test" in sys.argv:
        run_tests()
    else:
        main()
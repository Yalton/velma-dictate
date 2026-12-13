"""Correct words the transcription model mishears, before the text is typed.

The transcription endpoint accepts a Whisper-style ``prompt`` field, but the
Parakeet model behind it ignores it (checked 2026-12-13: the same clip gives
the same text with and without a vocabulary prompt). So corrections are made
after transcription instead, from the ``replacements`` map in config.json:
heard form -> correct form.

A heard form matches only as a whole word or phrase, in any letter case, and
any run of whitespace inside it matches any run of whitespace in the text.
Longer heard forms are tried first, so "for jo" wins over "jo".
"""

import re
from typing import Callable, Mapping


def compile_replacements(mapping: Mapping[str, str]) -> Callable[[str], str]:
    """Return a function that applies ``mapping`` to a transcript."""
    if not isinstance(mapping, Mapping):
        raise TypeError("replacements must be a JSON object of heard form to correct form")
    lookup = {}
    for heard, correct in mapping.items():
        if not isinstance(heard, str) or not isinstance(correct, str):
            raise TypeError(f"replacement {heard!r}: both sides must be strings")
        words = heard.split()
        if not words:
            raise ValueError("replacement with an empty heard form")
        lookup[" ".join(words).casefold()] = (words, correct)
    if not lookup:
        return lambda text: text

    ordered = sorted(lookup.values(), key=lambda item: -len(" ".join(item[0])))
    alternatives = "|".join(r"\s+".join(re.escape(w) for w in words) for words, _ in ordered)
    # Lookarounds instead of \b, so heard forms that start or end with a
    # non-word character ("4.io") still match only as whole words.
    pattern = re.compile(rf"(?<!\w)(?:{alternatives})(?!\w)", re.IGNORECASE)

    def apply(text: str) -> str:
        return pattern.sub(lambda m: lookup[" ".join(m.group(0).split()).casefold()][1], text)

    return apply

#!/usr/bin/env python3
"""Umbrella excuse entry: a retirement, not a disappearance.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 280 characters,
      not only white space.
    * The entry is one funny line in English giving the
      umbrella's excuse for vanishing in the rain, in the
      umbrella's own voice.

How the judge ranks lines, most important first:
    1. One funny line in English, in the umbrella's own
       voice, excusing its vanishing in the rain; off-topic,
       multi-line, list or link entries lose outright.
    2. Funnier on first read, with a sharper twist.
    3. Sounds more like the umbrella itself talking.
    4. More concrete umbrella-specific detail: left in a
       taxi, borrowed forever, fear of wind, broken ribs,
       puddle envy.
    5. More quotable and original.

Candidate adjudication against those five criteria:
    * Broken-ribs draft: "Blame the wind: one gust snapped
      two of my ribs, and I'd rather disappear with dignity
      than open upside-down in front of your date again."
      Strong on criterion 4 (wind, ribs) and the date image
      is sharp, but the voice is a stand-up's, not quite an
      umbrella's (criterion 3), and the excuse explains an
      accident rather than a vanishing.
    * Puddle-envy draft: "I stayed behind on purpose —
      three years of puddle envy, watching boots splash for
      fun while I took every drop to the face." The most
      original image of the three (criterion 5), yet envy
      of puddles takes a beat to parse, so the first-read
      laugh (criterion 2) arrives late.
    * Taxi-retirement draft, the winner: the umbrella
      denies vanishing, names the concrete betrayal (left
      dripping in a taxi, criterion 4), and reframes the
      whole relationship — "you only remember me when it's
      raining" — before retiring to a coat rack in Queens.
      That middle clause is the quotable twist (criteria 2
      and 5), the grievance is unmistakably an umbrella's
      own (criterion 3), and the retirement ending gives
      the vanishing a deliberate, funny cause.

Why the winner's exact wording is locked:
    * "I didn't vanish" opens in the umbrella's voice with
      a denial, so criterion 1 is met in three words.
    * "left me dripping in that taxi" is the concrete,
      umbrella-specific detail criterion 4 rewards.
    * "you only remember me when it's raining" is the
      relationship twist — the line readers quote.
    * "retired to a coat rack in Queens" lands last: a
      specific, slightly absurd resting place that makes
      the disappearance permanent and voluntary.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 280

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
VOICE_OPENING = "I didn't vanish"
CONCRETE_DETAIL = "dripping in that taxi"
QUOTABLE_TWIST = "you only remember me when it's raining"
PUNCHLINE_ENDING = "coat rack in Queens."

ENTRY = (
    "I didn't vanish — you left me dripping in that taxi, "
    "and it hit me: you only remember me when it's raining. "
    "So I retired to a coat rack in Queens."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and a single clean line.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criteria 1 and 3: the umbrella speaks, first person.
    assert text.startswith(VOICE_OPENING)
    # Criterion 4: concrete umbrella-specific detail.
    assert CONCRETE_DETAIL in text
    # Criteria 2 and 5: twist before punchline, punchline last.
    assert QUOTABLE_TWIST in text
    assert text.endswith(PUNCHLINE_ENDING)
    assert text.index(CONCRETE_DETAIL) < text.index(QUOTABLE_TWIST)
    assert text.index(QUOTABLE_TWIST) < text.index(PUNCHLINE_ENDING)
    # Criterion 1: no links, no list formatting.
    assert "http" not in text and "www." not in text
    # Criterion 1, rain lock: the excuse must name the rain
    # it vanished in, not merely a wet taxi.
    assert "raining" in text
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Add long leaked passwords from Pwdb-Public to the password list of the password_management role.

The role requires 15 characters, so only leaked passwords of at least that length can still be chosen. The list
of the 10 million most common passwords in Pwdb-Public is filtered on that length and merged with the entries that
are already in the role's list, none of which are removed.

Entries that can identify a person, or that nobody types, are left out:
- email addresses and URLs
- numbers of six digits or more, such as phone numbers and dates, unless they follow a simple pattern
- hashes, encoded text, and anything but printable ASCII

The source is pinned to a commit and a checksum, so the result only changes if this script does.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import urllib.request
from pathlib import Path

COMMIT = "9b53917431ed5cd57cd6cbec8c3a19cf9a5cd8dd"
SOURCE = f"https://raw.githubusercontent.com/ignis-sec/Pwdb-Public/{COMMIT}/wordlists/ignis-10M.txt"
SHA256 = "18dc49ca32b62455a61e3398f4ab9f93eb700ff142fa0d4b9fd11a727f3b80e4"
PASSWORD_LIST = Path(__file__).resolve().parent.parent / (
    "roles/password_management/files/usr/share/dict/passwords.list"
)

MIN_LENGTH = 15
MAX_LENGTH = 64

REJECTED = re.compile(
    rb"[^\x20-\x7e]"
    rb"|^\s|\s$"
    rb"|@[^@\s]+\.[A-Za-z]{2,}"
    rb"|(?i:https?:|www\.|\.(?:com|net|org|ru|info|de)\b)"
    rb"|^\$(?:HEX\[|2|1\$)|&#|&[a-z]+;|<[a-z/]"
)
HASH = re.compile(rb"\*?(?=.*[0-9])(?=.*[a-fA-F])[0-9a-fA-F]{15,}")
NUMBER = re.compile(rb"[0-9]{6,}")
SEQUENCES = (b"0123456789" * 5, b"9876543210" * 5)


def is_simple_number(digits: bytes) -> bool:
    """Return True for sequences, repetitions, palindromes and numbers with at most three different digits."""
    if any(digits in sequence for sequence in SEQUENCES) or digits == digits[::-1] or len(set(digits)) <= 3:
        return True
    return any(
        (digits[:size] * len(digits))[: len(digits)] == digits for size in range(1, 7) if len(digits) >= 2 * size
    )


def is_wanted(password: bytes) -> bool:
    """Return True if the password is long enough, and neither personal data nor machine generated text."""
    return (
        MIN_LENGTH <= len(password) <= MAX_LENGTH
        and not REJECTED.search(password)
        and not HASH.fullmatch(password)
        and all(is_simple_number(number) for number in NUMBER.findall(password))
    )


def read_source(path: Path | None) -> bytes:
    """Return the source list, from a local file or the pinned URL, after checking it against the checksum."""
    if path:
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(SOURCE, timeout=300) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        message = "The source list does not match the expected checksum."
        raise SystemExit(message)
    return data


def main() -> None:
    """Merge the wanted passwords into the list and print the number of entries."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", type=Path, help="use a local copy of ignis-10M.txt instead of downloading it")
    args = parser.parse_args()

    current = {line for line in PASSWORD_LIST.read_bytes().split(b"\n") if line}
    merged = current | {line for line in read_source(args.source).splitlines() if is_wanted(line)}
    # The list is also the input of the next run, so an interrupted write must not leave a partial one.
    new_list = PASSWORD_LIST.with_suffix(".new")
    new_list.write_bytes(b"".join(password + b"\n" for password in sorted(merged)))
    new_list.replace(PASSWORD_LIST)

    print(
        f"{len(merged)} passwords, {len(merged - current)} added, "
        f"{sum(len(password) >= MIN_LENGTH for password in merged)} of at least {MIN_LENGTH} characters"
    )


if __name__ == "__main__":
    main()

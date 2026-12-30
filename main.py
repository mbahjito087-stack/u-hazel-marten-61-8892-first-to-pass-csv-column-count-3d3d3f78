#!/usr/bin/env python3
"""Count CSV fields per line.

Fields are separated by commas that lie outside double-quoted sections.
A double quote opens a quoted section that runs until the next double
quote; a doubled double quote ("") inside a quoted section is one
literal double quote and does not close the section.  The field count
of a line is 1 + the number of commas outside quotes (so an empty
line has 1 field).

Usage:
    main.py <input> <output>   read input file, write output file
    main.py <input>            read input file, write stdout
    main.py                    read stdin, write stdout
"""

import re
import sys

# Only quotes and commas can change the count, so quoted lines are
# scanned at those positions only; unquoted lines use str.count.
_SPECIAL = re.compile(r'[",]')


def count_fields(line):
    """Return the number of CSV fields in a single line."""
    if '"' not in line:
        return line.count(",") + 1
    commas = 0
    in_quotes = False
    skip_pos = -1  # position of the 2nd quote of a doubled pair
    n = len(line)
    for match in _SPECIAL.finditer(line):
        i = match.start()
        if i == skip_pos:
            continue
        if line[i] == '"':
            if in_quotes and i + 1 < n and line[i + 1] == '"':
                # Doubled quote inside a quoted section: one literal
                # quote; the section stays open.
                skip_pos = i + 1
                continue
            in_quotes = not in_quotes
        elif not in_quotes:
            commas += 1
    return commas + 1


def split_lines(text):
    """Split file content into lines.

    CRLF, LF, and a lone CR all terminate a line.  A trailing
    terminator does not create an extra empty line, but a blank line
    before it does count:
    "a\\n" -> ["a"], "a\\n\\n" -> ["a", ""], "\\n" -> [""], "" -> [].
    A final line without a terminator still counts.
    """
    if text == "":
        return []
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.endswith("\n"):
        text = text[:-1]
    return text.split("\n")


def solve(text):
    return "".join("%d\n" % count_fields(line) for line in split_lines(text))


def main(argv):
    if len(argv) >= 3:
        with open(argv[1], "rb") as fh:
            data = fh.read()
        result = solve(data.decode("utf-8"))
        with open(argv[2], "wb") as fh:
            fh.write(result.encode("utf-8"))
    elif len(argv) == 2:
        with open(argv[1], "rb") as fh:
            data = fh.read()
        sys.stdout.write(solve(data.decode("utf-8")))
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data.decode("utf-8")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

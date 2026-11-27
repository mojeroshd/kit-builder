#!/usr/bin/env python3
"""csv_io — the ONE csv import in the first-party tree
(v2.11, K1 / item 40a).

Python's csv module terminates rows with CRLF by default,
and a CSV that becomes hash-bound packet content changes
bytes under platform newline translation (the lab's
packet-CSV defect, v2.10). The v2.10 guard against it
pattern-matched writer SPELLINGS in source text — it
could not see a writer spelled `writer(f)`, a writer
reached through getattr, or a forbidden value held in a
variable (`lt = '\\r\\n'`). K1's removal is at the value
level: direct csv usage is deleted, all CSV output goes
through `write_csv()` below (which enforces
`lineterminator='\\n'` and, for path targets,
`newline=''`), all CSV input goes through
`dict_reader()`, and a raw `csv` import anywhere else in
the guard scope fails the ban check
(scripts/test_v211_batch9.py K1-2;
scripts/test_fix3_packet_csv.py as re-shaped by
CE-B9-1). Vendored trees (research/TOOLS) and test
files are outside the scope, per the standing guard's
own exclusion.

This module is the single import site by construction:
it is the only file in scope whose source contains a
csv import, and the ban check keeps it that way.
"""

import csv
import io
from pathlib import Path

# Re-exported so the TSV consumer (unexpected_text_scan)
# needs no csv import of its own.
QUOTE_NONE = csv.QUOTE_NONE
QUOTE_MINIMAL = csv.QUOTE_MINIMAL


def write_csv(target, fieldnames, rows=()):
    """Write CSV through the one enforced construction.

    `target` is a filesystem path or a text stream.
    A path is opened with newline='' and UTF-8 encoding
    (no platform translation of the row terminators);
    a stream is written as-is (the caller owns its
    newline discipline — StringIO has none). Rows are
    mappings keyed by `fieldnames`; the header is
    written first. The lineterminator is ALWAYS '\\n':
    there is no parameter to change it, because a
    configurable terminator is the value-blind shape
    this module exists to delete.

    For a stream target, returns the underlying
    csv.DictWriter (still open) so callers that
    interleave row production with other work can keep
    writing through the same enforced writer. For a
    path target the file is written and closed inside
    the call — pass every row in `rows` — and None is
    returned.
    """
    if isinstance(target, (str, Path)):
        with open(target, "w", newline="",
                  encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames,
                                    lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow(row)
        return None
    writer = csv.DictWriter(target, fieldnames,
                            lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return writer


def dict_reader(source, **kwargs):
    """The one DictReader construction in scope.

    `source` is CSV text or a text stream; keyword
    arguments forward to csv.DictReader unchanged
    (delimiter, quoting, strict, ...). Reading produces
    no bytes, so no terminator discipline applies; the
    passthrough exists so the import ban is total —
    no consumer needs a csv import of its own.
    """
    if isinstance(source, str):
        source = io.StringIO(source)
    return csv.DictReader(source, **kwargs)

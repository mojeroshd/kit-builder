"""CSV writer that neutralises spreadsheet formula injection in text cells."""

from __future__ import annotations

import csv

_TRIGGERS = ("=", "+", "-", "@", "\t", "\r")


def _is_number(text: str) -> bool:
    try:
        float(text)
        return True
    except ValueError:
        return False


def neutralize(value):
    first = value.lstrip(" \t\r\n")[:1] if isinstance(value, str) else ""
    if isinstance(value, str) and first in _TRIGGERS and not _is_number(value):
        return "'" + value
    return value


class SafeDictWriter(csv.DictWriter):
    def writerow(self, rowdict):
        return super().writerow({k: neutralize(v) for k, v in rowdict.items()})

    def writerows(self, rowdicts):
        for row in rowdicts:
            self.writerow(row)

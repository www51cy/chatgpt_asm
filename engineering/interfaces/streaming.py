"""Append-only, schema-checked CSV streaming for long ASM observations.

Unlike write_table(), this writer never materializes the iterable and never
rewrites an existing table. Existing headers are checked before append.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from state_matrix import NULL


class CsvStreamWriter:
    def __init__(self, path, fields: Sequence[str], *, append: bool = False,
                 flush_every: int = 1):
        self.path = Path(path)
        self.fields = tuple(fields)
        if not self.fields or len(set(self.fields)) != len(self.fields):
            raise ValueError("CSV fields must be nonempty and unique")
        if type(flush_every) is not int or flush_every < 1:
            raise ValueError("flush_every must be an integer >= 1")
        self.flush_every = flush_every
        self.count = 0
        self.path.parent.mkdir(parents=True, exist_ok=True)
        exists = self.path.exists() and self.path.stat().st_size > 0
        if append and exists:
            with self.path.open("r", encoding="utf-8-sig", newline="") as check:
                header = next(csv.reader(check), None)
            if tuple(header or ()) != self.fields:
                raise ValueError("existing CSV header does not match requested schema")
            self._stream = self.path.open("a", encoding="utf-8", newline="")
            self._writer = csv.DictWriter(self._stream, fieldnames=self.fields,
                                          extrasaction="raise", lineterminator="\\r\\n")
        else:
            if exists and not append:
                raise FileExistsError(self.path)
            self._stream = self.path.open("w", encoding="utf-8-sig", newline="")
            self._writer = csv.DictWriter(self._stream, fieldnames=self.fields,
                                          extrasaction="raise", lineterminator="\\r\\n")
            self._writer.writeheader()
            self._stream.flush()

    def write(self, row: Mapping[str, object]):
        if set(row) != set(self.fields):
            raise ValueError("row does not match declared CSV schema")
        normalized = {}
        for field in self.fields:
            value = row[field]
            if value is None:
                value = NULL
            elif isinstance(value, (dict, list, tuple, set)):
                raise TypeError(f"field {field!r} must be scalar; encode structured values as JSON")
            normalized[field] = value
        self._writer.writerow(normalized)
        self.count += 1
        if self.count % self.flush_every == 0:
            self._stream.flush()

    def write_rows(self, rows: Iterable[Mapping[str, object]]):
        for row in rows:
            self.write(row)
        return self.count

    def flush(self):
        self._stream.flush()

    def close(self):
        if not self._stream.closed:
            self._stream.flush()
            self._stream.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False

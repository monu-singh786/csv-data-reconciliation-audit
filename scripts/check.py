"""Offline verifier. Run with --help for arguments."""

import argparse
import csv
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def label(value):
    return isinstance(value, str) and bool(value.strip()) and "\x00" not in value


def local(name):
    require(label(name) and "\\" not in name, "expected a relative path")
    p = Path(name)
    require(
        not p.anchor
        and p.parts
        and ".." not in p.parts
        and p.as_posix() == name
        and ":" not in name,
        "unsafe path",
    )
    require(not any(x.is_symlink() for x in [p, *p.parents]), "symlink in path")
    require(not p.exists() or p.is_file(), "expected regular file")
    return p


def validate_quotes(text):
    # csv.reader(strict=True) still accepts stray quotes in unquoted fields.
    start, quoted = True, False
    i = 0
    while i < len(text):
        c = text[i]
        if c == '"':
            if quoted and text[i + 1 : i + 2] == '"':
                i += 1
            elif quoted:
                quoted = False
            else:
                require(start, "quote inside unquoted field")
                quoted = True
        start = not quoted and c in ",\r\n"
        i += 1


def table(name):
    path = local(name)
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    validate_quotes(text)
    with io.StringIO(text, newline="") as f:
        rows = list(csv.reader(f, strict=True))
    require(len(rows) > 1, "need a header and data")
    header = rows.pop(0)
    require(
        all(label(x) for x in header) and len(set(header)) == len(header),
        "empty or duplicate header",
    )
    for n, row in enumerate(rows, 2):
        require(
            len(row) == len(header) and all("\x00" not in x for x in row),
            f"invalid record {n}",
        )
    return (
        header,
        [tuple(row) for row in rows],
        hashlib.sha256(raw).hexdigest(),
    )


def differences(counter):
    return [{"row": row, "count": count} for row, count in sorted(counter.items())]


def main():
    parser = argparse.ArgumentParser(
        description="Compare CSV row multisets or verify a left lookup join"
    )
    parser.add_argument("plan")
    parser.add_argument("--out")
    args = parser.parse_args()
    config = read(local(args.plan))
    require(
        isinstance(config, dict)
        and set(config) in ({"before", "after"}, {"before", "after", "lookup", "key"}),
        "invalid comparison plan",
    )
    require(
        not local(config["before"]).samefile(local(config["after"])),
        "provide distinct snapshots",
    )
    header, before, a = table(config["before"])
    actual, after, b = table(config["after"])
    hashes = {"before": a, "after": b}
    unmatched = Counter()
    unused = 0
    if "lookup" in config:
        fields, rows, hashes["lookup"] = table(config["lookup"])
        key = config["key"]
        require(
            key in header
            and key in fields
            and set(header) & set(fields) == {key}
            and len(fields) > 1,
            "invalid join schema",
        )
        i, j = header.index(key), fields.index(key)
        lookup = {}
        for row in rows:
            require(
                label(row[j]) and row[j] not in lookup, "blank or duplicate lookup key"
            )
            lookup[row[j]] = row[:j] + row[j + 1 :]
        unmatched = Counter(row[i] for row in before if row[i] not in lookup)
        unused = len(set(lookup) - {row[i] for row in before})
        before = [row + lookup.get(row[i], ("",) * (len(fields) - 1)) for row in before]
        header += fields[:j] + fields[j + 1 :]
    expected, observed = Counter(before), Counter(after)
    report = {
        "sha256": hashes,
        "expected_header": header,
        "actual_header": actual,
        "expected_records": len(before),
        "actual_records": len(after),
        "unmatched_keys": unmatched,
        "unused_lookup_keys": unused,
        "rows_compared": header == actual,
    }
    if header == actual:
        report.update(
            missing=differences(expected - observed),
            extra=differences(observed - expected),
        )
    review = bool(unmatched or header != actual or expected != observed)
    report["requires_review"] = review
    if args.out:
        with local(args.out).open("x", encoding="utf-8") as out:
            json.dump(report, out, sort_keys=True, indent=2)
    return report, review


if __name__ == "__main__":
    try:
        report, review = main()
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        sys.exit(int(bool(review)))
    except (
        csv.Error,
        ValueError,
        OSError,
        KeyError,
        TypeError,
        OverflowError,
        RecursionError,
    ) as error:
        print(
            "Check failed",
            str(error) if type(error) is ValueError else type(error).__name__,
            file=sys.stderr,
        )
        sys.exit(2)

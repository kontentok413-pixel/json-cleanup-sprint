"""Emit the JSON Cleanup Sprint Node.js entry to entry.txt.

Design choices:
- Reads stdin synchronously via fs.readFileSync(0, "utf8") and trims once so
  empty/whitespace input degrades to [] instead of throwing a parse error.
- Deduplicates in a single O(n) pass with a Map keyed by numeric id, setting
  only when absent so the first record wins with all fields intact.
- Sorts surviving values with an explicit `<` / `>` comparator rather than
  subtraction to avoid any overflow/precision surprises across safe integers.
- Writes compact JSON directly to stdout with no extra logging.
"""

import os
from pathlib import Path

ENTRY = r'''"use strict";

const fs = require("node:fs");

const raw = fs.readFileSync(0, "utf8").trim();
const records = raw ? JSON.parse(raw) : [];

// Single-pass dedupe: keep the first record per id with all fields intact.
const byId = new Map();
for (const record of records) {
  const { id } = record;
  if (!byId.has(id)) {
    byId.set(id, record);
  }
}

// Explicit comparison avoids subtraction precision/overflow issues on large safe integers.
const sorted = Array.from(byId.values()).sort((a, b) =>
  a.id < b.id ? -1 : a.id > b.id ? 1 : 0
);

process.stdout.write(`${JSON.stringify(sorted)}\n`);
'''


def main() -> None:
    if not ENTRY.strip() or not (1 <= len(ENTRY) <= 1000):
        raise ValueError(f"ENTRY must be 1-1000 non-whitespace chars, got {len(ENTRY)}")

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "entry.txt").write_text(ENTRY, encoding="utf-8")


if __name__ == "__main__":
    main()

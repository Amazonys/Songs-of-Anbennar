#!/usr/bin/env python3
"""
Anbennar SoS Race Table -> RACE.txt Exporter
=============================================
Reads the filled-in anbennar_sos_races.xlsx and writes one SoS-format
<INTERNAL_STRING>.txt file per race into an output directory.

Usage:
    python export_races.py [path_to_xlsx] [output_dir]

Defaults:
    xlsx       = anbennar_sos_races.xlsx (same folder)
    output_dir = ./race_files_out

HOW IT WORKS
------------
The spreadsheet has one row per race (plus a "Humans (reference)" row which is
skipped on export). Each column maps to a field in the race file. Columns fall
into a few shapes, and the exporter formats each accordingly:

  * SCALAR        -> KEY: value,
  * NESTED_OBJ    -> KEY: { <pasted key:val lines> },     (PROPERTIES, TOURIST, etc.)
  * LIST_BLOCK    -> KEY: [ <pasted list items> ],        (FOOD, TECH, EQUIPMENT_*)
  * KV_BLOCK      -> KEY: { <pasted key:val lines> },     (BOOST, WORK, CLIMATE, ...)
  * RAW_BLOCK     -> KEY: { <pasted verbatim> },          (STATS, ROOM_FLOOR_OVERRIDE)

Blank cells are skipped entirely (the field is omitted from the output), EXCEPT
required structural fields. Block cells are emitted only if they contain text.

The exact output structure mirrors the vanilla race files (HUMAN.txt etc.):
top-level scalars, PROPERTIES{}, file refs, TOURIST{}, HOME, TECH[], PREFERRED{},
POPULATION{}, TRAITS{}, RESOURCE{}, STATS{}, SPRITE/ICON, BOOST{}, EQUIPMENT[].
"""

import sys
import os
from pathlib import Path
from openpyxl import load_workbook


# ----------------------------------------------------------------------------
# Field layout definition: describes how to render each column and the order /
# nesting of the output file. This is the single source of truth for export.
#
# Each entry is one of:
#   ("scalar", HEADER)                      -> KEY: val,
#   ("rawblock", HEADER, BRACE)             -> KEY: { ...} or [ ...] (verbatim paste)
#   ("listblock", HEADER)                   -> KEY: [ items ],
#   ("kvblock", HEADER)                     -> KEY: { key:val lines },
#   ("open", LITERAL_KEY)                   -> LITERAL_KEY: {        (open a nested group)
#   ("close",)                              -> }                     (close nested group)
#   ("open_list", LITERAL_KEY)              -> LITERAL_KEY: [
#   ("close_list",)                         -> ],
#   ("literal", TEXT)                       -> emit TEXT as-is
#
# Indentation is handled automatically by depth.
# ----------------------------------------------------------------------------

LAYOUT = [
    ("scalar", "PLAYABLE"),

    ("open", "PROPERTIES"),
    ("scalar", "HEIGHT"),
    ("scalar", "WIDTH"),
    ("scalar", "BABY_DAYS"),
    ("scalar", "CHILD_DAYS"),
    ("scalar", "ADULT_AT_DAY"),
    ("scalar", "CORPSE_DECAY"),
    ("scalar", "SLEEPS"),
    ("scalar", "SLAVE_PRICE"),
    ("scalar", "SLAVE_PRICE_RECOVERY"),
    ("scalar", "RAID_MERCINARY"),
    ("close",),

    ("scalar", "BIO_FILE"),
    ("scalar", "BIO_FILE_SPECIFIC"),
    ("scalar", "KING_FILE"),
    ("scalar", "WORLD_NAME_FILE"),
    ("scalar", "RAID_TEXT_FILE"),
    ("scalar", "RAIDER_NAME_FILE"),

    ("open", "TOURIST"),
    ("scalar", "OCCURENCE"),
    ("scalar", "CREDITS"),
    ("scalar", "TOURIST_TEXT_FILE"),
    ("close",),

    ("scalar", "HOME"),

    ("listblock", "TECH"),
    ("kvblock", "MILITARY_SUPPLY_USE"),

    ("open", "PREFERRED"),
    ("listblock", "FOOD"),
    ("listblock", "DRINK"),
    ("kvblock", "ROAD"),
    ("kvblock", "STRUCTURE"),
    ("kvblock", "POOL"),
    ("kvblock", "WORK"),
    ("kvblock", "OTHER_RACES"),
    ("kvblock", "OTHER_RACES_REVERSE"),
    ("kvblock", "BUILDING_OVERRIDE"),
    ("close",),

    ("open", "POPULATION"),
    ("scalar", "POP_MAX", "MAX"),       # (kind, header, output_key_override)
    ("scalar", "POP_GROWTH", "GROWTH"),
    ("kvblock", "CLIMATE"),
    ("kvblock", "TERRAIN"),
    ("close",),

    ("kvblock", "TRAITS"),
    ("kvblock", "RESOURCE"),
    ("kvblock", "RESOURCE_GROOMING"),

    ("rawblock", "STATS", "{"),
    ("kvblock", "STATS_ON_SPAWN"),

    ("scalar", "SPRITE_FILE"),
    ("scalar", "ICON_SMALL"),
    ("scalar", "ICON_BIG"),
    ("rawblock", "ROOM_FLOOR_OVERRIDE", "{"),

    ("kvblock", "BOOST"),

    ("listblock", "EQUIPMENT_NOT_ENABLED"),
    ("listblock", "EQUIPMENT_ENABLED"),
]


def clean_block_text(text):
    """Normalize a pasted multi-line block: strip trailing whitespace per line,
    drop fully-blank leading/trailing lines, preserve internal structure."""
    if text is None:
        return ""
    lines = str(text).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    lines = [ln.rstrip() for ln in lines]
    # trim leading/trailing empties
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def indent(text, depth):
    """Indent every non-empty line of text by `depth` tabs."""
    pad = "\t" * depth
    out = []
    for ln in text.split("\n"):
        if ln.strip():
            out.append(pad + ln)
        else:
            out.append("")
    return "\n".join(out)


def render_race(row_values):
    """row_values: dict of header -> cell value (str or None). Returns file text."""
    lines = []
    depth = 0

    def emit(s):
        lines.append(s)

    for entry in LAYOUT:
        kind = entry[0]

        if kind == "open":
            key = entry[1]
            emit("\t" * depth + f"{key}: {{")
            depth += 1

        elif kind == "close":
            depth -= 1
            emit("\t" * depth + "},")

        elif kind == "scalar":
            header = entry[1]
            out_key = entry[2] if len(entry) > 2 else header
            val = row_values.get(header)
            if val is None or str(val).strip() == "":
                continue
            v = str(val).strip()
            emit("\t" * depth + f"{out_key}: {v},")

        elif kind == "listblock":
            header = entry[1]
            out_key = entry[2] if len(entry) > 2 else header
            body = clean_block_text(row_values.get(header))
            if not body:
                continue
            emit("\t" * depth + f"{out_key}: [")
            emit(indent(body, depth + 1))
            emit("\t" * depth + "],")

        elif kind == "kvblock":
            header = entry[1]
            out_key = entry[2] if len(entry) > 2 else header
            body = clean_block_text(row_values.get(header))
            if not body:
                continue
            emit("\t" * depth + f"{out_key}: {{")
            emit(indent(body, depth + 1))
            emit("\t" * depth + "},")

        elif kind == "rawblock":
            header = entry[1]
            brace = entry[2] if len(entry) > 2 else "{"
            out_key = entry[3] if len(entry) > 3 else header
            body = clean_block_text(row_values.get(header))
            if not body:
                # Emit an empty STATS block so the field exists structurally
                if brace == "{":
                    emit("\t" * depth + f"{out_key}: {{")
                    emit("\t" * depth + "},")
                continue
            close = "}" if brace == "{" else "]"
            emit("\t" * depth + f"{out_key}: {brace}")
            emit(indent(body, depth + 1))
            emit("\t" * depth + f"{close},")

        elif kind == "literal":
            emit(entry[1])

    return "\n".join(lines) + "\n"


def main():
    script_dir = Path(__file__).resolve().parent
    xlsx_path = Path(sys.argv[1]) if len(sys.argv) > 1 else script_dir / "anbennar_sos_races.xlsx"
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else script_dir / "race_files_out"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Reading: {xlsx_path}")
    wb = load_workbook(xlsx_path, data_only=True)
    ws = wb["Races"]

    # Row 2 holds headers; data starts row 3 (Humans reference) then 4+.
    header_row = 2
    headers = {}
    for col in range(1, ws.max_column + 1):
        h = ws.cell(row=header_row, column=col).value
        if h:
            headers[col] = str(h).strip()

    # Build a header->column index for quick lookup
    count = 0
    for row in range(3, ws.max_row + 1):
        race_name = ws.cell(row=row, column=1).value
        internal = ws.cell(row=row, column=2).value
        if not race_name or not internal:
            continue
        # Skip the reference row
        if "reference" in str(race_name).lower():
            print(f"  Skipping reference row: {race_name}")
            continue

        row_values = {}
        for col, header in headers.items():
            row_values[header] = ws.cell(row=row, column=col).value

        text = render_race(row_values)
        internal_str = str(internal).strip()
        out_file = out_dir / f"{internal_str}.txt"
        with open(out_file, "w", encoding="cp1252", errors="replace") as f:
            f.write(text)
        print(f"  Wrote {out_file.name} ({len(text)} chars)")
        count += 1

    print(f"\nDone. Exported {count} race files to {out_dir}")


if __name__ == "__main__":
    main()

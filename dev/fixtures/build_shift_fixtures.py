"""Build synthetic mock-io fixtures for the ranger shifts test cases.

Every row is made up: invented ranger names and ids. The frames only carry the columns the
workflow reads from the resolved leg frame (what `process_patrol_segments_details` returns
with `map_to_titles: false`): choice codes already shown as display names.

Planted shape (Africa/Nairobi, UTC+3), the test cases assert it:
  1 Dec 21:00  Night  Amani, Baraka
  2 Dec 00:30  Night  Amani                 (same night as the 21:00 leg)
  2 Dec 21:00  Night  Baraka, Chege
  2 Dec 19:30  Night  Chege                 (starts before 20:00: not counted)
  3 Dec 10:00  Joint  Amani, Chege
  3 Dec 14:00  Joint  Amani                 (same calendar day)
  3 Dec 22:00  Night  Amani
  4 Dec 10:00  Routine Dalili               (not selected)
Expected with Night + Joint:
  Amani  Night 2  Joint 1  Total 2
  Baraka Night 2  Joint 0  Total 2
  Chege  Night 1  Joint 1  Total 2

Run:  python dev/fixtures/build_shift_fixtures.py
"""

import json
import uuid
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent / "shifts"
OUT.mkdir(exist_ok=True)


def fid(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"ranger-shifts-fixture/{name}"))


# (start UTC, purpose, participants)
LEGS = [
    ("2026-12-01T18:00:00Z", "Night", ["Ranger Amani", "Ranger Baraka"]),
    ("2026-12-01T21:30:00Z", "Night", ["Ranger Amani"]),
    ("2026-12-02T18:00:00Z", "Night", ["Ranger Baraka", "Ranger Chege"]),
    ("2026-12-02T16:30:00Z", "Night", ["Ranger Chege"]),
    ("2026-12-03T07:00:00Z", "Joint", ["Ranger Amani", "Ranger Chege"]),
    ("2026-12-03T11:00:00Z", "Joint", ["Ranger Amani"]),
    ("2026-12-03T19:00:00Z", "Night", ["Ranger Amani"]),
    ("2026-12-04T07:00:00Z", "Routine", ["Ranger Dalili"]),
]


def legs_frame(rows) -> pd.DataFrame:
    data = []
    for i, (start, purpose, people) in enumerate(rows):
        s = pd.Timestamp(start)
        data.append(
            {
                "patrol_id": fid(f"patrol/{i}"),
                "patrol_segment_id": fid(f"segment/{i}"),
                "patrol_type": "routine_patrol",
                "segment_start": s,
                "segment_end": s + pd.Timedelta(hours=3),
                "patrol_segment_details": json.dumps({"patrol_purpose": purpose, "participants": people}),
                "patrol_type_details": None,
            }
        )
    cols = [
        "patrol_id", "patrol_segment_id", "patrol_type", "segment_start", "segment_end",
        "patrol_segment_details", "patrol_type_details",
    ]
    df = pd.DataFrame(data, columns=cols)
    df["segment_start"] = pd.to_datetime(df["segment_start"], utc=True)
    df["segment_end"] = pd.to_datetime(df["segment_end"], utc=True)
    return df


def patrols_frame(n: int) -> pd.DataFrame:
    return pd.DataFrame({"id": [fid(f"patrol/{i}") for i in range(n)], "serial_number": list(range(1, n + 1)), "state": "done"})


for name, rows in (("base", LEGS), ("empty", [])):
    legs = legs_frame(rows)
    d = OUT / name
    d.mkdir(exist_ok=True)
    legs.to_parquet(d / "legs.parquet", index=False)
    legs.to_parquet(d / "legs-resolved.parquet", index=False)
    patrols_frame(len(rows)).to_parquet(d / "patrols.parquet", index=False)
print("fixtures written to", OUT)


import csv
import json

from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "backend" / "data"
CSV_FILE = DATA_DIR / "typing_samples.csv"

FIELDNAMES = [
    "timestamp",
    "username",
    "mode",
    "dwell_times",
    "flight_times",
    "error_rate"
]

def initialize_csv():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not CSV_FILE.exists():
        with CSV_FILE.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=FIELDNAMES
            )
            writer.writeheader()

def save_sample(sample):
    initialize_csv()
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "username": sample.username,
        "mode": sample.mode,
        "dwell_times": json.dumps(sample.dwell_times),
        "flight_times": json.dumps(sample.flight_times),
        "error_rate": sample.error_rate
    }
    with CSV_FILE.open(
        "a",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES
        )
        writer.writerow(record)


def load_samples():
    initialize_csv()
    samples = []
    with CSV_FILE.open(
        "r",
        newline="",
        encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:

            samples.append({
                "timestamp": row["timestamp"],
                "username": row["username"],
                "mode": row["mode"],
                "dwell_times": json.loads(row["dwell_times"]),
                "flight_times": json.loads(row["flight_times"]),
                "error_rate": float(row["error_rate"])
            })
    return samples

def load_user_profiles():
    samples = load_samples()
    profiles = {}
    for sample in samples:
        if sample["mode"] != "enroll":
            continue

        username = sample["username"]

        if username not in profiles:
            profiles[username] = []

        profiles[username].append(sample)
    return profiles

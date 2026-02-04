import os
import json
import csv
import tkinter as tk
from tkinter import filedialog
from datetime import datetime

def parse_ts_to_month(ts_value: str):
    if not ts_value or not isinstance(ts_value, str):
        return None
    try:
        ts_value = ts_value.replace("Z", "+00:00")
        dt = datetime.fromisoformat(ts_value)
        return f"{dt.year:04d}-{dt.month:02d}"
    except Exception:
        return None

def to_bool(x):
    if isinstance(x, bool):
        return x
    if isinstance(x, str):
        return x.strip().lower() in ("true", "1", "yes", "y")
    if isinstance(x, (int, float)):
        return x != 0
    return False

def to_int(x, default=0):
    try:
        return int(x)
    except Exception:
        return default


def combine_json_files(directory, output_filename="combined_output.json"):
    combined_data = []  
    
    for filename in os.listdir(directory):
        if filename.endswith(".json"):
            file_path = os.path.join(directory, filename)
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    combined_data.extend(data)
                    print(f"Successfully loaded: {filename}")
            except json.JSONDecodeError:
                print(f"Error decoding JSON in file: {filename}")
            except Exception as e:
                print(f"Error reading {filename}: {e}")
    
    print(f"Combined JSON data saved as {output_filename}")

    if not combined_data:
        print("Ball dropped (files not given in the right format)")
        return
    
    ARTIST_KEY = "master_metadata_album_artist_name"
    TS_KEY = "ts"
    MS_KEY = "ms_played"
    SKIP_KEY = "skipped"
    INCOG_KEY = "incognito_mode"

    stats = {}  

    for row in combined_data:
        if not isinstance(row, dict):
            continue
        month = parse_ts_to_month(row.get(TS_KEY))
        artist = row.get(ARTIST_KEY)
        if not month or not artist or str(artist).strip() == "":
            continue
        artist = str(artist).strip()
        ms_played = to_int(row.get(MS_KEY), 0)
        skipped = to_bool(row.get(SKIP_KEY))
        incog = to_bool(row.get(INCOG_KEY))

        key = (month, artist)
        if key not in stats:
            stats[key] = {
                "month": month,
                "artist": artist,
                "total_ms_played": 0,
                "plays": 0,
                "skip_count": 0,
                "incognito_plays": 0,
                "incognito_ms_played": 0,
            }

        acc = stats[key]
        acc["total_ms_played"] += ms_played
        acc["plays"] += 1
        if skipped:
            acc["skip_count"] += 1
        if incog:
            acc["incognito_plays"] += 1
            acc["incognito_ms_played"] += ms_played

    summary_rows = list(stats.values())

    for r in summary_rows:
        total_ms = r["total_ms_played"]
        plays = r["plays"]

        r["total_minutes"] = total_ms / 1000 / 60
        r["total_hours"] = total_ms / 1000 / 60 / 60
        r["skip_rate"] = (r["skip_count"] / plays) if plays else 0.0
        r["incognito_rate"] = (r["incognito_plays"] / plays) if plays else 0.0

    summary_rows.sort(key=lambda r: (r["month"], -r["total_ms_played"]))

    fieldnames = [
        "month",
        "artist",
        "total_ms_played",
        "plays",
        "skip_count",
        "incognito_plays",
        "incognito_ms_played",
        "total_minutes",
        "total_hours",
        "skip_rate",
        "incognito_rate",
    ]

    with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(summary_rows)

    print(f"Put this file in the power BI Template :0 : {output_filename}")

def create_gui():
    root = tk.Tk() 
    root.title("Musical Ballz")
    root.withdraw()  

    folder_path = filedialog.askdirectory(title="Musical balls file finder")
    if folder_path:
        print(f"Folder path: {folder_path}")
        combine_json_files(folder_path, "combined_spotify_history.csv")
        print("Currently balling")
    else:
        print("You didn't choose a folder :( .")
    
    root.quit()  

create_gui()
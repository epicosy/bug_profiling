import json
from collections import Counter
from pathlib import Path

import pandas as pd


def export_prompt_summary():
    rows = []
    fields = {"model": "display_model", "search_mode": "search_mode", "search_focus": "search_focus"}

    for path in sorted(Path("prompts").glob("*.json")):
        with path.open(encoding="utf-8") as file:
            data = json.load(file)

        row = {"session_id": path.stem}
        for column, field in fields.items():
            counts = Counter(entry[field] for entry in data.get("entries", []) if entry.get(field) is not None)
            if len(counts) == 1:
                row[column] = next(iter(counts))
            elif counts:
                row[column] = "multi (" + ", ".join(f"{value} - {count}" for value, count in counts.items()) + ")"
            else:
                row[column] = ""
        rows.append(row)

    pd.DataFrame(rows, columns=["session_id", *fields]).to_csv("results/prompt_summary.csv", index=False)


logs = pd.read_excel("data/annotation_history.xlsx", sheet_name="logs")
durations = logs.groupby("cve_id", as_index=False)["duration"].sum()
print(durations)
print("Total duration:", durations["duration"].sum())
print("Mean duration:", durations["duration"].mean())
print("Minimum duration:", durations["duration"].min())
print("Maximum duration:", durations["duration"].max())
export_prompt_summary()
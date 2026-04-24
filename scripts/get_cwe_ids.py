import pandas as pd
from typing import Dict
from pathlib import Path

from pydantic_cwe.loader import Loader
from pydantic_cwe.models import Weakness

TARGET_VULNERABILITY_MAPPINGS = ['Allowed-with-Review', 'Allowed']
TARGET_ABSTRACTIONS = {"Variant", "Base", "Class"}

root_path = Path(__file__).parent.parent
data_path = root_path / "data"


def get_valid_weaknesses() -> Dict[int, Weakness]:
    cwe_loader = Loader()
    catalog = cwe_loader.load()
    relationships = catalog.get_weakness_memberships()
    total_cwe_count = 0

    sta_categories = {}

    for category in catalog.get_ordered_categories():
        if category.name.startswith("Comprehensive Categorization"):
            sta_categories[category.id] = category.name

    weaknesses = {}

    for weakness in catalog.get_ordered_weaknesses():
        total_cwe_count += 1
        if weakness.status == 'Deprecated':
            continue

        if weakness.mapping_notes['Usage'] not in TARGET_VULNERABILITY_MAPPINGS:
            continue

        if weakness.abstraction not in TARGET_ABSTRACTIONS:
            continue

        weakness_relationships = relationships[weakness.id]
        comprehensive_category_id = weakness_relationships.intersection(sta_categories.keys())
        comprehensive_category = sta_categories.get(comprehensive_category_id.pop())
        comprehensive_category = comprehensive_category.replace("Comprehensive Categorization: ", "")

        weaknesses[weakness.id] = {
            "cwe_id": weakness.id,
            "name": weakness.name,
            "abstraction": weakness.abstraction,
            "category": comprehensive_category
        }

    print(f"Found {len(weaknesses)} valid CWEs out of {total_cwe_count} total CWEs")

    return weaknesses

entries = get_valid_weaknesses()
df = pd.DataFrame(entries.values())

df.to_csv(data_path / "cwe_ids.csv", index=False)

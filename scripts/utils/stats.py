import pandas as pd
from pathlib import Path

root_path = Path(__file__).parent.parent.parent
data_path = root_path / "data"

dataset_path = data_path / "final_dataset.csv"
dataset = pd.read_csv(dataset_path)

software_types = dataset["software_type"].unique()
programming_languages = dataset["language"].unique()
functional_areas = dataset["functional_area"].unique()
operations = dataset["operation_label"].unique()
errors = dataset["error_label"].unique()
failures = dataset["primary_impact_label"].unique()

print(f"Software Types ({len(software_types)}):", software_types)
print(f"Functional Areas ({len(functional_areas)}):", functional_areas)
print(f"Programming Languages ({len(programming_languages)}):", programming_languages)
print(f"Operations ({len(operations)}):", operations)
print(f"Errors ({len(errors)}):", errors)
print(f"Failures ({len(failures)}):", failures)

op_class = {
    "Data Type": ["Call" , "Calculate" , "Declare" , "Evaluate"],
    "Data Check": ["Validate" , "Sanitize" , "Verify"],
    "Memory": ["Read", "Write", "Clear", "Dereference", "Reassign"]
}
total = []

for op_class, ops in op_class.items():
    print(f"Operation Grouping:", op_class)

    for operation in ops:
        op_set = dataset[dataset["operation_label"] == operation]
        op_cves = op_set["cve_id"].unique()
        total.extend(op_cves)
        if len(op_cves) > 0:
            print(f"\tOperation: {operation}, CVEs: {op_cves}")

print(len(total))

multi_impact_cases = dataset[dataset["secondary_impact_labels"] != "-"]
print(multi_impact_cases["primary_impact_label"].value_counts())
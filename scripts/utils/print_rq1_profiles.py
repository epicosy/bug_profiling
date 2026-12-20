# Predefined profiles previously used in RQ1:
# - M1: Missing | Data Checks | Web App | Data Processing | PHP | 37.9% (22)
#   m1_profile = missing_data_processing_df[
#       (missing_data_processing_df["operation_family"] == "Data Checks")
#       & (missing_data_processing_df["language"] == "PHP")
#       & (missing_data_processing_df["software_type"] == "Web App")
#   ]
# - I1: Incorrect | Data Type | - | Data Processing | C | 6.9% (4)
#   i1_profile = incorrect_data_processing_df[
#       (incorrect_data_processing_df["operation_family"] == "Data Type")
#       & (incorrect_data_processing_df["language"] == "C")
#   ]
#
# Previous predefined profiles table:
# cause     category    software type functional category language support
# Missing   Data Checks Web App       Data Processing     PHP      37.9% (22)
# Incorrect Data Type   -             Data Processing     C        6.9% (4)

import pandas as pd
from pathlib import Path

# Define paths
root_path = Path(__file__).parent.parent.parent
data_path = root_path / "data"

functional_area_families = {
    "File Processing": "Data Processing",
    "Number Processing": "Data Processing",
    "String Processing": "Data Processing",
    "Authentication": "Security Mechanisms",
    "Security Enforcement": "Security Mechanisms"
}

operation_families = {
    "Validate": "Data Check",
    "Verify": "Data Check",
    "Sanitize": "Data Check",
    "Calculate": "Data Type",
    "Call": "Data Type",
    "Evaluate": "Data Type",
    "Declare": "Data Type",
    "Dereference": "Memory",
    "Reassign": "Memory"
}


def load_and_preprocess_dataset(dataset_path=None):
    """Load and preprocess the dataset for RQ1 profile computation."""
    if dataset_path is None:
        dataset_path = data_path / "final_dataset.csv"

    dataset = pd.read_csv(dataset_path)
    dataset = dataset[dataset["cause_label"] != "-"]
    dataset["primary_impact_label"] = dataset["primary_impact_label"].apply(
        lambda x: "DoS" if x == "Denial of Service" else x
    )

    dataset["functional_family"] = dataset["functional_area"].apply(
        lambda x: functional_area_families.get(x, x)
    )
    dataset["operation_family"] = dataset["operation_label"].apply(
        lambda x: operation_families.get(x, x)
    )

    return dataset


def compute_rq1_profiles(dataset=None):
    """Compute all RQ1 bug profiles across operation family, language, and software type."""
    if dataset is None:
        dataset = load_and_preprocess_dataset()

    profiles_data = []

    for cause, prefix in [("Missing", "m"), ("Incorrect", "i")]:
        sub_df = dataset[dataset["cause_label"] == cause]
        cause_size = len(sub_df)
        if cause == "Missing":
            columns = ["operation_family", "functional_family", "language", "software_type"]
        else:
            columns = ["operation_family", "functional_family", "language"]

        grouped = (
            sub_df.groupby(columns)
            .agg(
                count=("repo_path", "size"),
                projects=("repo_path", "nunique"),
            )
            .reset_index()
        )
        grouped = grouped.sort_values(
            by=["count"] + columns,
            ascending=[False] + [True] * len(columns),
        ).reset_index(drop=True)

        for idx, row in grouped.iterrows():
            count = int(row["count"])
            pct = (count / cause_size) * 100 if cause_size > 0 else 0.0
            profiles_data.append(
                {
                    "profile": f"{prefix}{idx + 1}",
                    "cause": cause,
                    "operation category": row["operation_family"],
                    "software type": row["software_type"] if cause == "Missing" else "-",
                    "functional category": row["functional_family"],
                    "language": row["language"],
                    "support": f"{pct:.1f}% ({count})",
                    "projects": int(row["projects"]),
                }
            )

    return pd.DataFrame(profiles_data)


def main():
    """Main entry point to compute and print RQ1 profiles table."""
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 1000)

    profiles_table = compute_rq1_profiles()
    print(profiles_table.to_string(index=False))


if __name__ == "__main__":
    main()

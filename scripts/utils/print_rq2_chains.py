import sys
from pathlib import Path
import pandas as pd

# Define paths
root_path = Path(__file__).parent.parent.parent
data_path = root_path / "data"

if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))

from scripts.utils.print_rq1_profiles import (
    load_and_preprocess_dataset,
    compute_rq1_profiles,
)


def compute_baseline_distributions(dataset=None):
    """
    Compute baseline distributions of errors and failures by cause.

    Cells are formatted as 'percentage (count)' with percentages computed
    column-wise within each error/failure type.
    """
    if dataset is None:
        dataset = load_and_preprocess_dataset()

    # Errors cross-tabulation
    err_crosstab = pd.crosstab(dataset["cause_label"], dataset["error_label"])
    err_col_totals = err_crosstab.sum(axis=0)
    err_pct = (err_crosstab / err_col_totals) * 100

    # Failures cross-tabulation
    fail_crosstab = pd.crosstab(dataset["cause_label"], dataset["primary_impact_label"])
    fail_col_totals = fail_crosstab.sum(axis=0)
    fail_pct = (fail_crosstab / fail_col_totals) * 100

    def format_cells(counts, pcts):
        res = counts.copy().astype(str)
        for row in counts.index:
            for col in counts.columns:
                c = int(counts.loc[row, col]) if pd.notna(counts.loc[row, col]) else 0
                p = pcts.loc[row, col] if pd.notna(pcts.loc[row, col]) else 0.0
                res.loc[row, col] = f"{p:.1f}% ({c})"
        return res

    err_formatted = format_cells(err_crosstab, err_pct)
    fail_formatted = format_cells(fail_crosstab, fail_pct)

    err_formatted.columns = pd.MultiIndex.from_tuples([("errors", col) for col in err_formatted.columns])
    fail_formatted.columns = pd.MultiIndex.from_tuples([("failures", col) for col in fail_formatted.columns])

    baseline_table = pd.concat([err_formatted, fail_formatted], axis=1)
    baseline_table = baseline_table.reindex(["Missing", "Incorrect"])
    baseline_table.index.name = "cause"

    return baseline_table


def compute_rq2_chains(dataset=None, target_profiles=None):
    """
    Compute dominant manifestations (error-failure chains) enabled by bug profiles.

    Outputs a table with columns: profile, error, failure, and support (percentage (counts) within profile).
    """
    if dataset is None:
        dataset = load_and_preprocess_dataset()

    profiles_df = compute_rq1_profiles(dataset)

    if target_profiles is None:
        target_profiles = ["m1", "i1"]

    chains_data = []

    for profile_id in target_profiles:
        matching_profiles = profiles_df[profiles_df["profile"] == profile_id]
        if matching_profiles.empty:
            continue
        p_row = matching_profiles.iloc[0]

        mask = (
            (dataset["cause_label"] == p_row["cause"])
            & (dataset["operation_family"] == p_row["operation category"])
            & (dataset["functional_family"] == p_row["functional category"])
            & (dataset["language"] == p_row["language"])
        )
        if p_row["software type"] != "-":
            mask = mask & (dataset["software_type"] == p_row["software type"])

        p_cases = dataset[mask]
        profile_size = len(p_cases)

        grouped = (
            p_cases.groupby(["error_label", "primary_impact_label"])
            .size()
            .reset_index(name="count")
        )
        grouped = grouped.sort_values(
            by=["count", "error_label", "primary_impact_label"],
            ascending=[False, True, True],
        ).reset_index(drop=True)

        for _, r in grouped.iterrows():
            cnt = int(r["count"])
            pct = (cnt / profile_size) * 100 if profile_size > 0 else 0.0
            chains_data.append(
                {
                    "profile": profile_id,
                    "error": r["error_label"],
                    "failure": r["primary_impact_label"],
                    "support": f"{pct:.1f}% ({cnt})",
                }
            )

    return pd.DataFrame(chains_data)


def main():
    """Main entry point to compute and print RQ2 baseline and chains tables."""
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 1000)

    dataset = load_and_preprocess_dataset()

    print("Baseline distributions of error and failures by cause:")
    baseline_table = compute_baseline_distributions(dataset)
    print(baseline_table.to_string())

    print("\nDominant manifestations enabled by top 2 bug profiles:")
    chains_table = compute_rq2_chains(dataset)
    print(chains_table.to_string(index=False))


if __name__ == "__main__":
    main()

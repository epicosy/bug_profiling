import pandas as pd
from pathlib import Path

# Define paths
root_path = Path(__file__).parent.parent.parent
data_path = root_path / "data"

# Load dataset
dataset_path = data_path / "final_dataset.csv"
dataset = pd.read_csv(dataset_path)

functional_area_families = {
    "File Processing": "Data Processing",
    "Number Processing": "Data Processing",
    "String Processing": "Data Processing",
    "Authentication": "Security Mechanisms",
    "Security Enforcement": "Security Mechanisms"
}

operation_families = {
    "Validate": "Data Checks",
    "Verify": "Data Checks",
    "Sanitize": "Data Checks",
    "Calculate": "Data Type",
    "Call": "Data Type",
    "Evaluate": "Data Type",
    "Declare": "Data Type"
}

dataset["functional_family"] = dataset["functional_area"].apply(lambda x: functional_area_families[x] if x in functional_area_families else x)
dataset["operation_family"] = dataset["operation_label"].apply(lambda x: operation_families[x] if x in operation_families else x)

missing_df = dataset[dataset["cause_label"] == "Missing"]
incorrect_df = dataset[dataset["cause_label"] == "Incorrect"]


def create_heatmap_data(df, x_col, y_col):
    """
    Create heatmap/table data for the given columns.
    Returns counts and percentages.
    """
    # Create cross-tabulation for counts
    counts = pd.crosstab(df[y_col], df[x_col])

    # Calculate percentages relative to the total number of entries
    percentages = (counts / len(df)) * 100

    return counts, percentages


def add_total_row(counts, percentages, total_cases):
    """
    Add a Total row at the bottom summing column-wise across total cases.
    """
    total_counts = counts.sum(axis=0)
    total_percentages = (total_counts / total_cases) * 100 if total_cases > 0 else total_counts * 0

    counts_with_total = counts.copy()
    counts_with_total.loc["Total"] = total_counts

    percentages_with_total = percentages.copy()
    percentages_with_total.loc["Total"] = total_percentages

    return counts_with_total, percentages_with_total


def format_combined(counts, percentages):
    """
    Format table cells as 'count (percentage%)'.
    """
    combined = counts.copy().astype(str)
    for row in counts.index:
        for col in counts.columns:
            c = int(counts.loc[row, col]) if pd.notna(counts.loc[row, col]) else 0
            p = percentages.loc[row, col]
            combined.loc[row, col] = f"{c} ({p:.1f}%)"
    return combined


def print_heatmap_table(cause_type, x_col, y_col, table_format="combined"):
    """
    Print table for the given cause_type and column combination.

    Args:
        cause_type (str): Should be either "Missing" or "Incorrect".
        x_col (str): The column name for the context dimension.
        y_col (str): The column name for the operation label.
        table_format (str): Output format ('combined', 'counts', 'percentages', 'all').
    """
    filtered_data = dataset[dataset["cause_label"] == cause_type]
    counts, percentages = create_heatmap_data(filtered_data, y_col, x_col)

    counts_total, percentages_total = add_total_row(counts, percentages, len(filtered_data))
    combined = format_combined(counts_total, percentages_total)

    title = f"{cause_type} Cause Label: {x_col.replace('_', ' ').title()} × {y_col.replace('_', ' ').title()}"
    print("\n" + "=" * len(title))
    print(title)
    print("=" * len(title))

    if table_format in ("combined", "all"):
        if table_format == "all":
            print("\nCombined (Count and Percentage):")
        else:
            print()
        print(combined)

    if table_format in ("counts", "all"):
        print("\nCounts:")
        print(counts_total)

    if table_format in ("percentages", "all"):
        print("\nPercentages (%):")
        print(percentages_total.round(1))


def print_3way_table(x_col, y_col="operation_label", cause_col="cause_label", table_format="combined"):
    """
    Print 3-way cross-tabulation table (cause * operation * dimension).
    """
    title = f"3-Way Table: {cause_col.replace('_', ' ').title()} × {y_col.replace('_', ' ').title()} × {x_col.replace('_', ' ').title()}"
    print("\n" + "=" * len(title))
    print(title)
    print("=" * len(title))
    cause_series = pd.Categorical(dataset[cause_col], categories=["Missing", "Incorrect"], ordered=True)
    counts = pd.crosstab([cause_series, dataset[y_col]], dataset[x_col], rownames=[cause_col, y_col])
    
    cause_totals = dataset[cause_col].value_counts()
    cause_denominators = counts.index.get_level_values(cause_col).astype(str).map(cause_totals).fillna(0).to_numpy()
    percentages = (counts.div(cause_denominators, axis=0)).fillna(0.0) * 100

    total_counts = counts.sum(axis=0)
    total_percentages = (total_counts / len(dataset)) * 100 if len(dataset) > 0 else total_counts * 0

    counts_total = counts.copy()
    counts_total.loc[("Total", ""), :] = total_counts

    percentages_total = percentages.copy()
    percentages_total.loc[("Total", ""), :] = total_percentages

    combined = format_combined(counts_total, percentages_total)

    if table_format in ("combined", "all"):
        if table_format == "all":
            print("\nCombined (Count and Percentage):")
        else:
            print()
        print(combined)

    if table_format in ("counts", "all"):
        print("\nCounts:")
        print(counts_total)

    if table_format in ("percentages", "all"):
        print("\nPercentages (% of category):")
        print(percentages_total.round(1))


def main():
    """Main function to execute the script."""
    import argparse

    # Define column combinations for the heatmaps / tables
    combinations = [
        ("software_type", "operation_label"),
        ("functional_area", "operation_label"),
        ("language", "operation_label")
    ]

    # Set up command-line argument parsing
    parser = argparse.ArgumentParser(description="Generate table versions of heatmaps for context × operation relationships.")
    parser.add_argument("--cause-type", choices=["missing", "incorrect", "both", "all"], default="both",
                        help="Specify the cause type to analyze: Missing, Incorrect, or both (default)")
    parser.add_argument("--format", choices=["combined", "counts", "percentages", "all"], default="combined",
                        help="Table format: count with percentage 'count (pct%%)' (default), counts only, percentages only, or all")
    parser.add_argument("--three-way", action="store_true",
                        help="Also print full 3-way tables (cause × operation × dimension)")
    args = parser.parse_args()

    print("Creating heatmap tables for context × operation relationships...")

    # Determine which cause types to process
    cause_types = []

    if args.cause_type in ("both", "missing", "all"):
        cause_types.append("Missing")
    if args.cause_type in ("both", "incorrect", "all"):
        cause_types.append("Incorrect")

    # Create individual tables for each combination and cause type
    for cause_type in cause_types:
        print(f"\nProcessing {cause_type} cause type...")
        for x_col, y_col in combinations:
            print(f"  Printing table for {x_col} × {y_col}...")
            print_heatmap_table(cause_type, x_col, y_col, table_format=args.format)

    if args.three_way or args.cause_type == "all":
        print("\nProcessing 3-way tables (cause × operation × dimension)...")
        for x_col, y_col in combinations:
            print_3way_table(x_col, y_col, table_format=args.format)

    print("\nDone!")


if __name__ == "__main__":
    main()

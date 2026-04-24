import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import seaborn as sns
import json
from pathlib import Path

# Define paths
root_path = Path(__file__).parent.parent.parent
data_path = root_path / "data"
figures_path = root_path / "figures"

# Load dataset
dataset_path = data_path / "dataset.csv"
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
print(missing_df[['operation_family', 'software_type', 'functional_family', 'language']].value_counts())
incorrect_df = dataset[dataset["cause_label"] == "Incorrect"]
print(incorrect_df[['operation_family', 'functional_family', 'language']].value_counts())

def create_heatmap_data(df, x_col, y_col):
    """
    Create heatmap data for the given columns.
    Returns counts and percentages.
    """
    # Create cross-tabulation for counts
    counts = pd.crosstab(df[y_col], df[x_col])

    # Calculate percentages relative to the total number of entries
    percentages = (counts / len(df)) * 100

    return counts, percentages

def plot_heatmap_figure(cause_type, x_col, y_col, save=True):
    """
    Create a single heatmap for the given cause_type and column combination.

    Args:
        cause_type (str): Should be either "Missing" or "Incorrect".
        x_col (str): The column name for the x-axis.
        y_col (str): The column name for the y-axis.
        save (bool): Whether to save the figure.
    """
    # Filter dataset for the specified cause_label
    filtered_data = dataset[dataset["cause_label"] == cause_type]

    # Create figure
    plt.figure(figsize=(10, 8))

    # Get counts and percentages
    counts, percentages = create_heatmap_data(filtered_data, y_col, x_col)

    # Load sankey.json to get colors
    config_path = root_path / "config" / "plots" / "sankey.json"
    with open(config_path, 'r') as f:
        sankey_config = json.load(f)

    # Get first and last colors from the node color array
    node_colors = sankey_config["sankey_theme"]["node"]["color"]
    first_color = sankey_config["sankey_theme"]["bgcolor"]
    last_color = node_colors[-1]  # "#2A3145"

    # Create custom colormap
    custom_cmap = mcolors.LinearSegmentedColormap.from_list("custom", [first_color, last_color])

    # Plot percentage heatmap with custom colormap
    ax = sns.heatmap(
        percentages, 
        annot=True, 
        fmt=".1f", 
        cmap=custom_cmap,
        annot_kws={"fontsize": 14},  # Increase font size for percentages
        cbar_kws={'label': 'Percentage (%)'},
        linewidths=3,  # Add small margins between cells,
        linecolor="white",
#        linecolor="#ecf4f9ff",
    )

    # Set figure background to transparent
    plt.gcf().patch.set_alpha(0.0)

    # Increase colorbar label font size
    cbar = ax.collections[0].colorbar
    cbar.ax.yaxis.label.set_fontsize(14)

    # Add count annotations
    for j, row in enumerate(counts.index):
        for k, col in enumerate(counts.columns):
            if counts.iloc[j, k] > 0:  # Only add count if count > 0
                count = counts.iloc[j, k]
                ax.text(
                    k + 0.5,  # Center of the cell
                    j + 0.7,  # Lower part of the cell
                    f"({count})",
                    ha='center',
                    va='center',
                    color='black',
                    fontsize=14
                )

    # Set titles and labels
    #plt.title(f"{cause_type} Cause Label: {x_col.replace('_', ' ').title()} × {y_col.replace('_', ' ').title()}")
    #plt.xlabel(y_col.replace('_', ' ').title())
    plt.xlabel(" ", fontsize=16)
    #plt.ylabel(x_col.replace('_', ' ').title())
    plt.ylabel(" ", fontsize=16)

    # Increase tick label font size
    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)

    # Adjust layout
    plt.tight_layout()

    # Save figure if requested
    if save:
        figure_path = figures_path / f"heatmap_{cause_type.lower()}_{x_col}_{y_col}.png"
        plt.savefig(figure_path, dpi=300, bbox_inches='tight', transparent=True)
        print(f"Figure saved to {figure_path}")

    return plt.gcf()

def main():
    """Main function to execute the script."""
    import argparse

    # Define column combinations for the heatmaps
    combinations = [
        ("software_type", "operation_label"),
        ("functional_area", "operation_label"),
        ("language", "operation_label")
    ]

    # Set up command-line argument parsing
    parser = argparse.ArgumentParser(description="Generate heatmap figures for context × operation relationships.")
    parser.add_argument("--cause-type", choices=["missing", "incorrect", "both"], default="both",
                        help="Specify the cause type to analyze: Missing, Incorrect, or both (default)")
    args = parser.parse_args()

    print("Creating heatmap figures for context × operation relationships...")

    # Determine which cause types to process
    cause_types = []

    if args.cause_type == "both" or args.cause_type == "missing":
        cause_types.append("Missing")
    if args.cause_type == "both" or args.cause_type == "incorrect":
        cause_types.append("Incorrect")

    # Create individual heatmaps for each combination and cause type
    for cause_type in cause_types:
        print(f"Processing {cause_type} cause type...")
        for x_col, y_col in combinations:
            print(f"  Creating heatmap for {x_col} × {y_col}...")
            plot_heatmap_figure(cause_type, x_col, y_col)

    print("Done!")

if __name__ == "__main__":
    main()

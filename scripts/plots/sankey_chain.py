import pandas as pd
import json
import plotly.graph_objects as go

from pathlib import Path

# Define paths
root_path = Path(__file__).parent.parent.parent
data_path = root_path / "data"
figures_path = root_path / "figures"
config_path = root_path / "config"

# Load sankey style configuration
sankey_config_path = config_path / "sankey.json"

functional_area_families = {
    "File Processing": "Data Processing",
    "Number Processing": "Data Processing",
    "String Processing": "Data Processing",
    "Authentication": "Security Mechanisms",
    "Security Enforcement": "Security Mechanisms"
}

operation_families = {
    "Validation": "Data Checks",
    "Verification": "Data Checks",
    "Sanitization": "Data Checks",
    "Calculation": "Data Type",
    "Call": "Data Type",
    "Evaluation": "Data Type",
    "Declaration": "Data Type"
}

with open(sankey_config_path, 'r') as f:
    sankey_config = json.load(f)

dataset_path = data_path / "dataset.csv"

dataset = pd.read_csv(dataset_path)
dataset = dataset[dataset["cause_label"] != '-']
dataset["primary_impact_label"] = dataset["primary_impact_label"].apply(lambda x: "DoS" if x == "Denial of Service" else x)

dataset["functional_family"] = dataset["functional_area"].apply(lambda x: functional_area_families[x] if x in functional_area_families else x)
dataset["operation_family"] = dataset["operation_label"].apply(lambda x: operation_families[x] if x in operation_families else x)

missing_df = dataset[dataset["cause_label"] == "Missing"]
incorrect_df = dataset[dataset["cause_label"] == "Incorrect"]
data_processing_df = dataset[dataset["functional_family"] == "Data Processing"]

missing_data_processing_df = data_processing_df[data_processing_df["cause_label"] == "Missing"]
incorrect_data_processing_df = data_processing_df[data_processing_df["cause_label"] == "Incorrect"]

m1_profile = missing_data_processing_df[
    (missing_data_processing_df["operation_family"] == "Data Checks") &
    (missing_data_processing_df["language"] == "PHP") & (missing_data_processing_df["software_type"] == "Web App")
]

i1_profile = incorrect_data_processing_df[
    (incorrect_data_processing_df["operation_family"] == "Data Type") &
    (incorrect_data_processing_df["language"] == "C")
]

print("M1", m1_profile[["error_label", "primary_impact_label"]].value_counts())
print("I1", i1_profile[["error_label", "primary_impact_label"]].value_counts())
print("Missing -> Error", missing_df[["error_label"]].value_counts())
print("Missing -> Failure", missing_df[["primary_impact_label"]].value_counts())
print("Incorrect -> Error", incorrect_df[["error_label"]].value_counts())
print("Incorrect -> Failure", incorrect_df[["primary_impact_label"]].value_counts())


dataset_size = len(dataset)
print(f"Total CVEs: {dataset_size}")
print(f"Total CVEs with cause label: {dataset_size}")

cause_nodes = list(dataset["cause_label"].value_counts().items())
operation_nodes = list(dataset["operation_label"].value_counts().items())
error_nodes = list(dataset["error_label"].value_counts().items())
failure_nodes = list(dataset["primary_impact_label"].value_counts().items())

print(cause_nodes)
print(operation_nodes)
print(error_nodes)
print(failure_nodes)

cause_operation_links = [(_c, _o, _v) for (_c, _o), _v in dataset[["cause_label", "operation_label"]].value_counts().items()]
operation_error_links = [(_o, _e, _v) for (_o, _e), _v in dataset[["operation_label", "error_label"]].value_counts().items()]
error_failure_links = [(_e, _f, _v) for (_e, _f), _v in dataset[["error_label", "primary_impact_label"]].value_counts().items()]

print(cause_operation_links)
print(operation_error_links)
print(error_failure_links)


def create_sankey_data():
    """Create data for the Sankey diagram based on cause, error, and failure labels."""
    # Create node labels with counts and percentages
    box_style = 'background-color: rgba(255, 255, 255, 0.7); padding: 5px; border-radius: 4px;'

    # Process cause nodes
    cause_node_labels = []
    for cause, count in cause_nodes:
        percentage = (count / dataset_size) * 100
        cause_node_labels.append(f"<span style='{box_style}'><b>{cause}</b><br>{count:,} ({percentage:.1f}%)</span>")

    # Process operation nodes
    operation_node_labels = []
    for operation, count in operation_nodes:
        percentage = (count / dataset_size) * 100
        operation_node_labels.append(f"<span style='{box_style}'><b>{operation}</b><br>{count:,} ({percentage:.1f}%)</span>")

    # Process error nodes
    error_node_labels = []
    for error, count in error_nodes:
        percentage = (count / dataset_size) * 100
        error_split = error.split(" ")
        error_label = "<br>".join(error_split)
        error_node_labels.append(f"<span style='{box_style}'><b>{error_label}</b><br>{count:,} ({percentage:.1f}%)</span>")

    # Process failure nodes
    failure_node_labels = []
    for failure, count in failure_nodes:
        percentage = (count / dataset_size) * 100
        failure_split = failure.split(" ")
        failure_label = "<br>".join(failure_split)
        failure_node_labels.append(f"<span style='{box_style}'><b>{failure_label}</b><br>{count:,} ({percentage:.1f}%)</span>")

    # Add a dummy node for failure nodes to link to
    dummy_node_label = ["<span style='background-color: rgba(255, 255, 255, 0.7); padding: 5px; border-radius: 4px;'>Dummy</span>"]

    # Combine all node labels
    node_labels = cause_node_labels + operation_node_labels + error_node_labels + failure_node_labels + dummy_node_label

    # Create sources, targets, and values for links
    sources = []
    targets = []
    values = []

    # Map node names to indices
    cause_indices = {cause: i for i, (cause, _) in enumerate(cause_nodes)}
    operation_indices = {operation: i + len(cause_nodes) for i, (operation, _) in enumerate(operation_nodes)}
    error_indices = {error: i + len(cause_nodes) + len(operation_nodes) for i, (error, _) in enumerate(error_nodes)}
    failure_indices = {failure: i + len(cause_nodes) + len(operation_nodes) + len(error_nodes) for i, (failure, _) in enumerate(failure_nodes)}
    dummy_index = len(cause_nodes) + len(operation_nodes) + len(error_nodes) + len(failure_nodes)

    # Add cause to operation links
    for cause, operation, value in cause_operation_links:
        sources.append(cause_indices[cause])
        targets.append(operation_indices[operation])
        values.append(value)

    # Add operation to error links
    for operation, error, value in operation_error_links:
        sources.append(operation_indices[operation])
        targets.append(error_indices[error])
        values.append(value)

    # Add error to failure links
    for error, failure, value in error_failure_links:
        sources.append(error_indices[error])
        targets.append(failure_indices[failure])
        values.append(value)

    # Add failure to dummy links
    for failure, count in failure_nodes:
        sources.append(failure_indices[failure])
        targets.append(dummy_index)
        values.append(count)

    # Hardcoded node positions for fixed layout
    # Cause nodes (first layer) - 2 nodes
    # Operation nodes (second layer) - 5 nodes
    # Error nodes (third layer) - 5 nodes
    # Failure nodes (last layer) - 4 nodes

    # X positions (0.1 for cause, 0.3 for operation, 0.6 for error, 0.9 for failure, 1.3 for dummy)
    node_x = [
        # Cause nodes
        0.03, 0.03,
        # Operation nodes
        0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33, 0.33,
        # Error nodes
        0.66, 0.66, 0.66,
        # Failure nodes
        0.99, 0.99, 0.99, 0.99,
        # Dummy node
        1.3
    ]

    # Y positions (distributed between 0.1 and 0.9)
    node_y = [
        # Cause nodes
        0.75, 0.27,
        # Operation nodes
        0.75, 0.92, 0.60, 0.05, 0.37, 0.26, 0.16, 0.48,
        # Error nodes
        0.80, 0.50, 0.2,
        # Failure nodes
        0.70, 0.40, 0.13, 0.27,
        # Dummy node
        0.5
    ]

    return {
        'node_labels': node_labels,
        'sources': sources,
        'targets': targets,
        'values': values,
        'node_x': node_x,
        'node_y': node_y
    }


def sankey_theme():
    """Create a theme for the Sankey diagram."""
    return sankey_config["sankey_theme"]


def plot_sankey_diagram():
    """Create and save a Sankey diagram for cause, error, and failure relationships."""
    sankey_data = create_sankey_data()

    # Apply theme
    theme = sankey_theme()
    theme["font"]["size"] = 24

    # Create figure
    fig = go.Figure()

    # Define layer information
    layer_positions = [0.03, 0.33, 0.66, 0.99]
    layer_names = ["Cause", "Operation", "Error", "Failure"]

    # Use specified colors
    layer_colors = [
        "#674ea7",  # Cause
        "#a64d79",  # Operation
        "#9a0234",  # Error
        "#cc0000",  # Failure
    ]

    # Add dashed lines first (so they appear behind nodes)
    for i, x_pos in enumerate(layer_positions):
        fig.add_shape(
            type="line",
            x0=x_pos, y0=1.10, x1=x_pos, y1=0.001,
            line=dict(color="black", width=1.5, dash="dash"),
            layer="below"  # This ensures the line is behind the Sankey
        )

    # Generate link colors based on source nodes
    link_colors = []
    for source, target in zip(sankey_data['sources'], sankey_data['targets']):
        if source < len(cause_nodes):  # Cause-operation link
            link_colors.append("rgba(103, 78, 167, 0.4)")
        elif source < len(cause_nodes) + len(operation_nodes):  # Operation-error link
            link_colors.append("rgba(166, 77, 121, 0.4)")
        elif source < len(cause_nodes) + len(operation_nodes) + len(error_nodes):  # Error-failure link
            link_colors.append("rgba(154, 2, 52, 0.4)")
        else:  # Failure-dummy link
            link_colors.append("rgba(255, 255, 255, 0)")

    # Create node colors array
    node_colors = []
    # Cause nodes
    for _ in range(len(cause_nodes)):
        node_colors.append("#674ea7")
    # Operation nodes
    for _ in range(len(operation_nodes)):
        node_colors.append("#a64d79")
    # Error nodes
    for _ in range(len(error_nodes)):
        node_colors.append("#9a0234")
    # Failure nodes
    for _ in range(len(failure_nodes)):
        node_colors.append("#cc0000")
    # Dummy node
    node_colors.append("rgba(255, 255, 255, 0)")  # Almost transparent

    # Add the Sankey diagram
    fig.add_trace(go.Sankey(
        arrangement='fixed',
        node=dict(
            pad=theme['node']['pad']+10,
            thickness=theme['node']['thickness']-10,
            line=theme['node']['line'],
            label=sankey_data['node_labels'],
            color=node_colors,
            x=sankey_data['node_x'],  # Fixed x positions for nodes in the same layer
            y=sankey_data['node_y']   # Fixed y positions for better vertical distribution
        ),
        link=dict(
            source=sankey_data['sources'],
            target=sankey_data['targets'],
            value=sankey_data['values'],
            color=link_colors
        )
    ))

    fig.update_layout(
        font=theme['font'],
        paper_bgcolor=theme['bgcolor'],
        plot_bgcolor=theme['bgcolor'],
        width=1100,
        height=600,
        margin=dict(l=30, r=160, t=80, b=5)  # Increased top margin to accommodate labels
    )

    # Add labeled boxes last (so they appear on top)
    for i, x_pos in enumerate(layer_positions):
        if i < len(layer_names):
            fig.add_annotation(
                x=x_pos,
                y=1.04,  # Position above the plot
                text=layer_names[i],
                showarrow=False,
                font=dict(size=34, color='white'),
                bgcolor=layer_colors[i],
                bordercolor='black',
                borderwidth=1,
                borderpad=4,
                xanchor='center',
                yanchor='bottom'
            )

    # Save the figure
    image_path = figures_path / 'sankey_cause_error_failure_paper.png'
    fig.write_image(str(image_path), scale=3)

    print(f"Sankey diagram saved to {image_path}")

    return fig


def main():
    """Main function to execute the script."""
    print("Creating Sankey diagram for cause, error, and failure relationships...")
    plot_sankey_diagram()
    print("Done!")


if __name__ == "__main__":
    main()

import json
import plotly.graph_objects as go
import seaborn as sns

from pathlib import Path


# Define paths
root_path = Path(__file__).parent.parent.parent

data_path = root_path / "data"
figures_path = root_path / "figures"
config_path = root_path / "config"
results_path = root_path / "results"

# Load sankey style configuration
sankey_config_path = config_path / "sankey.json"
with open(sankey_config_path, 'r') as f:
    sankey_config = json.load(f)

# Load CVE counts
cve_counts_path = results_path / "cve_counts.json"

with open(cve_counts_path, 'r') as f:
    cve_counts = json.load(f)


def create_sankey_data():
    """Create data for the Sankey diagram based on CVE counts."""
    # Extract values from the data
    total = cve_counts["total"]
    invalid = cve_counts["invalid"]
    incomplete = cve_counts["incomplete"]
    valid = total - invalid - incomplete

    # Extract values for the curation flow
    has_no_valid_products = cve_counts["has_no_valid_products"]
    has_valid_products = valid - has_no_valid_products

    has_no_valid_weakness = cve_counts["has_no_valid_weakness"]
    has_valid_weakness = has_valid_products - has_no_valid_weakness

    cvss_v3_inconsistent = cve_counts["cvss_v3_inconsistent"]
    valid_cvss = has_valid_weakness - cvss_v3_inconsistent

    # Calculate percentages
    invalid_pct = (invalid / total) * 100
    incomplete_pct = (incomplete / total) * 100
    valid_pct = (valid / total) * 100

    has_no_valid_products_pct = (has_no_valid_products / valid) * 100
    has_valid_products_pct = (has_valid_products / valid) * 100

    has_no_valid_weakness_pct = (has_no_valid_weakness / has_valid_products) * 100
    has_valid_weakness_pct = (has_valid_weakness / has_valid_products) * 100

    cvss_v3_inconsistent_pct = (cvss_v3_inconsistent / has_valid_weakness) * 100
    valid_cvss_pct = (valid_cvss / has_valid_weakness) * 100

    # Define nodes with counts and percentages
    # Add semi-transparent white box for each node label using HTML styling
    box_style = 'background-color: rgba(255, 255, 255, 0.7); padding: 5px; border-radius: 4px;'

    node_labels = [
        f"<span style='{box_style}'>Total CVEs<br>{total:,}</span>",                                # 0: Total
        f"<span style='{box_style}'><b>Invalid</b><br>{invalid:,}<br>({invalid_pct:.1f}%)</span>",     # 1: Invalid
        f"<span style='{box_style}'><b>Incomplete</b><br>{incomplete:,}<br>({incomplete_pct:.1f}%)</span>",   # 2: Incomplete
        f"<span style='{box_style}'><b>Valid</b><br>{valid:,}<br>({valid_pct:.1f}%)</span>",           # 3: Valid
        f"<span style='{box_style}'><b>Invalid</b><br>{has_no_valid_products:,}<br>({has_no_valid_products_pct:.1f}%)</span>", # 4: Invalid CPEs
        f"<span style='{box_style}'><b>Valid</b><br>{has_valid_products:,}<br>({has_valid_products_pct:.1f}%)</span>",         # 5: Valid CPEs
        f"<span style='{box_style}'><b>Invalid</b><br>{has_no_valid_weakness:,}<br>({has_no_valid_weakness_pct:.1f}%)</span>",  # 6: Invalid CWE
        f"<span style='{box_style}'><b>Valid</b><br>{has_valid_weakness:,}<br>({has_valid_weakness_pct:.1f}%)</span>",          # 7: Valid CWE
        f"<span style='{box_style}'><b>Inconsistent</b><br>{cvss_v3_inconsistent:,}<br>({cvss_v3_inconsistent_pct:.1f}%)</span>",   # 8: Inconsistent
        f"<span style='{box_style}'><b>Valid</b><br>{valid_cvss:,}<br>({valid_cvss_pct:.1f}%)</span>",                         # 9: Valid CVSS
        f"<span style='{box_style}'></span>",                                             # 10: Dummy Node
    ]

    # Define node positions for fixed layout
    # Each layer of nodes will have the same x-coordinate
    node_x = [
        0.01,           # Layer 1: Total
        0.20, 0.20, 0.20, # Layer 2: Invalid, Incomplete, Valid
        0.47, 0.47,     # Layer 3: Invalid CPEs, Valid CPEs
        0.73, 0.73,     # Layer 4: Invalid CWE, Valid CWE
        0.99, 0.99,     # Layer 5: Inconsistent, Valid CVSS
        1.3            # Layer 6: Dummy Node
    ]

    # Define y-coordinates to help with vertical positioning
    node_y = [
        0.57,            # Layer 1: Total
        0.12, 0.87, 0.47,  # Layer 2: Invalid, Incomplete, Valid
        0.25, 0.60,       # Layer 3: Invalid CPEs, Valid CPEs
        0.40, 0.73,       # Layer 4: Invalid CWE, Valid CWE
        0.55, 0.85,       # Layer 5: Inconsistent, Valid CVSS
        0.8             # Layer 6: Dummy Node
    ]

    # Define sources, targets, and values for links
    sources = [
        # Total to statuses (Total → Invalid, Incomplete, Valid)
        0, 0, 0,
        # Valid to CPEs (Valid → Invalid CPEs, Valid CPEs)
        3, 3,
        # Valid CPEs to CWE (Valid CPEs → Invalid CWE, Valid CWE)
        5, 5,
        # Valid CWE to CVSS (Valid CWE → Inconsistent, Valid CVSS)
        7, 7,
        # Valid CVSS to Dummy Node
        9
    ]

    targets = [
        # Total to statuses (Total → Invalid, Incomplete, Valid)
        1, 2, 3,
        # Valid to CPEs (Valid → Invalid CPEs, Valid CPEs)
        4, 5,
        # Valid CPEs to CWE (Valid CPEs → Invalid CWE, Valid CWE)
        6, 7,
        # Valid CWE to CVSS (Valid CWE → Inconsistent, Valid CVSS)
        8, 9,
        # Valid CVSS to Dummy Node
        10
    ]

    values = [
        # Total to statuses (Total → Invalid, Incomplete, Valid)
        invalid, incomplete, valid,
        # Valid to CPEs (Valid → Invalid CPEs, Valid CPEs)
        has_no_valid_products, has_valid_products,
        # Valid CPEs to CWE (Valid CPEs → Invalid CWE, Valid CWE)
        has_no_valid_weakness, has_valid_weakness,
        # Valid CWE to CVSS (Valid CWE → Inconsistent, Valid CVSS)
        cvss_v3_inconsistent, valid_cvss,
        # Valid CVSS to Dummy Node
        valid_cvss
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
    """Create a serene, layered military-style Sankey theme suitable for papers."""
    return sankey_config["sankey_theme"]

def plot_sankey_diagram():
    """Create and save a Sankey diagram for CVE curation flow."""
    sankey_data = create_sankey_data()

    # Apply military HUD theme
    theme = sankey_theme()
    theme["font"]["size"] = 24

    # Define grey color for terminal nodes and transparent color for dummy node
    grey_color = "rgba(181,181,181,1)"  # Muted grey color for terminal nodes
    transparent_color = "rgba(0,0,0,0)"   # Transparent color for dummy node

    # Create figure
    fig = go.Figure()

    # Define layer information
    layer_positions = [0.20, 0.47, 0.73, 0.99]
    layer_names = ["Status", "CPE", "CWE", "CVSSv3"]

    # Use the same colors as the nodes in each layer
    layer_colors = [
        "rgb(175,182,204)",  # Status - Lightest
        "rgb(134,138,187)",  # CPEs - Medium-light
        "rgb(111,119,155)",  # CWE - Medium
        "rgb(82,97,128)",    # CVSS - Medium-dark
        "rgb(60,70,100)",    # Dummy - Darkest
    ]

    # Add dashed lines first (so they appear behind nodes)
    for i, x_pos in enumerate(layer_positions):
        if i < len(layer_colors):
            fig.add_shape(
                type="line",
                x0=x_pos, y0=1.1, x1=x_pos, y1=-0.05,
                line=dict(color="black", width=1.5, dash="dash"),
                layer="below"  # This ensures the line is behind the Sankey
            )

    # Generate link colors based on source nodes
    link_colors = []
    for source in sankey_data['sources']:
        if source == 0:  # Total node
            link_colors.append("rgba(175,182,204,0.7)")  # Lightest
        elif source == 3:  # Valid node
            link_colors.append("rgba(134,138,187,0.6)")  # Medium-light
        elif source == 5:  # Valid CPEs node
            link_colors.append("rgba(111,119,155,0.6)")  # Medium
        elif source == 7:  # Valid CWE node
            link_colors.append("rgba(82,97,128,0.6)")   # Medium-dark
        elif source == 9:  # Valid CVSS node
            link_colors.append("rgba(60,70,100,0.0)")   # Darker

    # Identify terminal nodes (nodes that don't expand to other nodes)
    # Get unique source nodes (nodes that expand to other nodes)
    source_nodes = set(sankey_data['sources'])

    # Create custom node colors where terminal nodes are grey
    node_colors = []
    for i in range(len(sankey_data['node_labels'])):
        if i == 10:
            # This is the dummy node, make it transparent
            node_colors.append(transparent_color)
        elif i in source_nodes:
            # This is a source node (expands to other nodes), use theme color
            node_colors.append(theme['node']['color'][i % len(theme['node']['color'])])
        else:
            # This is a terminal node (doesn't expand), use grey
            node_colors.append(grey_color)

    # Add the Sankey diagram
    fig.add_trace(go.Sankey(
        arrangement='fixed',
        node=dict(
            pad=theme['node']['pad']-10,
            thickness=theme['node']['thickness']-15,
            line=theme['node']['line'],
            label=sankey_data['node_labels'],
            color=node_colors,  # Use custom colors with grey for terminal nodes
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
        #title_text="CVE Curation Flow",
        title_font=dict(size=24, color=theme['font']['color']),
        font=theme['font'],
        paper_bgcolor=theme['bgcolor'],
        plot_bgcolor=theme['bgcolor'],
        width=1000,
        height=350,
        margin=dict(l=20, r=155, t=60, b=20)  # Increased top margin to accommodate labels
    )

    # Add labeled boxes last (so they appear on top)
    for i, x_pos in enumerate(layer_positions):
        if i < len(layer_names):
            fig.add_annotation(
                x=x_pos,
                y=1.04,  # Position above the plot
                text=layer_names[i],
                showarrow=False,
                font=dict(size=28, color='white'),
                bgcolor=layer_colors[i],
                bordercolor='black',
                borderwidth=1,
                borderpad=4,
                xanchor='center',
                yanchor='bottom'
            )

    # Save the figure
    image_path = figures_path / 'sankey_curated_cves_paper.png'
    fig.write_image(str(image_path), scale=3)

    print(f"Sankey diagram saved to {image_path}")

    return fig

def main():
    """Main function to execute the script."""
    print("Creating Sankey diagram for CVE curation flow...")
    plot_sankey_diagram()
    print("Done!")

if __name__ == "__main__":
    main()

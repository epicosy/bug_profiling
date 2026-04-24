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
    valid = cve_counts["valid_cvss"]

    # Attack vector breakdown
    is_physical = cve_counts["is_physical"]
    is_local = cve_counts["is_local"]
    is_adjacent = cve_counts["is_adjacent"]
    is_remote = cve_counts["is_remote"]  # Network

    # User interaction breakdown
    required_ui = is_remote - cve_counts["no_user_int"]  # Required = Network - No_UI
    no_user_int = cve_counts["no_user_int"]  # No_UI

    # Privileges breakdown
    high_privileges = cve_counts["high_privileges"]
    low_privileges = cve_counts["low_privileges"]
    no_privileges = cve_counts["no_privileges"]  # No_Priv

    # Complexity breakdown
    high_complexity = no_privileges - cve_counts["low_complexity"]  # High_Comp = No_Priv - Low_Comp
    low_complexity = cve_counts["low_complexity"]  # Low_Comp

    # Scope breakdown
    no_scope = cve_counts["no_scope"]  # Unchanged
    changed = low_complexity - no_scope  # Changed = Low_Comp - Unchanged

    # Severity breakdown
    medium_severity = cve_counts["medium_severity"]
    high_severity = cve_counts["high_severity"]
    critical_severity = cve_counts["critical_severity"]

    # Calculate percentages

    is_physical_pct = (is_physical / valid) * 100
    is_local_pct = (is_local / valid) * 100
    is_adjacent_pct = (is_adjacent / valid) * 100
    is_remote_pct = (is_remote / valid) * 100

    required_ui_pct = (required_ui / is_remote) * 100
    no_user_int_pct = (no_user_int / is_remote) * 100

    high_privileges_pct = (high_privileges / no_user_int) * 100
    low_privileges_pct = (low_privileges / no_user_int) * 100
    no_privileges_pct = (no_privileges / no_user_int) * 100

    high_complexity_pct = (high_complexity / no_privileges) * 100
    low_complexity_pct = (low_complexity / no_privileges) * 100

    # Define nodes with counts and percentages
    # Add semi-transparent white box for each node label using HTML styling
    box_style = 'background-color: rgba(255, 255, 255, 0.7); padding: 5px; border-radius: 4px;'

    node_labels = [
        f"<span style='{box_style}'>Curated<br>CVEs<br>{valid:,}</span>",                                # 0: Valid
        f"<span style='{box_style}'><b>Physical</b><br>{is_physical:,} ({is_physical_pct:.1f}%)</span>", # 1: Physical
        f"<span style='{box_style}'><b>Local</b><br>{is_local:,} ({is_local_pct:.1f}%)</span>",        # 2: Local
        f"<span style='{box_style}'><b>Adjacent</b><br>{is_adjacent:,} ({is_adjacent_pct:.1f}%)</span>", # 3: Adjacent
        f"<span style='{box_style}'><b>Network</b><br>{is_remote:,} ({is_remote_pct:.1f}%)</span>",    # 4: Network
        f"<span style='{box_style}'><b>Required</b><br>{required_ui:,} ({required_ui_pct:.1f}%)</span>", # 5: Required
        f"<span style='{box_style}'><b>None</b><br>{no_user_int:,} ({no_user_int_pct:.1f}%)</span>",  # 6: No_UI
        f"<span style='{box_style}'><b>High</b><br>{high_privileges:,} ({high_privileges_pct:.1f}%)</span>", # 7: High_Priv
        f"<span style='{box_style}'><b>Low</b><br>{low_privileges:,} ({low_privileges_pct:.1f}%)</span>",    # 8: Low_Priv
        f"<span style='{box_style}'><b>None</b><br>{no_privileges:,} ({no_privileges_pct:.1f}%)</span>",     # 9: No_Priv
        f"<span style='{box_style}'><b>High</b><br>{high_complexity:,}<br>({high_complexity_pct:.1f}%)</span>", # 10: High_Comp
        f"<span style='{box_style}'><b>Low</b><br>{low_complexity:,}<br>({low_complexity_pct:.1f}%)</span>",     # 11: Low_Comp
        f"<span style='{box_style}'></span>"                                                     # 12: Dummy Node
    ]

    # Define node positions for fixed layout
    # Each layer of nodes will have the same x-coordinate
    node_x = [
        0.01,                # Layer 1: Valid
        0.19, 0.19, 0.19, 0.19, # Layer 2: Physical, Local, Adjacent, Network
        0.47, 0.47,         # Layer 3: Required, No_UI
        0.75, 0.75, 0.75,      # Layer 4: High_Priv, Low_Priv, No_Priv
        1.03, 1.03,         # Layer 5: High_Comp, Low_Comp
        1.25                # Layer 6: Dummy Node
    ]

    # Define y-coordinates to help with vertical positioning
    node_y = [
        0.5,                # Layer 1: Valid
        0.93, 0.75, 0.1, 0.43, # Layer 2: Physical, Local, Adjacent, Network
        0.27, 0.63,         # Layer 3: Required, No_UI
        0.35, 0.53, 0.79,      # Layer 4: High_Priv, Low_Priv, No_Priv
        0.59, 0.87,           # Layer 5: High_Comp, Low_Comp
        0.77                # Layer 6: Dummy Node (same y as Low_Comp)
    ]

    # Define sources, targets, and values for links
    sources = [
        # Valid to attack vectors (Valid → Physical, Local, Adjacent, Network)
        0, 0, 0, 0,
        # Network to user interaction (Network → Required, No_UI)
        4, 4,
        # No_UI to privileges (No_UI → High_Priv, Low_Priv, No_Priv)
        6, 6, 6,
        # No_Priv to complexity (No_Priv → High_Comp, Low_Comp)
        9, 9,
        # Low_Comp to Dummy
        11
    ]

    targets = [
        # Valid to attack vectors (Valid → Physical, Local, Adjacent, Network)
        1, 2, 3, 4,
        # Network to user interaction (Network → Required, No_UI)
        5, 6,
        # No_UI to privileges (No_UI → High_Priv, Low_Priv, No_Priv)
        7, 8, 9,
        # No_Priv to complexity (No_Priv → High_Comp, Low_Comp)
        10, 11,
        # Low_Comp to Dummy
        12
    ]

    values = [
        # Valid to attack vectors (Valid → Physical, Local, Adjacent, Network)
        is_physical, is_local, is_adjacent, is_remote,
        # Network to user interaction (Network → Required, No_UI)
        required_ui, no_user_int,
        # No_UI to privileges (No_UI → High_Priv, Low_Priv, No_Priv)
        high_privileges, low_privileges, no_privileges,
        # No_Priv to complexity (No_Priv → High_Comp, Low_Comp)
        high_complexity, low_complexity,
        # Low_Comp to Dummy
        low_complexity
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
    """Create and save a Sankey diagram for CVE flow."""
    sankey_data = create_sankey_data()

    # Apply military HUD theme
    theme = sankey_theme()
    theme["font"]["size"] = 24

    # Create figure
    fig = go.Figure()

    # Define layer information
    layer_positions = [0.19, 0.47, 0.75, 1.03]
    layer_names = ["Attack Vector", "User Interaction", "Privs. Required", "Attack Complex."]

    # Extract colors from theme to match node colors
    theme_colors = theme['node']['color']

    # Use the same colors as the nodes in each layer
    layer_colors = [
        "rgb(175,182,204)",  # Attack Vector (Valid node) - Lightest
        "rgb(134,138,187)",  # User Interaction (Network node) - Medium-light
        "rgb(111,119,155)",  # Privileges Req. (No_UI node) - Medium
        "rgb(82,97,128)"     # Attack Comp. (No_Priv node) - Medium-dark
    ]

    # Add dashed lines first (so they appear behind nodes)
    for i, x_pos in enumerate(layer_positions):
        if i < len(layer_colors):  # Skip the last (dummy) layer
            fig.add_shape(
                type="line",
                x0=x_pos, y0=1.1, x1=x_pos, y1=0,
                line=dict(color="black", width=1.5, dash="dash"),
                layer="below"  # This ensures the line is behind the Sankey
            )

    # Generate link colors based on source nodes
    link_colors = []
    for source in sankey_data['sources']:
        if source == 0:  # Valid node
            link_colors.append("rgba(175,182,204,0.7)")  # Lightest
        elif source == 4:  # Network node
            link_colors.append("rgba(134,138,187,0.6)")  # Medium-light
        elif source == 6:  # No_UI node
            link_colors.append("rgba(111,119,155,0.6)")  # Medium
        elif source == 9:  # No_Priv node
            link_colors.append("rgba(82,97,128,0.6)")   # Medium-dark
        elif source == 11:  # Valid CVSS node
            link_colors.append("rgba(60,70,100,0.0)")   # Darker

    # Identify terminal nodes (nodes that don't expand to other nodes)
    # Get unique source nodes (nodes that expand to other nodes)
    source_nodes = set(sankey_data['sources'])

    # Create custom node colors where terminal nodes are grey
    node_colors = []
    grey_color = "rgba(181,181,181,1)"  # Muted grey color for terminal nodes

    for i in range(len(sankey_data['node_labels'])):
        if i in source_nodes:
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
            thickness=theme['node']['thickness']-10,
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
        #title_text="CVE Flow Analysis",
        title_font=dict(size=24, color=theme['font']['color']),
        font=theme['font'],
        paper_bgcolor=theme['bgcolor'],
        plot_bgcolor=theme['bgcolor'],
        width=1000,
        height=370,
        margin=dict(l=30, r=155, t=60, b=10)  # Increased top margin to accommodate labels
    )

    # Add labeled boxes last (so they appear on top)
    for i, x_pos in enumerate(layer_positions):
        if i < len(layer_names):  # Skip the last (dummy) layer
            fig.add_annotation(
                x=x_pos,
                y=1.05,  # Position above the plot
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
    image_path = figures_path / 'sankey_confined_cves_paper.png'
    fig.write_image(str(image_path), scale=3)

    print(f"Sankey diagram saved to {image_path}")

    return fig

def main():
    """Main function to execute the script."""
    print("Creating Sankey diagram for CVE flow...")
    plot_sankey_diagram()
    print("Done!")

if __name__ == "__main__":
    main()

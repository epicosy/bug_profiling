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
    low_complexity = cve_counts["low_complexity"]
    no_scope = cve_counts["no_scope"]
    changed = low_complexity - no_scope

    # Severity breakdown
    medium_severity = cve_counts["medium_severity"]
    high_severity = cve_counts["high_severity"]
    critical_severity = cve_counts["critical_severity"]

    # Critical severity breakdown
    affects_app = cve_counts["affects_app"]
    affects_other = critical_severity - affects_app

    # Affects app breakdown
    resolvable = cve_counts["in_oss_prod"]
    unresolvable = affects_app - resolvable

    # Calculate percentages
    changed_pct = (changed / low_complexity) * 100
    no_scope_pct = (no_scope / low_complexity) * 100

    medium_severity_pct = (medium_severity / no_scope) * 100
    high_severity_pct = (high_severity / no_scope) * 100
    critical_severity_pct = (critical_severity / no_scope) * 100

    affects_other_pct = (affects_other / critical_severity) * 100
    affects_app_pct = (affects_app / critical_severity) * 100

    resolvable_pct = (resolvable / affects_app) * 100
    unresolvable_pct = (unresolvable / affects_app) * 100

    # Define nodes with counts and percentages
    # Add semi-transparent white box for each node label using HTML styling
    box_style = 'background-color: rgba(255, 255, 255, 0.7); padding: 5px; border-radius: 4px;'

    node_labels = [
        f"<span style='{box_style}'>Confined<br>CVEs<br>{low_complexity:,}</span>",                      # 0: Confined CVEs
        f"<span style='{box_style}'><b>Changed</b><br>{changed:,} ({changed_pct:.1f}%)</span>",             # 1: Changed
        f"<span style='{box_style}'><b>Unchanged</b><br>{no_scope:,} ({no_scope_pct:.1f}%)</span>",         # 2: Unchanged
        f"<span style='{box_style}'><b>Medium</b><br>{medium_severity:,} ({medium_severity_pct:.1f}%)</span>", # 3: Medium
        f"<span style='{box_style}'><b>High</b><br>{high_severity:,} ({high_severity_pct:.1f}%)</span>",    # 4: High
        f"<span style='{box_style}'><b>Critical</b><br>{critical_severity:,} ({critical_severity_pct:.1f}%)</span>", # 5: Critical
        f"<span style='{box_style}'><b>Other</b><br>{affects_other:,} ({affects_other_pct:.1f}%)</span>", # 6: Affects Other
        f"<span style='{box_style}'><b>Application</b><br>{affects_app:,} ({affects_app_pct:.1f}%)</span>", # 7: Affects App
        f"<span style='{box_style}'><b>Unresolvable</b><br>{unresolvable:,} ({unresolvable_pct:.1f}%)</span>", # 8: Unresolvable
        f"<span style='{box_style}'><b>Resolvable</b><br>{resolvable:,} ({resolvable_pct:.1f}%)</span>",     # 9: Resolvable
        f"<span style='{box_style}'></span>"                                                     # 10: Dummy Node
    ]

    # Define node positions for fixed layout
    # Each layer of nodes will have the same x-coordinate
    node_x = [
        0.01,           # Layer 1: Confined CVEs
        0.19, 0.19,     # Layer 2: Changed, Unchanged
        0.45, 0.45, 0.45, # Layer 3: Medium, High, Critical
        0.73, 0.73,     # Layer 4: Affects Other, Affects App
        1.0, 1.0,     # Layer 5: Unresolvable, Resolvable
        1.3            # Layer 6: Dummy Node
    ]

    # Define y-coordinates to help with vertical positioning
    node_y = [
        0.47,            # Layer 1: Confined CVEs
        0.95, 0.45,       # Layer 2: Changed, Unchanged
        0.9, 0.63, 0.27, # Layer 3: Medium, High, Critical
        0.55, 0.25,       # Layer 4: Affects Other, Affects App
        0.43, 0.17,     # Layer 5: Unresolvable, Resolvable
        0.25            # Layer 6: Dummy Node (same y as Resolvable)
    ]

    # Define sources, targets, and values for links
    sources = [
        # Confined CVEs to Changed and Unchanged
        0, 0,
        # Unchanged to Medium, High, Critical
        2, 2, 2,
        # Critical to Affects Other, Affects App
        5, 5,
        # Affects App to Unresolvable, Resolvable
        7, 7,
        # Resolvable to Dummy
        9
    ]

    targets = [
        # Confined CVEs to Changed and Unchanged
        1, 2,
        # Unchanged to Medium, High, Critical
        3, 4, 5,
        # Critical to Affects Other, Affects App
        6, 7,
        # Affects App to Unresolvable, Resolvable
        8, 9,
        # Resolvable to Dummy
        10
    ]

    values = [
        # Confined CVEs to Changed and Unchanged
        changed, no_scope,
        # Unchanged to Medium, High, Critical
        medium_severity, high_severity, critical_severity,
        # Critical to Affects Other, Affects App
        affects_other, affects_app,
        # Affects App to Unresolvable, Resolvable
        unresolvable, resolvable,
        # Resolvable to Dummy
        resolvable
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
    layer_positions = [0.19, 0.45, 0.73, 1.00]
    layer_names = ["Scope", "Base Severity", "Impacted Comp.", "OSS Repo."]

    # Extract colors from theme to match node colors
    theme_colors = theme['node']['color']

    # Use the same colors as the nodes in each layer
    layer_colors = [
        "rgb(175,182,204)",  # Scope - Lightest
        "rgb(134,138,187)",  # Severity - Medium-light
        "rgb(111,119,155)",  # Impact - Medium
        "rgb(82,97,128)"     # Resolution - Medium-dark
    ]

    # Add dashed lines first (so they appear behind nodes)
    for i, x_pos in enumerate(layer_positions):
        fig.add_shape(
            type="line",
            x0=x_pos, y0=1.1, x1=x_pos, y1=0,
            line=dict(color="black", width=1.5, dash="dash"),
            layer="below"  # This ensures the line is behind the Sankey
        )

    # Generate link colors based on source nodes
    link_colors = []
    for source in sankey_data['sources']:
        if source == 0:  # Confined CVEs node
            link_colors.append("rgba(175,182,204,0.7)")  # Lightest
        elif source == 2:  # Unchanged node
            link_colors.append("rgba(134,138,187,0.6)")  # Medium-light
        elif source == 5:  # Critical node
            link_colors.append("rgba(111,119,155,0.6)")  # Medium
        elif source == 7:  # Affects App node
            link_colors.append("rgba(82,97,128,0.6)")   # Medium-dark
        elif source == 9:  # Resolvable node to Dummy
            link_colors.append("rgba(0,0,0,0)")   # Completely transparent

    # Identify terminal nodes (nodes that don't expand to other nodes)
    # Get unique source nodes (nodes that expand to other nodes)
    source_nodes = set(sankey_data['sources'])

    # Create custom node colors where terminal nodes are grey
    node_colors = []
    grey_color = "rgba(181,181,181,1)"  # Muted grey color for terminal nodes
    transparent_color = "rgba(0,0,0,0)"  # Completely transparent for Dummy node

    for i in range(len(sankey_data['node_labels'])):
        if i == 10:  # Dummy node
            # Make the Dummy node transparent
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
        #title_text="Critical OSS CVE Flow Analysis",
        title_font=dict(size=24, color=theme['font']['color']),
        font=theme['font'],
        paper_bgcolor=theme['bgcolor'],
        plot_bgcolor=theme['bgcolor'],
        width=1000,
        height=370,
        margin=dict(l=30, r=180, t=60, b=20)  # Increased top margin to accommodate labels
    )

    # Add labeled boxes last (so they appear on top)
    for i, x_pos in enumerate(layer_positions):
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
    image_path = figures_path / 'sankey_critical_oss_cves_paper.png'
    fig.write_image(str(image_path), scale=3)

    print(f"Sankey diagram saved to {image_path}")

    return fig

def main():
    """Main function to execute the script."""
    print("Creating Sankey diagram for Critical OSS CVE flow...")
    plot_sankey_diagram()
    print("Done!")

if __name__ == "__main__":
    main()

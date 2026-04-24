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

# Load extraction counts
extraction_counts_path = results_path / "extraction_counts.json"

with open(extraction_counts_path, 'r') as f:
    extraction_counts = json.load(f)


def create_sankey_data():
    """Create data for the Sankey diagram based on extraction counts."""
    # Extract values from the data
    total = extraction_counts["total"]
    multi_sentence = extraction_counts["multi_sentence"]
    unacceptable_grammar = extraction_counts["grammatically_unacceptable"]
    matched = extraction_counts["matched"]
    has_entities = extraction_counts["has_entities"]
    no_patch = extraction_counts["no_patch"]
    no_diff_files = extraction_counts["no_diff_files"]

    # Compute derived values
    compliant = total - multi_sentence - unacceptable_grammar
    missed = compliant - matched
    excludes = matched - has_entities
    includes = has_entities
    no_patch_total = no_patch + no_diff_files
    summarized = has_entities - no_patch_total

    # Calculate percentages
    multi_sentence_pct = (multi_sentence / total) * 100
    unacceptable_grammar_pct = (unacceptable_grammar / total) * 100
    compliant_pct = (compliant / total) * 100

    matched_pct = (matched / compliant) * 100
    missed_pct = (missed / compliant) * 100

    includes_pct = (includes / matched) * 100
    excludes_pct = (excludes / matched) * 100

    no_patch_pct = (no_patch_total / includes) * 100
    summarized_pct = (summarized / includes) * 100

    # Define nodes with counts and percentages
    # Add semi-transparent white box for each node label using HTML styling
    box_style = 'background-color: rgba(255, 255, 255, 0.7); padding: 5px; border-radius: 4px;'

    node_labels = [
        f"<span style='{box_style}'>Critical<br>OSS CVEs<br>{total:,}</span>",                                # 0: Total
        f"<span style='{box_style}'><b>Multi-Sentence</b><br>{multi_sentence:,} ({multi_sentence_pct:.1f}%)</span>",  # 1: Multi-Sentence
        f"<span style='{box_style}'><b>Unacceptable<br>Grammar</b><br>{unacceptable_grammar:,} ({unacceptable_grammar_pct:.1f}%)</span>",  # 2: Bad Grammar
        f"<span style='{box_style}'><b>Compliant</b><br>{compliant:,} ({compliant_pct:.1f}%)</span>",        # 3: Compliant
        f"<span style='{box_style}'><b>Matched</b><br>{matched:,} ({matched_pct:.1f}%)</span>",              # 4: Matched
        f"<span style='{box_style}'><b>Missed</b><br>{missed:,} ({missed_pct:.1f}%)</span>",                 # 5: Missed
        f"<span style='{box_style}'><b>Includes</b><br>{includes:,} ({includes_pct:.1f}%)</span>",           # 6: Includes
        f"<span style='{box_style}'><b>Excludes</b><br>{excludes:,} ({excludes_pct:.1f}%)</span>",           # 7: Excludes
        f"<span style='{box_style}'><b>No Patch</b><br>{no_patch_total:,} ({no_patch_pct:.1f}%)</span>",     # 8: No Patch
        f"<span style='{box_style}'><b>Summarized</b><br>{summarized:,} ({summarized_pct:.1f}%)</span>",     # 9: Summarized
        ""                                                                                             # 10: Dummy node for Summarized to expand into
    ]

    # Define node positions for fixed layout
    # Each layer of nodes will have the same x-coordinate
    node_x = [
        0.01,                # Layer 1: Patched CVEs
        0.21, 0.21, 0.21,    # Layer 2: Multi-Sentence, Bad Grammar, Compliant
        0.48, 0.48,          # Layer 3: Matched, Missed
        0.73, 0.73,          # Layer 4: Includes, Excludes
        0.99, 0.99,          # Layer 5: No Patch, Summarized
        1.3                 # Layer 6: Dummy node for Summarized
    ]

    # Define y-coordinates to help with vertical positioning
    node_y = [
        0.5,                # Layer 1: Patched CVEs
        0.23, 0.85, 0.55,      # Layer 2: Multi-Sentence, Bad Grammar, Compliant
        0.40, 0.65,          # Layer 3: Matched, Missed
        0.30, 0.55,           # Layer 4: Includes, Excludes
        0.3, 0.5,           # Layer 5: No Patch, Summarized
        0.7                 # Layer 6: Dummy node for Summarized
    ]

    # Define sources, targets, and values for links
    sources = [
        # Patched CVEs to Multi-Sentence, Bad Grammar, and Compliant
        0, 0, 0,
        # Compliant to Matched and Missed
        3, 3,
        # Matched to Includes and Excludes
        4, 4,
        # Includes to No Patch and Summarized
        6, 6,
        # Summarized to dummy node
        9
    ]

    targets = [
        # Patched CVEs to Multi-Sentence, Bad Grammar, and Compliant
        1, 2, 3,
        # Compliant to Matched and Missed
        4, 5,
        # Matched to Includes and Excludes
        6, 7,
        # Includes to No Patch and Summarized
        8, 9,
        # Summarized to dummy node
        10
    ]

    values = [
        # Patched CVEs to Multi-Sentence, Bad Grammar, and Compliant
        multi_sentence, unacceptable_grammar, compliant,
        # Compliant to Matched and Missed
        matched, missed,
        # Matched to Includes and Excludes
        includes, excludes,
        # Includes to No Patch and Summarized
        no_patch_total, summarized,
        # Summarized to dummy node
        summarized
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
    """Create and save a Sankey diagram for extraction flow."""
    sankey_data = create_sankey_data()

    # Apply military HUD theme
    theme = sankey_theme()
    theme["font"]["size"] = 24

    # Create figure
    fig = go.Figure()

    # Define layer information
    layer_positions = [0.21, 0.48, 0.73, 0.99]
    layer_names = ["Text Quality", "Pattern Match", "Entity Extract.", "Patch Extract."]

    # Extract colors from theme to match node colors
    theme_colors = theme['node']['color']

    # Use the same colors as the nodes in each layer
    layer_colors = [
        "rgb(175,182,204)",  # Text Quality - Lightest
        "rgb(134,138,187)",  # Pattern Match - Medium-light
        "rgb(82,97,128)",    # Entity Extraction - Medium-dark
        "rgb(60,75,100)",    # Entity Quality - Dark
    ]

    # Add dashed lines first (so they appear behind nodes)
    for i, x_pos in enumerate(layer_positions):
        if i < len(layer_colors):  # Skip the last (dummy) layer
            fig.add_shape(
                type="line",
                x0=x_pos, y0=1.1, x1=x_pos, y1=0.01,
                line=dict(color="black", width=1.5, dash="dash"),
                layer="below"  # This ensures the line is behind the Sankey
            )

    # Generate link colors based on source nodes
    link_colors = []
    for source in sankey_data['sources']:
        if source == 0:  # Patched CVEs node
            link_colors.append("rgba(175,182,204,0.7)")  # Lightest
        elif source == 3:  # Compliant node
            link_colors.append("rgba(134,138,187,0.6)")  # Medium-light
        elif source == 4:  # Matched node
            link_colors.append("rgba(82,97,128,0.6)")   # Medium-dark
        elif source == 6:  # Includes node
            link_colors.append("rgba(60,75,100,0.6)")   # Dark
        elif source == 9:  # Summarized node
            link_colors.append("rgba(30,35,50,0.0)")    # Darkest

    # Identify terminal nodes (nodes that don't expand to other nodes)
    # Get unique source nodes (nodes that expand to other nodes)
    source_nodes = set(sankey_data['sources'])

    # Create custom node colors where terminal nodes are grey
    node_colors = []
    grey_color = "rgba(181,181,181,1)"  # Muted grey color for terminal nodes
    transparent_color = "rgba(0,0,0,0)"   # Transparent color for dummy node

    for i in range(len(sankey_data['node_labels'])):
        if i == 10:
            # This is the dummy node, make it transparent
            node_colors.append(transparent_color)
        elif i == 1 or i == 2 or i == 5 or i == 7 or i == 8:
            # Terminal nodes should be inactive (grey)
            node_colors.append(grey_color)
        elif i == 9:
            # Summarized node should be active (use theme color)
            node_colors.append(theme['node']['color'][i % len(theme['node']['color'])])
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
            pad=theme['node']['pad'],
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
        #title_text="Extraction Flow Analysis",
        title_font=dict(size=24, color=theme['font']['color']),
        font=theme['font'],
        paper_bgcolor=theme['bgcolor'],
        plot_bgcolor=theme['bgcolor'],
        width=1000,
        height=370,
        margin=dict(l=30, r=160, t=60, b=10)  # Increased top margin to accommodate labels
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
    image_path = figures_path / 'sankey_extraction_paper.png'
    fig.write_image(str(image_path), scale=3)

    print(f"Sankey diagram saved to {image_path}")

    return fig

def main():
    """Main function to execute the script."""
    print("Creating Sankey diagram for extraction flow...")
    plot_sankey_diagram()
    print("Done!")

if __name__ == "__main__":
    main()

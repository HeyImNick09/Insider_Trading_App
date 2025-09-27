"""
Visualization components for benchmark tests
"""
import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import seaborn as sns
import networkx as nx
from typing import Dict, List, Any, Tuple, Optional
from matplotlib.figure import Figure
from matplotlib.axes import Axes

# Set style
plt.style.use('dark_background')
sns.set_style("darkgrid")

# Custom color palette
COLORS = [
    "#4CAF50",  # Green
    "#2196F3",  # Blue
    "#FFC107",  # Amber
    "#E91E63",  # Pink
    "#9C27B0",  # Purple
    "#FF5722",  # Deep Orange
]

def create_radar_chart(metrics_data: Dict[str, Dict[str, float]], 
                      metrics_info: Dict[str, Dict[str, Any]],
                      title: str = "Performance Comparison") -> Tuple[Figure, Axes]:
    """
    Create radar chart comparing our app with competitors
    
    Args:
        metrics_data: Dictionary of metrics data for each platform
        metrics_info: Dictionary of metrics information
        title: Chart title
        
    Returns:
        Figure and axes objects
    """
    # Get metrics and platforms
    metrics = list(next(iter(metrics_data.values())).keys())
    metrics = [m for m in metrics if m != 'name']  # Exclude name
    platforms = list(metrics_data.keys())
    
    # Number of metrics
    num_metrics = len(metrics)
    
    # Create figure
    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, polar=True)
    
    # Compute angle for each metric
    angles = np.linspace(0, 2*np.pi, num_metrics, endpoint=False).tolist()
    angles += angles[:1]  # Close the loop
    
    # Plot each platform
    for i, platform in enumerate(platforms):
        # Get values for this platform
        values = [metrics_data[platform][m] for m in metrics]
        
        # Normalize values based on whether higher is better
        normalized_values = []
        for j, m in enumerate(metrics):
            if metrics_info[m]['higher_is_better']:
                # For metrics where higher is better, normalize as is
                normalized_values.append(values[j])
            else:
                # For metrics where lower is better, invert the value
                # Use max value across all platforms for this metric as reference
                max_val = max([metrics_data[p][m] for p in platforms])
                if max_val > 0:
                    normalized_values.append(max_val - values[j])
                else:
                    normalized_values.append(0)
        
        # Close the loop
        normalized_values += normalized_values[:1]
        
        # Plot values
        ax.plot(angles, normalized_values, linewidth=2, linestyle='solid', 
                label=platform, color=COLORS[i % len(COLORS)])
        ax.fill(angles, normalized_values, color=COLORS[i % len(COLORS)], alpha=0.1)
    
    # Set metric labels
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels([m.replace('_', ' ').title() for m in metrics])
    
    # Add legend
    ax.legend(loc='upper right', bbox_to_anchor=(0.1, 0.1))
    
    # Add title
    plt.title(title, size=20, color='white', y=1.1)
    
    return fig, ax

def create_bar_chart(metrics_data: Dict[str, Dict[str, float]],
                    metric: str,
                    metric_info: Dict[str, Any],
                    title: Optional[str] = None) -> Tuple[Figure, Axes]:
    """
    Create bar chart for a specific metric
    
    Args:
        metrics_data: Dictionary of metrics data for each platform
        metric: Metric to plot
        metric_info: Information about the metric
        title: Chart title
        
    Returns:
        Figure and axes objects
    """
    # Extract data
    platforms = []
    values = []
    
    for platform, data in metrics_data.items():
        platforms.append(platform)
        values.append(data[metric])
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Create bars
    bars = ax.bar(platforms, values, color=COLORS[:len(platforms)])
    
    # Highlight our app
    if 'Insider Trading App' in platforms:
        idx = platforms.index('Insider Trading App')
        bars[idx].set_color('#FF5722')  # Highlight color
        bars[idx].set_edgecolor('white')
        bars[idx].set_linewidth(1.5)
    
    # Add values on top of bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{height:.2f}{metric_info["unit"]}',
                ha='center', va='bottom', color='white')
    
    # Set labels and title
    ax.set_xlabel('Platform')
    ax.set_ylabel(f'{metric.replace("_", " ").title()} ({metric_info["unit"]})')
    
    if title:
        ax.set_title(title)
    else:
        ax.set_title(f'{metric.replace("_", " ").title()} Comparison')
    
    # Add grid
    ax.grid(True, axis='y', linestyle='--', alpha=0.7)
    
    # Rotate x-axis labels for better readability
    plt.xticks(rotation=45, ha='right')
    
    # Adjust layout
    plt.tight_layout()
    
    return fig, ax

def create_heatmap(metrics_by_type: Dict[str, Dict[str, float]],
                  title: str = "Performance by Signal Type") -> Tuple[Figure, Axes]:
    """
    Create heatmap of metrics by signal type
    
    Args:
        metrics_by_type: Dictionary of metrics by signal type
        title: Chart title
        
    Returns:
        Figure and axes objects
    """
    # Convert to DataFrame
    data = []
    for signal_type, metrics in metrics_by_type.items():
        row = {'Signal Type': signal_type}
        row.update(metrics)
        data.append(row)
    
    df = pd.DataFrame(data)
    df = df.set_index('Signal Type')
    
    # Select numeric columns only
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Create heatmap
    sns.heatmap(df[numeric_cols], annot=True, fmt='.2f', cmap='viridis',
               linewidths=0.5, ax=ax)
    
    # Set title
    ax.set_title(title)
    
    # Adjust layout
    plt.tight_layout()
    
    return fig, ax

def create_network_diagram(competitors: Dict[str, Dict[str, Any]],
                         our_app_features: Dict[str, bool],
                         title: str = "Feature Comparison") -> Tuple[Figure, Axes]:
    """
    Create network diagram comparing features across platforms
    
    Args:
        competitors: Dictionary of competitor information
        our_app_features: Dictionary of our app features
        title: Chart title
        
    Returns:
        Figure and axes objects
    """
    # Create graph
    G = nx.Graph()
    
    # Add platform nodes
    G.add_node('Insider Trading App', type='platform')
    for competitor in competitors:
        G.add_node(competitor, type='platform')
    
    # Add feature nodes
    features = set()
    for competitor, info in competitors.items():
        for feature in ['api_available', 'insider_trading', 'risk_management']:
            if info[feature]:
                features.add(feature)
    
    for feature in features:
        G.add_node(feature.replace('_', ' ').title(), type='feature')
    
    # Add edges
    for competitor, info in competitors.items():
        for feature in ['api_available', 'insider_trading', 'risk_management']:
            if info[feature]:
                G.add_edge(competitor, feature.replace('_', ' ').title())
    
    # Add edges for our app
    for feature in features:
        if our_app_features.get(feature, False):
            G.add_edge('Insider Trading App', feature.replace('_', ' ').title())
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Set positions
    pos = nx.spring_layout(G, k=0.5, iterations=50)
    
    # Draw nodes
    platform_nodes = [node for node, attr in G.nodes(data=True) if attr.get('type') == 'platform']
    feature_nodes = [node for node, attr in G.nodes(data=True) if attr.get('type') == 'feature']
    
    nx.draw_networkx_nodes(G, pos, nodelist=platform_nodes, node_color='#2196F3', 
                          node_size=700, alpha=0.8, ax=ax)
    nx.draw_networkx_nodes(G, pos, nodelist=feature_nodes, node_color='#4CAF50',
                          node_size=500, alpha=0.8, ax=ax)
    
    # Highlight our app
    nx.draw_networkx_nodes(G, pos, nodelist=['Insider Trading App'], node_color='#FF5722',
                          node_size=900, alpha=0.9, ax=ax)
    
    # Draw edges
    nx.draw_networkx_edges(G, pos, width=1.5, alpha=0.5, ax=ax)
    
    # Draw labels
    nx.draw_networkx_labels(G, pos, font_size=10, font_color='white', ax=ax)
    
    # Set title
    ax.set_title(title)
    
    # Remove axis
    ax.axis('off')
    
    return fig, ax

def create_comparison_table(metrics_data: Dict[str, Dict[str, float]],
                          metrics_info: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
    """
    Create comparison table of metrics
    
    Args:
        metrics_data: Dictionary of metrics data for each platform
        metrics_info: Dictionary of metrics information
        
    Returns:
        DataFrame with comparison table
    """
    # Create DataFrame
    df = pd.DataFrame.from_dict(metrics_data, orient='index')
    
    # Format values
    for metric, info in metrics_info.items():
        if metric in df.columns:
            df[metric] = df[metric].apply(lambda x: f"{x:.2f}{info['unit']}")
    
    # Reset index
    df = df.reset_index().rename(columns={'index': 'Platform'})
    
    return df

def save_visualizations(output_dir: str, 
                       metrics_data: Dict[str, Dict[str, float]],
                       metrics_info: Dict[str, Dict[str, Any]],
                       metrics_by_type: Dict[str, Dict[str, float]],
                       competitors: Dict[str, Dict[str, Any]],
                       our_app_features: Dict[str, bool]) -> Dict[str, str]:
    """
    Save all visualizations to files
    
    Args:
        output_dir: Output directory
        metrics_data: Dictionary of metrics data for each platform
        metrics_info: Dictionary of metrics information
        metrics_by_type: Dictionary of metrics by signal type
        competitors: Dictionary of competitor information
        our_app_features: Dictionary of our app features
        
    Returns:
        Dictionary of file paths
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Save radar chart
    fig, _ = create_radar_chart(metrics_data, metrics_info)
    radar_path = os.path.join(output_dir, 'radar_chart.png')
    fig.savefig(radar_path, bbox_inches='tight', dpi=300)
    plt.close(fig)
    
    # Save bar charts for each metric
    bar_paths = {}
    for metric, info in metrics_info.items():
        fig, _ = create_bar_chart(metrics_data, metric, info)
        bar_path = os.path.join(output_dir, f'bar_chart_{metric}.png')
        fig.savefig(bar_path, bbox_inches='tight', dpi=300)
        plt.close(fig)
        bar_paths[metric] = bar_path
    
    # Save heatmap
    fig, _ = create_heatmap(metrics_by_type)
    heatmap_path = os.path.join(output_dir, 'heatmap.png')
    fig.savefig(heatmap_path, bbox_inches='tight', dpi=300)
    plt.close(fig)
    
    # Save network diagram
    fig, _ = create_network_diagram(competitors, our_app_features)
    network_path = os.path.join(output_dir, 'network_diagram.png')
    fig.savefig(network_path, bbox_inches='tight', dpi=300)
    plt.close(fig)
    
    # Save comparison table
    table = create_comparison_table(metrics_data, metrics_info)
    table_path = os.path.join(output_dir, 'comparison_table.csv')
    table.to_csv(table_path, index=False)
    
    # Return file paths
    return {
        'radar_chart': radar_path,
        'bar_charts': bar_paths,
        'heatmap': heatmap_path,
        'network_diagram': network_path,
        'comparison_table': table_path
    }

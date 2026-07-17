import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg') # Thread-safe non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA
from typing import Dict, List, Tuple, Any

def generate_pca_visualizations(
    pca_fit: PCA, 
    feature_names: List[str], 
    output_dir: str
) -> Dict[str, Any]:
    """
    Generates and saves Scree Plot, Cumulative Variance Curve, and Loading Heatmap.
    Returns calculated metadata (e.g. explained variance ratios, component threshold count).
    """
    os.makedirs(output_dir, exist_ok=True)
    
    explained_variance_ratio = pca_fit.explained_variance_ratio_
    cumulative_variance = np.cumsum(explained_variance_ratio)
    
    # 1. Component count for 95% threshold
    n_95 = int(np.argmax(cumulative_variance >= 0.95) + 1)
    
    # Theme configuration (Premium dark/light-compatible custom styles)
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    
    # 2. Plot Scree Plot
    plt.figure(figsize=(10, 5))
    bars = plt.bar(
        range(1, len(explained_variance_ratio) + 1), 
        explained_variance_ratio, 
        color='#4f46e5',  # Sleek Indigo
        edgecolor='none', 
        alpha=0.85, 
        width=0.6,
        label='Individual Component'
    )
    plt.xlabel('Principal Component', fontsize=11, fontweight='500', color='#374151')
    plt.ylabel('Explained Variance Ratio', fontsize=11, fontweight='500', color='#374151')
    plt.title('Scree Plot - Explained Variance Ratio by Component', fontsize=13, fontweight='bold', color='#111827', pad=15)
    plt.xticks(range(1, len(explained_variance_ratio) + 1))
    plt.grid(True, linestyle='--', alpha=0.5, axis='y')
    plt.tight_layout()
    scree_path = os.path.join(output_dir, 'scree_plot.png')
    plt.savefig(scree_path, dpi=200, bbox_inches='tight', transparent=True)
    plt.close()
    
    # 3. Plot Cumulative Variance Curve
    plt.figure(figsize=(10, 5))
    plt.plot(
        range(1, len(cumulative_variance) + 1), 
        cumulative_variance, 
        marker='o', 
        color='#db2777',  # Deep pink
        linewidth=2.5, 
        markersize=6,
        label='Cumulative Explained Variance'
    )
    plt.axhline(y=0.95, color='#dc2626', linestyle='--', linewidth=1.5, label='95% Explained Variance Threshold')
    plt.axvline(x=n_95, color='#059669', linestyle=':', linewidth=2, label=f'95% Cutoff ({n_95} Components)')
    plt.xlabel('Number of Principal Components', fontsize=11, fontweight='500', color='#374151')
    plt.ylabel('Cumulative Variance Explained', fontsize=11, fontweight='500', color='#374151')
    plt.title('Cumulative Explained Variance Curve', fontsize=13, fontweight='bold', color='#111827', pad=15)
    plt.xticks(range(1, len(cumulative_variance) + 1))
    plt.legend(frameon=True, facecolor='#ffffff', edgecolor='#e5e7eb', fontsize=10)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    cum_path = os.path.join(output_dir, 'cumulative_variance.png')
    plt.savefig(cum_path, dpi=200, bbox_inches='tight', transparent=True)
    plt.close()
    
    # 4. Plot Loading Heatmap (First 3 principal components)
    num_pcs = min(3, pca_fit.n_components_)
    loadings = pca_fit.components_[:num_pcs].T # (n_features, num_pcs)
    
    loadings_df = pd.DataFrame(
        loadings, 
        index=feature_names, 
        columns=[f'PC{i+1}' for i in range(num_pcs)]
    )
    
    plt.figure(figsize=(9, 10))
    sns.heatmap(
        loadings_df, 
        annot=True, 
        fmt=".3f", 
        cmap="coolwarm", 
        center=0,
        linewidths=0.5,
        cbar_kws={'label': 'Feature Loadings / Coefficient Weight'}
    )
    plt.title('PCA Loading Heatmap (First 3 Principal Components)', fontsize=13, fontweight='bold', color='#111827', pad=15)
    plt.ylabel('Original Input Features', fontsize=11, fontweight='500', color='#374151')
    plt.xlabel('Principal Components', fontsize=11, fontweight='500', color='#374151')
    plt.tight_layout()
    heatmap_path = os.path.join(output_dir, 'pca_loadings_heatmap.png')
    plt.savefig(heatmap_path, dpi=200, bbox_inches='tight', transparent=True)
    plt.close()
    
    # Calculate feature contributions for report table
    # Absolute loading shows feature contribution strength
    top_contributors = {}
    for i in range(num_pcs):
        pc_loadings = loadings_df[f'PC{i+1}']
        sorted_loadings = pc_loadings.abs().sort_values(ascending=False)
        top_contributors[f'PC{i+1}'] = [
            {"feature": feat, "loading": pc_loadings[feat]}
            for feat in sorted_loadings.head(5).index
        ]
        
    return {
        "scree_plot_path": scree_path,
        "cumulative_variance_path": cum_path,
        "heatmap_path": heatmap_path,
        "explained_variance_ratio": [float(x) for x in explained_variance_ratio],
        "cumulative_variance": [float(x) for x in cumulative_variance],
        "n_95_components": n_95,
        "top_contributors": top_contributors
    }

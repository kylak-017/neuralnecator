import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    try:
        # 1. Read the exported AI blueprint
        df = pd.read_csv("ai_optimized_genetic_blueprint.csv")
    except FileNotFoundError:
        print("Error: 'ai_optimized_genetic_blueprint.csv' not found. Run extract_blueprint.py first.")
        return

    # 2. Reconstruct the physical boundaries using the saved AI Action Values
    df['Baseline Capacity'] = 10.0
    df['AI Capacity'] = ((df['AI Action Value'] + 1.0) * 5.0).clip(lower=0.0)
    
    # 3. Calculate absolute deviation from baseline to find the most heavily modified paths
    df['Impact Magnitude'] = (df['AI Capacity'] - df['Baseline Capacity']).abs()
    
    # Sort and slice out the top 12 most critically rewired metabolic hubs
    top_modified = df.sort_values(by='Impact Magnitude', ascending=False).head(12)

    # 4. Re-shape the dataframe for side-by-side seaborn plotting (Melting)
    plot_data = pd.melt(
        top_modified, 
        id_vars=['Reaction ID', 'Enzyme Name'], 
        value_vars=['Baseline Capacity', 'AI Capacity'],
        var_name='Condition', 
        value_name='Flux Capacity Bound (mmol/gDCW/h)'
    )

    # Clean up name strings and shorten them slightly if they are excessively long
    def clean_label(row):
        clean_name = str(row['Enzyme Name']).replace('_rxn', '').replace('-RXN', '')
        # If the name is monstrously long, truncate it neatly with an ellipsis
        if len(clean_name) > 35:
            clean_name = clean_name[:32] + "..."
        return f"{row['Reaction ID']}\n({clean_name})"

    plot_data['Display Label'] = plot_data.apply(clean_label, axis=1)

    # 5. Initialize an Expanded Plot Window (Wider horizontal allocation)
    plt.figure(figsize=(14, 8), dpi=300)
    sns.set_theme(style="whitegrid")

    # Custom academic color scheme (Slate gray vs deep bio-tech blue)
    palette = {"Baseline Capacity": "#94a3b8", "AI Capacity": "#0284c7"}

    # Generate the grouping bar plot
    ax = sns.barplot(
        x='Flux Capacity Bound (mmol/gDCW/h)', 
        y='Display Label', 
        hue='Condition', 
        data=plot_data, 
        palette=palette,
        edgecolor='black',
        linewidth=0.7
    )

    # 6. Stylize, Pad, and Clear the Graph Area
    plt.title("AI-Driven Metabolic Rewiring: Top Genomic Flux Capacity Shifts", fontsize=15, fontweight='bold', pad=25)
    plt.xlabel("Maximum Allowed Kinetic Velocity Bound ($v_{max}$ in mmol/gDCW/h)", fontsize=12, fontweight='bold', labelpad=12)
    plt.ylabel("Target Enzyme Pathway", fontsize=12, fontweight='bold', labelpad=15)
    
    # Scale X-axis bounds cleanly
    plt.xlim(0, 11)
    plt.xticks(range(0, 12, 2), fontsize=11)
    
    # CRITICAL SCALE CORRECTION: Drop the font size of the vertical labels to prevent overlaps
    plt.yticks(fontsize=9, va='center') 
    
    # CRITICAL LEGEND CORRECTION: Use bbox_to_anchor to push the legend entirely outside the chart area
    plt.legend(
        title="Strains Profile", 
        title_fontproperties={'weight':'bold', 'size': 11},
        fontsize=10,
        loc="upper left", 
        bbox_to_anchor=(1.02, 1), # Pushes it 2% past the right-side bounding box
        frameon=True, 
        facecolor='white', 
        edgecolor='#e2e8f0'
    )
    
    # 7. Apply a tight layout with strict bounding box containment
    plt.tight_layout()
    
    # Save as print-ready high-resolution vector layout
    plt.savefig("genomic_flux_shifts_comparison.png", bbox_inches='tight')
    print("[Success] Re-scaled flux comparison plot exported to 'genomic_flux_shifts_comparison.png'.")
    plt.show()

if __name__ == "__main__":
    main()
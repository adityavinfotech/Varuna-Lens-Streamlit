#!/usr/bin/env python3
"""
Demo script for Folium visualizations in Varuna Lens
Run this to generate individual interactive maps
"""

from varuna_lens import load_data, plot_interactive_map, plot_temperature_heatmap, plot_salinity_map

def main():
    print("🌊 Varuna Lens - Folium Visualization Demo")
    print("=" * 50)
    
    # Load data
    print("Loading floats.json...")
    df = load_data("floats.json")
    print(f"✅ Loaded {len(df)} records from {df['float_id'].nunique()} floats\n")
    
    # Generate individual maps
    print("🗺️  Generating interactive float map...")
    plot_interactive_map(df, "demo_float_map.html")
    
    print("\n🌡️  Generating temperature heatmap...")
    plot_temperature_heatmap(df, "demo_temperature_heatmap.html")
    
    print("\n🧂 Generating salinity map...")
    plot_salinity_map(df, "demo_salinity_map.html")
    
    print("\n" + "=" * 50)
    print("🎉 All Folium maps generated successfully!")
    print("📁 Check the following HTML files:")
    print("   • demo_float_map.html - Interactive float locations")
    print("   • demo_temperature_heatmap.html - Temperature heatmap")
    print("   • demo_salinity_map.html - Salinity visualization")
    print("\n💡 These maps will open automatically in your browser!")

if __name__ == "__main__":
    main()

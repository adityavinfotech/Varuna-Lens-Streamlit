import json
import pandas as pd
import plotly.express as px
import folium
from folium.plugins import HeatMap
from datetime import datetime
import webbrowser
import os

# ---------------------------------------------------------
# 1. Load Dummy Data
# ---------------------------------------------------------
def load_data(json_file: str) -> pd.DataFrame:
    with open(json_file) as f:
        data = json.load(f)

    records = []
    for float_ in data["floats"]:
        for profile in float_["profiles"]:
            for meas in profile["measurements"]:
                records.append({
                    "float_id": float_["float_id"],
                    "lat": float_["location"]["latitude"],
                    "lon": float_["location"]["longitude"],
                    "date": datetime.fromisoformat(profile["date"]),
                    "depth_m": meas["depth_m"],
                    "temperature_c": meas["temperature_c"],
                    "salinity_psu": meas["salinity_psu"]
                })

    df = pd.DataFrame(records)
    return df


# ---------------------------------------------------------
# 2. Query Functions
# ---------------------------------------------------------
def query_region(df: pd.DataFrame, lat_min, lat_max, lon_min, lon_max) -> pd.DataFrame:
    """Filter floats by lat/lon bounding box"""
    return df[(df["lat"].between(lat_min, lat_max)) & (df["lon"].between(lon_min, lon_max))]

def query_time(df: pd.DataFrame, start_date, end_date) -> pd.DataFrame:
    """Filter by time window"""
    return df[(df["date"] >= start_date) & (df["date"] <= end_date)]

def query_depth(df: pd.DataFrame, min_depth, max_depth) -> pd.DataFrame:
    """Filter by depth range"""
    return df[(df["depth_m"].between(min_depth, max_depth))]


# ---------------------------------------------------------
# 3. Visualization Functions
# ---------------------------------------------------------
def plot_map(df: pd.DataFrame):
    """Show float locations on a map"""
    fig = px.scatter_geo(
        df.drop_duplicates(subset=["float_id"]), 
        lat="lat", lon="lon",
        hover_name="float_id",
        title="Active ARGO Floats"
    )
    fig.show()

def plot_profile(df: pd.DataFrame, float_id: str):
    """Plot depth vs temperature and salinity for one float"""
    sub = df[df["float_id"] == float_id]

    fig = px.line(
        sub, x="temperature_c", y="depth_m",
        title=f"Temperature Profile (Float {float_id})",
        labels={"temperature_c": "Temperature (°C)", "depth_m": "Depth (m)"}
    )
    fig.update_yaxes(autorange="reversed")
    fig.show()

    fig = px.line(
        sub, x="salinity_psu", y="depth_m",
        title=f"Salinity Profile (Float {float_id})",
        labels={"salinity_psu": "Salinity (PSU)", "depth_m": "Depth (m)"}
    )
    fig.update_yaxes(autorange="reversed")
    fig.show()

def plot_timeseries(df: pd.DataFrame, float_id: str):
    """Plot salinity/temperature vs time at surface (0m)"""
    sub = df[(df["float_id"] == float_id) & (df["depth_m"] == 0)]

    fig = px.line(
        sub, x="date", y="temperature_c",
        title=f"Surface Temperature Over Time (Float {float_id})",
        labels={"temperature_c": "Temperature (°C)"}
    )
    fig.show()

    fig = px.line(
        sub, x="date", y="salinity_psu",
        title=f"Surface Salinity Over Time (Float {float_id})",
        labels={"salinity_psu": "Salinity (PSU)"}
    )
    fig.show()


# ---------------------------------------------------------
# 3B. Folium-based Interactive Visualizations
# ---------------------------------------------------------
def plot_interactive_map(df: pd.DataFrame, save_path: str = "float_map.html"):
    """Create an interactive map with float locations using Folium"""
    # Get unique float locations
    float_locations = df.drop_duplicates(subset=["float_id"])
    
    # Calculate center of map based on float locations
    center_lat = float_locations["lat"].mean()
    center_lon = float_locations["lon"].mean()
    
    # Create base map
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=6,
        tiles='OpenStreetMap'
    )
    
    # Add different tile layers
    folium.TileLayer(
        tiles='https://stamen-tiles-{s}.a.ssl.fastly.net/terrain/{z}/{x}/{y}.png',
        attr='Map tiles by Stamen Design, under CC BY 3.0. Data by OpenStreetMap, under ODbL.',
        name='Stamen Terrain'
    ).add_to(m)
    folium.TileLayer(
        tiles='CartoDB positron',
        name='CartoDB Positron'
    ).add_to(m)
    
    # Add markers for each float
    for _, float_data in float_locations.iterrows():
        # Get latest profile data for this float
        float_profiles = df[df["float_id"] == float_data["float_id"]]
        latest_temp = float_profiles[float_profiles["depth_m"] == 0]["temperature_c"].iloc[0]
        latest_salinity = float_profiles[float_profiles["depth_m"] == 0]["salinity_psu"].iloc[0]
        
        # Create popup content
        popup_content = f"""
        <div style="width: 200px;">
            <h4>Float {float_data['float_id']}</h4>
            <p><b>Location:</b> {float_data['lat']:.2f}°N, {float_data['lon']:.2f}°E</p>
            <p><b>Surface Temperature:</b> {latest_temp}°C</p>
            <p><b>Surface Salinity:</b> {latest_salinity} PSU</p>
            <p><b>Profiles:</b> {len(float_profiles)} measurements</p>
        </div>
        """
        
        # Color code by temperature
        if latest_temp > 26:
            color = 'red'
        elif latest_temp > 22:
            color = 'orange'
        else:
            color = 'blue'
        
        folium.Marker(
            location=[float_data["lat"], float_data["lon"]],
            popup=folium.Popup(popup_content, max_width=250),
            tooltip=f"Float {float_data['float_id']} - {latest_temp}°C",
            icon=folium.Icon(color=color, icon='info-sign')
        ).add_to(m)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    # Save map
    m.save(save_path)
    print(f"Interactive map saved as {save_path}")
    
    # Open in browser
    webbrowser.open(f"file://{os.path.abspath(save_path)}")
    
    return m

def plot_temperature_heatmap(df: pd.DataFrame, save_path: str = "temperature_heatmap.html"):
    """Create a temperature heatmap using Folium"""
    # Get surface temperature data (depth = 0)
    surface_data = df[df["depth_m"] == 0].copy()
    
    # Calculate center
    center_lat = surface_data["lat"].mean()
    center_lon = surface_data["lon"].mean()
    
    # Create base map
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=6,
        tiles='CartoDB dark_matter'
    )
    
    # Prepare data for heatmap [lat, lon, temperature]
    heat_data = [[row["lat"], row["lon"], row["temperature_c"]] 
                 for _, row in surface_data.iterrows()]
    
    # Add heatmap
    HeatMap(
        heat_data,
        min_opacity=0.2,
        max_zoom=18,
        radius=50,
        blur=30,
        gradient={0.4: 'blue', 0.65: 'lime', 0.8: 'orange', 1.0: 'red'}
    ).add_to(m)
    
    # Add markers for reference
    for _, row in surface_data.iterrows():
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=8,
            popup=f"Float {row['float_id']}: {row['temperature_c']}°C",
            color='white',
            weight=2,
            fillColor='yellow',
            fillOpacity=0.8
        ).add_to(m)
    
    # Save and open
    m.save(save_path)
    print(f"Temperature heatmap saved as {save_path}")
    webbrowser.open(f"file://{os.path.abspath(save_path)}")
    
    return m

def plot_salinity_map(df: pd.DataFrame, save_path: str = "salinity_map.html"):
    """Create a salinity visualization map using Folium"""
    # Get surface salinity data
    surface_data = df[df["depth_m"] == 0].copy()
    
    # Calculate center
    center_lat = surface_data["lat"].mean()
    center_lon = surface_data["lon"].mean()
    
    # Create base map
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=6,
        tiles='OpenStreetMap'
    )
    
    # Add circles sized by salinity
    for _, row in surface_data.iterrows():
        # Scale radius based on salinity (normalize to 5-20 pixel range)
        radius = 5 + (row["salinity_psu"] - surface_data["salinity_psu"].min()) * 15 / (
            surface_data["salinity_psu"].max() - surface_data["salinity_psu"].min()
        )
        
        # Color based on salinity level
        if row["salinity_psu"] > 35.5:
            color = 'red'
        elif row["salinity_psu"] > 35.0:
            color = 'orange'
        else:
            color = 'blue'
        
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=radius,
            popup=f"""
            <b>Float {row['float_id']}</b><br>
            Salinity: {row['salinity_psu']} PSU<br>
            Temperature: {row['temperature_c']}°C
            """,
            color='black',
            weight=1,
            fillColor=color,
            fillOpacity=0.7
        ).add_to(m)
    
    # Add legend
    legend_html = '''
    <div style="position: fixed; 
                top: 10px; right: 10px; width: 150px; height: 90px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px">
    <p><b>Salinity (PSU)</b></p>
    <p><i class="fa fa-circle" style="color:blue"></i> < 35.0</p>
    <p><i class="fa fa-circle" style="color:orange"></i> 35.0 - 35.5</p>
    <p><i class="fa fa-circle" style="color:red"></i> > 35.5</p>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # Save and open
    m.save(save_path)
    print(f"Salinity map saved as {save_path}")
    webbrowser.open(f"file://{os.path.abspath(save_path)}")
    
    return m


# ---------------------------------------------------------
# 4. Chat-like Query Stub
# ---------------------------------------------------------
def chat_query(df: pd.DataFrame, query: str):
    """Very simple natural language → filter mapping"""
    query = query.lower()

    if "arabian sea" in query:
        result = query_region(df, 5, 25, 55, 75)  # rough bbox
    elif "equator" in query:
        result = query_region(df, -5, 5, 0, 360)
    else:
        result = df

    if "january" in query:
        result = query_time(result, datetime(2025,1,1), datetime(2025,1,31))

    print(f"Query: {query}")
    print(f"Results: {len(result)} records")
    print(result.head())
    return result


# ---------------------------------------------------------
# 5. Main (Demo Flow)
# ---------------------------------------------------------
if __name__ == "__main__":
    # Load the floats.json data
    print("Loading floats.json...")
    df = load_data("floats.json")
    print(f"Successfully loaded {len(df)} records from {df['float_id'].nunique()} floats")
    print("\nData preview:")
    print(df.head())
    print(f"\nData shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")

    # Example usage
    print("\n" + "="*50)
    print("DEMO: Generating Plotly visualizations...")
    plot_map(df)
    plot_profile(df, "2901623")
    plot_timeseries(df, "2901677")
    
    print("\n" + "="*50)
    print("DEMO: Generating Folium interactive maps...")
    plot_interactive_map(df)
    plot_temperature_heatmap(df)
    plot_salinity_map(df)

    # Simulated chat
    print("\n" + "="*50)
    print("DEMO: Natural language query...")
    chat_query(df, "show me salinity profiles in the Arabian Sea in January")

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from streamlit_folium import st_folium
from folium.plugins import HeatMap
import json
from datetime import datetime
import numpy as np
import re

# Page configuration
st.set_page_config(
    page_title="🌊 Varuna Lens - Ocean Data Dashboard",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

@st.cache_data
def load_data(json_file: str) -> pd.DataFrame:
    """Load and process float data from JSON file"""
    try:
        with open(json_file, 'r') as f:
            data = json.load(f)
        
        records = []
        for float_ in data["floats"]:
            for profile in float_["profiles"]:
                for meas in profile["measurements"]:
                    records.append({
                        "float_id": float_["float_id"],
                        "platform_type": float_.get("platform_type", "Unknown"),
                        "status": float_.get("status", "active"),
                        "battery_level": float_.get("battery_level", 100),
                        "lat": float_["location"]["latitude"],
                        "lon": float_["location"]["longitude"],
                        "date": datetime.fromisoformat(profile["date"]),
                        "depth_m": meas["depth_m"],
                        "temperature_c": meas["temperature_c"],
                        "salinity_psu": meas["salinity_psu"],
                        "pressure_dbar": meas.get("pressure_dbar", 0),
                        "oxygen_umol_kg": meas.get("oxygen_umol_kg", 200)
                    })
        
        return pd.DataFrame(records)
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()

def create_folium_map(df: pd.DataFrame, map_type: str = "locations"):
    """Create Folium maps"""
    if df.empty:
        return None
    
    float_locations = df.drop_duplicates(subset=["float_id"])
    center_lat = float_locations["lat"].mean()
    center_lon = float_locations["lon"].mean()
    
    m = folium.Map(location=[center_lat, center_lon], zoom_start=6)
    
    if map_type == "locations":
        for _, float_data in float_locations.iterrows():
            surface_data = df[(df["float_id"] == float_data["float_id"]) & (df["depth_m"] == 0)].iloc[0]
            
            color = 'green' if float_data['status'] == 'active' else 'orange'
            
            popup_content = f"""
            <div style="width: 200px;">
                <h4>Float {float_data['float_id']}</h4>
                <p><b>Status:</b> {float_data['status']}</p>
                <p><b>Location:</b> {float_data['lat']:.2f}°N, {float_data['lon']:.2f}°E</p>
                <p><b>Temperature:</b> {surface_data['temperature_c']}°C</p>
                <p><b>Salinity:</b> {surface_data['salinity_psu']} PSU</p>
            </div>
            """
            
            folium.Marker(
                location=[float_data["lat"], float_data["lon"]],
                popup=folium.Popup(popup_content, max_width=250),
                icon=folium.Icon(color=color, icon='tint')
            ).add_to(m)
    
    elif map_type == "temperature":
        surface_data = df[df["depth_m"] == 0]
        heat_data = [[row["lat"], row["lon"], row["temperature_c"]] for _, row in surface_data.iterrows()]
        HeatMap(heat_data, radius=50, blur=30).add_to(m)
    
    return m

def process_chat_query(query: str, df: pd.DataFrame):
    """Process natural language queries"""
    query_lower = query.lower()
    result = df.copy()
    response_parts = []
    
    # Location filters
    if 'arabian sea' in query_lower:
        result = result[(result['lat'].between(5, 25)) & (result['lon'].between(55, 75))]
        response_parts.append("🌍 Arabian Sea region")
    
    # Depth filters
    if 'surface' in query_lower:
        result = result[result['depth_m'] == 0]
        response_parts.append("🌊 Surface measurements")
    elif 'deep' in query_lower:
        result = result[result['depth_m'] >= 200]
        response_parts.append("🕳️ Deep measurements")
    
    # Temperature filters
    if 'warm' in query_lower:
        result = result[result['temperature_c'] > 26]
        response_parts.append("🌡️ Warm waters")
    elif 'cold' in query_lower:
        result = result[result['temperature_c'] < 20]
        response_parts.append("❄️ Cold waters")
    
    # Status filters
    if 'active' in query_lower:
        result = result[result['status'] == 'active']
        response_parts.append("✅ Active floats")
    
    if result.empty:
        return result, "❌ No data matches your query."
    
    summary = f"📊 Found {len(result)} measurements from {result['float_id'].nunique()} floats"
    if response_parts:
        summary += "\n\n🔍 Filters: " + ", ".join(response_parts)
    
    return result, summary

# Main App
def main():
    st.markdown('<h1 class="main-header">🌊 Varuna Lens Dashboard</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 🎛️ Controls")
        
        data_source = st.selectbox("📊 Data Source", ["enhanced_floats.json", "floats.json"])
        
        try:
            df = load_data(data_source)
            if df.empty:
                st.error("No data loaded!")
                return
        except:
            st.error("Could not load data file!")
            return
        
        st.success(f"✅ Loaded {len(df)} records")
        
        # Filters
        selected_floats = st.multiselect("Select Floats", df['float_id'].unique(), df['float_id'].unique())
        depth_range = st.slider("Depth Range (m)", 0, int(df['depth_m'].max()), (0, int(df['depth_m'].max())))
    
    # Apply filters
    filtered_df = df[
        (df['float_id'].isin(selected_floats)) &
        (df['depth_m'].between(depth_range[0], depth_range[1]))
    ]
    
    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🏠 Overview", "🗺️ Maps", "📊 Analytics", "💬 Chat"])
    
    with tab1:
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🌊 Total Floats", df['float_id'].nunique())
        with col2:
            st.metric("📊 Measurements", len(df))
        with col3:
            avg_temp = df[df['depth_m'] == 0]['temperature_c'].mean()
            st.metric("🌡️ Avg Surface Temp", f"{avg_temp:.1f}°C")
        with col4:
            avg_sal = df[df['depth_m'] == 0]['salinity_psu'].mean()
            st.metric("🧂 Avg Salinity", f"{avg_sal:.1f} PSU")
        
        # Status overview
        col1, col2 = st.columns(2)
        with col1:
            status_counts = df.drop_duplicates('float_id')['status'].value_counts()
            fig = px.pie(values=status_counts.values, names=status_counts.index, title="Float Status")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            platform_counts = df.drop_duplicates('float_id')['platform_type'].value_counts()
            fig = px.bar(x=platform_counts.index, y=platform_counts.values, title="Platform Types")
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.markdown("### 🗺️ Interactive Maps")
        
        col1, col2 = st.columns([3, 1])
        with col2:
            map_type = st.radio("Map Type", ["locations", "temperature"], 
                              format_func=lambda x: "🎯 Locations" if x == "locations" else "🌡️ Temperature")
        
        with col1:
            folium_map = create_folium_map(filtered_df, map_type)
            if folium_map:
                st_folium(folium_map, width=700, height=500)
    
    with tab3:
        st.markdown("### 📊 Data Analytics")
        
        analysis_type = st.selectbox("Analysis", ["Temperature Profiles", "T-S Diagram", "Time Series"])
        
        if analysis_type == "Temperature Profiles":
            selected_float = st.selectbox("Select Float", filtered_df['float_id'].unique())
            float_data = filtered_df[filtered_df['float_id'] == selected_float]
            
            fig = px.line(float_data, x='temperature_c', y='depth_m', 
                         title=f'Temperature Profile - Float {selected_float}')
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(fig, use_container_width=True)
        
        elif analysis_type == "T-S Diagram":
            fig = px.scatter(filtered_df, x='salinity_psu', y='temperature_c', color='depth_m',
                           title='Temperature-Salinity Diagram')
            st.plotly_chart(fig, use_container_width=True)
        
        elif analysis_type == "Time Series":
            surface_data = filtered_df[filtered_df['depth_m'] == 0]
            fig = px.line(surface_data, x='date', y='temperature_c', color='float_id',
                         title='Surface Temperature Time Series')
            st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.markdown("### 💬 Chat Interface")
        st.markdown("Ask questions about the ocean data!")
        
        with st.expander("💡 Example Queries"):
            st.markdown("- 'Show me warm surface waters'\n- 'Find active floats'\n- 'Show deep measurements'")
        
        user_query = st.text_input("🔍 Enter query:", placeholder="e.g., Show me warm surface waters")
        
        if st.button("🚀 Analyze") and user_query:
            query_result, response = process_chat_query(user_query, df)
            
            st.session_state.chat_history.append({
                "query": user_query,
                "response": response,
                "timestamp": datetime.now()
            })
            
            st.info(response)
            
            if not query_result.empty:
                # Quick visualization
                if len(query_result['float_id'].unique()) > 1:
                    fig = px.scatter(query_result, x='temperature_c', y='salinity_psu', 
                                   color='float_id', title='Query Results')
                    st.plotly_chart(fig, use_container_width=True)
                
                st.dataframe(query_result[['float_id', 'depth_m', 'temperature_c', 'salinity_psu']].head())
        
        # Chat history
        if st.session_state.chat_history:
            st.markdown("### 📜 Recent Queries")
            for chat in reversed(st.session_state.chat_history[-3:]):
                with st.expander(f"Query: {chat['query'][:30]}..."):
                    st.write(f"**Q:** {chat['query']}")
                    st.write(f"**A:** {chat['response']}")

if __name__ == "__main__":
    main()

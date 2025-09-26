# 🌊 Varuna Lens - Ocean Data Dashboard

A comprehensive Streamlit dashboard for visualizing and analyzing oceanographic float data with interactive maps, chat interface, and advanced analytics.

## ✨ Features

### 🏠 Overview Tab
- **Fleet Metrics**: Total floats, measurements, average surface temperature and salinity
- **Status Distribution**: Pie chart showing active vs maintenance floats
- **Platform Types**: Bar chart of APEX vs NAVIS platforms
- **Recent Activity**: Expandable cards showing latest float information

### 🗺️ Interactive Maps
- **Float Locations**: Interactive Folium map with detailed popups
- **Temperature Heatmap**: Heat visualization of surface temperatures
- **Multi-layer Support**: Different map themes and overlays
- **Real-time Filtering**: Maps update based on sidebar filters

### 📊 Advanced Analytics
- **Temperature Profiles**: Depth vs temperature plots for individual floats
- **T-S Diagrams**: Temperature-Salinity scatter plots with depth coloring
- **Time Series**: Surface parameter evolution over time
- **Multi-float Comparisons**: Side-by-side profile analysis

### 💬 Natural Language Chat Interface
- **Smart Query Processing**: Ask questions in plain English
- **Example Queries**:
  - "Show me warm surface waters"
  - "Find active floats in the Arabian Sea"
  - "What's the temperature at 100m depth?"
  - "Show floats in maintenance"
- **Query History**: Track and revisit previous analyses
- **Automatic Visualizations**: Generate plots based on query results

### 🎛️ Interactive Widgets
- **Float Selection**: Multi-select dropdown for specific floats
- **Depth Range Slider**: Filter measurements by depth
- **Temperature Range Slider**: Filter by temperature values
- **Status Filter**: Show only active, maintenance, or all floats
- **Real-time Updates**: All visualizations update instantly

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Dashboard
```bash
streamlit run streamlit_dashboard.py
```

### 3. Open in Browser
The dashboard will automatically open at `http://localhost:8501`

## 📊 Data Structure

The dashboard uses enhanced JSON data with the following structure:
- **Float Information**: ID, platform type, deployment date, status, battery level
- **Location Data**: Latitude, longitude coordinates
- **Profile Measurements**: Temperature, salinity, pressure, oxygen at various depths
- **Temporal Data**: Multiple measurement cycles over time

## 🔧 Usage Examples

### Basic Exploration
1. Start with the **Overview** tab to understand your fleet
2. Use **Maps** to see geographic distribution
3. Explore **Analytics** for detailed scientific analysis

### Chat Interface Examples
```
User: "Show me warm surface waters"
Response: 🌡️ Filtered to warm waters (>26°C)
📊 Found 45 measurements from 3 floats

User: "Find floats in the Arabian Sea"
Response: 🌍 Filtered to Arabian Sea region
📊 Found 22 measurements from 2 floats
```

### Advanced Analysis
- Compare temperature profiles across different floats
- Analyze T-S relationships to identify water masses
- Track temporal changes in surface conditions
- Identify maintenance needs based on battery levels

## 📁 File Structure
```
Varuna Lens/
├── streamlit_dashboard.py      # Main dashboard application
├── enhanced_floats.json        # Enhanced dataset with more parameters
├── floats.json                 # Original dataset
├── varuna_lens.py             # Original analysis functions
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🛠️ Technical Details

### Built With
- **Streamlit**: Web application framework
- **Plotly**: Interactive visualizations
- **Folium**: Interactive maps
- **Pandas**: Data manipulation
- **NumPy**: Numerical computations

### Key Components
- **Data Loading**: Cached JSON processing for performance
- **Interactive Maps**: Folium integration with Streamlit
- **Natural Language Processing**: Simple query parsing for chat interface
- **Real-time Filtering**: Dynamic data updates based on user selections

## 🎯 Future Enhancements

- **Machine Learning**: Anomaly detection in oceanographic data
- **Export Features**: Download filtered data and visualizations
- **Real-time Data**: Connect to live ARGO float feeds
- **Advanced Chat**: More sophisticated NLP for complex queries
- **Collaborative Features**: Share analyses and annotations

## 📞 Support

For questions or issues, refer to the original Varuna Lens codebase or extend the chat interface functionality.

---

**🌊 Dive into ocean data with Varuna Lens!** 🌊

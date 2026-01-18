import streamlit as st
import pandas as pd
import numpy as np
import cv2
from PIL import Image
import plotly.graph_objects as go
from datetime import datetime, timedelta
from fpdf import FPDF
import time
import requests
from bs4 import BeautifulSoup

# --- 1. MISSION CONTROL STYLING (Cyberpunk Digital Twin Interface) ---
st.set_page_config(page_title="AgriSense-Sim | Digital Twin", layout="wide", page_icon="🛰️")

st.markdown("""
    <style>
    /* Global Background with Radial Gradient */
    .stApp {
        background: radial-gradient(circle, #101524 0%, #07090f 100%) !important;
        color: #ffffff;
    }
    
    /* Main Container Glassmorphism */
    .main .block-container {
        backdrop-filter: blur(10px);
        background: rgba(7, 9, 15, 0.3);
    }
    
    /* Metric Cards with Glassmorphism, Shadow, and Scanline */
    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(10px) !important;
        border-radius: 15px;
        border: 1px solid rgba(0, 255, 65, 0.3) !important;
        padding: 20px !important;
        box-shadow: 0 0 15px rgba(0, 255, 65, 0.1) !important;
        position: relative;
        overflow: hidden;
    }
    
    /* Scanline Overlay Effect */
    [data-testid="stMetric"]::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(
            transparent 0%,
            rgba(0, 255, 65, 0.03) 50%,
            transparent 100%
        );
        pointer-events: none;
        z-index: 1;
    }
    
    [data-testid="stMetricValue"] > div {
        color: #00ff41 !important;
        font-family: 'Monaco', monospace !important;
        font-weight: bold !important;
        text-shadow: 0 0 10px rgba(0, 255, 65, 0.5) !important;
        position: relative;
        z-index: 2;
    }
    
    [data-testid="stMetricLabel"] > div {
        color: #ffffff !important;
        text-transform: uppercase !important;
        font-size: 0.85rem !important;
        letter-spacing: 1px !important;
        position: relative;
        z-index: 2;
    }
    
    /* Sidebar Control Deck Styling */
    [data-testid="stSidebar"] {
        background: #0e1117 !important;
        border-right: 1px solid rgba(0, 255, 65, 0.2) !important;
    }
    
    /* Input Fields with Neon Borders */
    [data-testid="stSidebar"] input[type="text"],
    [data-testid="stSidebar"] input[type="password"] {
        background: rgba(0, 0, 0, 0.3) !important;
        border: 1px solid rgba(0, 255, 65, 0.3) !important;
        border-radius: 5px !important;
        color: #00ff41 !important;
        padding: 8px !important;
    }
    
    [data-testid="stSidebar"] input[type="text"]:focus,
    [data-testid="stSidebar"] input[type="password"]:focus {
        border: 1px solid rgba(0, 255, 65, 0.8) !important;
        box-shadow: 0 0 10px rgba(0, 255, 65, 0.3) !important;
        outline: none !important;
    }
    
    /* Tabs with Glowing Underline */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(0, 0, 0, 0.2) !important;
        border-radius: 8px 8px 0 0 !important;
        padding: 10px 20px !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: rgba(0, 255, 65, 0.1) !important;
        border-bottom: 2px solid #00ff41 !important;
        box-shadow: 0px 2px 5px #00ff41 !important;
    }
    
    /* Buttons */
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #00c853, #b2ff59) !important;
        color: #0b0f19 !important;
        border: none !important;
        font-weight: 800 !important;
        border-radius: 8px !important;
        box-shadow: 0 0 10px rgba(0, 255, 65, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    
    div.stButton > button:first-child:hover {
        box-shadow: 0 0 20px rgba(0, 255, 65, 0.6) !important;
        transform: translateY(-2px) !important;
    }
    
    /* Expander Styling */
    [data-testid="stExpander"] {
        background: rgba(0, 0, 0, 0.2) !important;
        border: 1px solid rgba(0, 255, 65, 0.2) !important;
        border-radius: 8px !important;
        margin-bottom: 10px !important;
    }
    
    /* Code Block - CRT Monitor Style */
    [data-testid="stCodeBlock"] {
        background: #050505 !important;
        border: 1px solid rgba(0, 255, 65, 0.3) !important;
        border-radius: 5px !important;
    }
    
    [data-testid="stCodeBlock"] pre {
        background: #050505 !important;
        color: #00ff41 !important;
        text-shadow: 0 0 5px rgba(0, 255, 65, 0.8) !important;
        font-family: 'Monaco', 'Courier New', monospace !important;
    }
    
    /* Custom Status Pill Styles */
    .status-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-family: 'Monaco', monospace;
    }
    
    .status-pill.critical {
        background: rgba(255, 0, 0, 0.2);
        color: #ff4444;
        border: 1px solid rgba(255, 0, 0, 0.5);
        animation: pulse-critical 2s ease-in-out infinite;
    }
    
    .status-pill.stressed {
        background: rgba(255, 200, 0, 0.2);
        color: #ffcc00;
        border: 1px solid rgba(255, 200, 0, 0.5);
    }
    
    .status-pill.healthy {
        background: rgba(0, 255, 65, 0.2);
        color: #00ff41;
        border: 1px solid rgba(0, 255, 65, 0.5);
    }
    
    @keyframes pulse-critical {
        0%, 100% { opacity: 1; box-shadow: 0 0 5px rgba(255, 0, 0, 0.5); }
        50% { opacity: 0.7; box-shadow: 0 0 15px rgba(255, 0, 0, 0.8); }
    }
    
    /* Custom Loading Pulse Animation */
    @keyframes pulse-loading {
        0%, 100% { opacity: 0.4; }
        50% { opacity: 1; }
    }
    
    .pulse-loading {
        animation: pulse-loading 1.5s ease-in-out infinite;
    }
    
    /* File Uploader Styling */
    [data-testid="stFileUploader"] {
        background: rgba(0, 0, 0, 0.3) !important;
        border: 1px dashed rgba(0, 255, 65, 0.3) !important;
        border-radius: 8px !important;
        padding: 20px !important;
    }
    
    /* Info Boxes Glassmorphism */
    .info-box {
        background: rgba(0, 255, 65, 0.1) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(0, 255, 65, 0.3) !important;
        border-radius: 10px !important;
        padding: 15px !important;
        margin-bottom: 15px !important;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        [data-testid="stMetric"] {
            padding: 15px !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. THE INTELLIGENCE ENGINE ---

def _fetch_weather_api(lat_float, lon_float, api_key):
    """Internal function that makes the actual API call (cached)"""
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat_float}&lon={lon_float}&appid={api_key}&units=metric"
    response = requests.get(url, timeout=5)
    if response.status_code == 200:
        data = response.json()
        return {"temp": data['main']['temp'], "humidity": data['main']['humidity'], "city": data['name']}
    return None

@st.cache_data(ttl=600)
def fetch_live_weather_cached(lat_float, lon_float, api_key):
    """Cached wrapper for weather API calls"""
    return _fetch_weather_api(lat_float, lon_float, api_key)

def fetch_live_weather(lat, lon, api_key):
    """Fetches real-time data from OpenWeatherMap with detailed error handling"""
    # Validate inputs first (not cached)
    api_key = api_key.strip() if api_key else ""
    if not api_key:
        return None, "API key is required"
    
    try:
        lat_float = float(lat)
        lon_float = float(lon)
        
        # Validate coordinate ranges
        if not (-90 <= lat_float <= 90) or not (-180 <= lon_float <= 180):
            return None, "Invalid coordinates. Latitude must be -90 to 90, Longitude must be -180 to 180."
    except (ValueError, TypeError):
        return None, "Invalid latitude/longitude coordinates. Please enter numeric values."
    
    try:
        # First try to use cached function for successful calls
        weather_data = fetch_live_weather_cached(lat_float, lon_float, api_key)
        if weather_data:
            return weather_data, None
        
        # If cached function returns None, make a fresh call to get error details
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat_float}&lon={lon_float}&appid={api_key}&units=metric"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return {"temp": data['main']['temp'], "humidity": data['main']['humidity'], "city": data['name']}, None
        elif response.status_code == 401:
            error_data = response.json() if response.text else {}
            error_msg = error_data.get('message', 'Invalid API key')
            return None, f"Invalid API key: {error_msg}. Get a free key at https://openweathermap.org/api"
        elif response.status_code == 400:
            return None, "Invalid coordinates. Please check latitude/longitude values."
        elif response.status_code == 429:
            return None, "API rate limit exceeded. Please try again later."
        else:
            try:
                error_data = response.json()
                error_msg = error_data.get('message', f'Error {response.status_code}')
            except:
                error_msg = f'Error {response.status_code}'
            return None, f"API error: {error_msg}"
            
    except requests.exceptions.Timeout:
        return None, "Request timed out. Please check your internet connection."
    except requests.exceptions.ConnectionError:
        return None, "Connection error. Please check your internet connection."
    except requests.exceptions.RequestException as e:
        return None, f"Network error: {str(e)}"
    except Exception as e:
        return None, f"Unexpected error: {str(e)}"

# Crop Parameters Dictionary (Modular design for easy expansion)
CROP_PARAMETERS = {
    "Rice": {"m_opt": 80, "t_min": 10, "t_opt": 32, "t_max": 38},
    "Wheat": {"m_opt": 50, "t_min": 5, "t_opt": 18, "t_max": 30},
    "Tomato": {"m_opt": 60, "t_min": 10, "t_opt": 25, "t_max": 31},
    "Corn": {"m_opt": 55, "t_min": 10, "t_opt": 28, "t_max": 35},
    "Soybean": {"m_opt": 50, "t_min": 10, "t_opt": 25, "t_max": 32},
    "Potato": {"m_opt": 70, "t_min": 5, "t_opt": 20, "t_max": 26}
}

def neural_fusion_engine(m, t, h, light, crop):
    """
    Calculates plant health based on crop-specific biology with enhanced stress logic.
    Returns: (health_score, vpd, advice, status_tag, alerts)
    """
    # Get crop parameters from dictionary (default to Tomato if crop not found)
    params = CROP_PARAMETERS.get(crop, CROP_PARAMETERS["Tomato"])
    m_opt = params["m_opt"]
    t_min = params["t_min"]
    t_opt = params["t_opt"]
    t_max = params["t_max"]
    
    # Tetens Equation for Saturation Vapor Pressure (SVP)
    # SVP = 0.61078 * exp((17.27 * T) / (T + 237.3))
    svp = 0.61078 * np.exp((17.27 * t) / (t + 237.3))  # in kPa
    avp = svp * (h / 100.0)  # Actual Vapor Pressure
    vpd = svp - avp  # Vapor Pressure Deficit
    
    # Moisture Score
    m_score = 1.0 - (abs(m - m_opt) / 100)
    
    # Temperature Score with Cold Stress Penalty
    if t < t_min:
        # Cold Stress: severe penalty for temperatures below minimum
        cold_stress_penalty = min(0.5, (t_min - t) / 10.0)
        t_score = max(0.1, 1.0 - cold_stress_penalty - (abs(t - t_opt) / 50))
        cold_stress_active = True
    elif t > t_max:
        # Heat Stress: critical condition
        t_score = 0.1
        cold_stress_active = False
    else:
        # Optimal range
        t_score = 1.0 - (abs(t - t_opt) / 50)
        cold_stress_active = False
    
    # Light Score
    light_score = light / 1200.0 if light <= 1200 else 1.0
    
    # Calculate Health Score
    health_score = (m_score * 0.4) + (t_score * 0.4) + (light_score * 0.2)
    health_score = max(0.0, min(1.0, health_score))  # Clamp between 0 and 1
    
    # Generate Alerts and Advice
    alerts = []
    
    # Temperature Alerts
    if t >= t_max:
        alerts.append(f"[ALERT] {crop} thermal death point approaching at {t_max}°C (Current: {t}°C)")
        advice = f"🔴 DANGER: {crop} is beyond thermal death point ({t_max}°C). Immediate intervention required."
        status_tag = "Critical"
    elif t < t_min:
        alerts.append(f"[ALERT] {crop} experiencing cold stress below minimum temp {t_min}°C (Current: {t}°C)")
        advice = f"🔴 DANGER: {crop} is experiencing cold stress below {t_min}°C. Frost protection needed."
        status_tag = "Critical"
    elif health_score < 0.4:
        advice = f"🔴 DANGER: {crop} is currently beyond its biological limits."
        status_tag = "Critical"
    elif health_score < 0.7:
        advice = f"🟡 WARNING: {crop} metabolic rate is declining."
        status_tag = "Stressed"
    else:
        advice = f"🟢 OPTIMAL: {crop} metabolic efficiency is peak."
        status_tag = "Healthy"
    
    # Moisture Threshold Warning
    moisture_threshold = m_opt * 0.3  # 30% of optimal moisture
    if m < moisture_threshold:
        alerts.append(f"[ALERT] Severe Dehydration: {crop} soil moisture ({m}%) below critical threshold ({moisture_threshold:.1f}%)")
    
    return health_score, vpd, advice, status_tag, alerts

def create_report(crop, h_score, vpd, m, t, h):
    """Creates a PDF audit report with field data"""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_fill_color(11, 15, 25)
    pdf.rect(0, 0, 210, 50, 'F')
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", 'B', 22)
    pdf.cell(190, 25, "AGRISENSE-SIM: DIGITAL TWIN AUDIT", ln=True, align='C')
    pdf.set_text_color(0, 0, 0)
    pdf.ln(35)
    pdf.multi_cell(0, 10, txt=f"Crop: {crop}\nHealth Index: {h_score:.2f}\nVPD: {vpd:.2f} kPa\nMoisture: {m}%\nTemp: {t}°C")
    
    # fpdf2's output(dest='S') returns bytearray - convert to bytes for Streamlit
    pdf_output = pdf.output(dest='S')
    
    # Convert bytearray to bytes (Streamlit download_button requires bytes, not bytearray)
    if isinstance(pdf_output, bytearray):
        return bytes(pdf_output)
    elif isinstance(pdf_output, str):
        return pdf_output.encode('latin-1', errors='replace')
    else:
        return pdf_output  # Already bytes

# --- 3. COMMAND CENTER (The Original Sliders) ---

with st.sidebar:
    st.markdown("## 🛰️ MISSION CONTROL")
    
    # Satellite Configuration Section
    with st.expander("📡 SATELLITE CONFIG", expanded=True):
        crop_name = st.selectbox("Bio-Target Species", ["Rice", "Wheat", "Tomato", "Corn", "Soybean", "Potato"])
        
        # Live Feed Toggle
        live_feed_enabled = st.toggle("Live Feed", value=False, help="Enable to fetch live weather data")
        
        # Conditional styling for disabled fields
        if not live_feed_enabled:
            st.markdown("""
                <style>
                input[aria-label="OpenWeather API Key"], 
                input[aria-label="Latitude"], 
                input[aria-label="Longitude"] {
                    opacity: 0.5 !important;
                    pointer-events: none !important;
                }
                </style>
            """, unsafe_allow_html=True)
        
        api_key = st.text_input("OpenWeather API Key", type="password", disabled=not live_feed_enabled,
                                help="Get a free API key at https://openweathermap.org/api (sign up is free)")
        
        st.write("### 🌍 Field Location")
        lat = st.text_input("Latitude", "28.6139", disabled=not live_feed_enabled)
        lon = st.text_input("Longitude", "77.2090", disabled=not live_feed_enabled)
    
    # Bio-Sim Parameters Section
    with st.expander("🧪 BIO-SIM PARAMETERS", expanded=True):
        st.write("### 🌡️ Environment Sim")
        m_val = st.slider("Soil Volumetric Moisture %", 0, 100, 48)
        t_val = st.slider("Air Temperature °C", 0, 60, 28)
        h_val = st.slider("Relative Humidity %", 0, 100, 60)
        l_val = st.slider("Solar Radiation (W/m²)", 0, 1200, 650)

    # API Integration Logic
    weather_data = None
    error_message = None
    if live_feed_enabled:
        api_key_clean = api_key.strip() if api_key else ""
        if api_key_clean:
            result = fetch_live_weather(lat, lon, api_key_clean)
            if isinstance(result, tuple) and len(result) == 2:
                weather_data, error_message = result
            else:
                # Backward compatibility
                weather_data = result if result else None
            
            if weather_data:
                st.success(f"✅ Connected to Live Feed: {weather_data['city']}")
                final_temp, final_humid = weather_data['temp'], weather_data['humidity']
            else:
                if error_message:
                    st.warning(f"⚠️ Live feed unavailable: {error_message}")
                else:
                    st.warning("⚠️ Live feed unavailable. Using sliders.")
                final_temp, final_humid = t_val, h_val
        else:
            st.info("ℹ️ Live Feed is enabled but API key is missing. Get a free API key at https://openweathermap.org/api")
            final_temp, final_humid = t_val, h_val
    else:
        # Fallback to Original Sliders if Live Feed is disabled
        final_temp, final_humid = t_val, h_val

# --- 4. PROCESSING & REACTIVE GRAPH ---

h_score, vpd_val, advice, status_tag, alerts = neural_fusion_engine(m_val, final_temp, final_humid, l_val, crop_name)

# Dynamic Slope for Graph - decay_rate based on plant size (moisture requirements)
# Larger plants (higher moisture requirements) deplete soil faster
moisture_requirement_factor = {
    "Rice": 0.8, "Wheat": 0.4, "Tomato": 0.6, 
    "Corn": 0.7, "Soybean": 0.5, "Potato": 0.65
}
base_decay = moisture_requirement_factor.get(crop_name, 0.5)
decay_rate = max(0.1, base_decay * (0.3 + (final_temp / 30) * 0.7) - (final_humid / 100) * 0.15)

# --- 5. DASHBOARD LAYOUT ---

st.title("🚜 AgriSense-Sim | Digital Twin Hub")

# Custom Status Pill Function
def create_status_pill(status):
    """Creates a custom status pill with pulse animation for critical states"""
    status_lower = status.lower()
    if status_lower == "critical":
        return f'<span class="status-pill critical">{status}</span>'
    elif status_lower == "stressed":
        return f'<span class="status-pill stressed">{status}</span>'
    else:
        return f'<span class="status-pill healthy">{status}</span>'

m1, m2, m3, m4 = st.columns(4)
m1.metric("Health Index", f"{h_score:.2f}")
m2.metric("VPD Stress", f"{vpd_val:.2f} kPa")
m3.metric("System Risk", f"{int((1-h_score)*100)}%")
m3.markdown(f'<div style="margin-top: -10px;">{create_status_pill(status_tag)}</div>', unsafe_allow_html=True)
m4.metric("Ambient Temp", f"{final_temp}°C")
temp_source_pill = "🌐 LIVE" if weather_data else "🎛️ SIM"
m4.markdown(f'<div style="margin-top: -10px;"><span class="status-pill {"healthy" if weather_data else "stressed"}">{temp_source_pill}</span></div>', unsafe_allow_html=True)



tab_vis, tab_forecast, tab_terminal = st.tabs(["👁️ SCAN", "📊 ANALYTICS", "💻 TERMINAL"])

with tab_vis:
    up = st.file_uploader("Upload Image", type=['jpg', 'png'])
    if up:
        # Custom loading animation
        with st.spinner("🔍 Processing image data..."):
            time.sleep(0.3)  # Simulate processing
            img = Image.open(up)
            raw = np.array(img)
            gray = cv2.cvtColor(raw, cv2.COLOR_RGB2GRAY)
            diag = cv2.applyColorMap(cv2.equalizeHist(255 - gray), cv2.COLORMAP_PLASMA)
        
        c1, c2 = st.columns(2)
        c1.image(img, caption="True Color", use_column_width=True)
        c2.image(diag, caption="Thermal Stress", use_column_width=True)
        
        # Histogram showing pixel intensity distribution (stress levels)
        st.subheader("Thermal Stress Distribution")
        stress_values = gray.flatten()  # Pixel intensities represent stress levels
        
        # Create histogram with glow effect using multiple layers
        hist_fig = go.Figure()
        # Glow layers (back to front)
        for i in range(3, 0, -1):
            opacity = 0.1 + (i * 0.1)
            width = 2 + (i * 2)
            hist_fig.add_trace(go.Histogram(
                x=stress_values,
                nbinsx=50,
                marker=dict(color='#00ff41', line=dict(width=width, color='#00ff41')),
                opacity=opacity,
                showlegend=False
            ))
        # Main histogram
        hist_fig.add_trace(go.Histogram(
            x=stress_values,
            nbinsx=50,
            marker=dict(color='#00ff41', line=dict(width=2, color='#00ff41')),
            opacity=0.8
        ))
        
        hist_fig.update_layout(
            title="Pixel Intensity Distribution (Stress Levels)",
            xaxis_title="Stress Intensity (0=Low, 255=High)",
            yaxis_title="Pixel Count",
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#ffffff'),
            showlegend=False
        )
        st.plotly_chart(hist_fig, use_container_width=True)

with tab_forecast:
    st.subheader("24-Hour Environmental Projection")
    times = [datetime.now() + timedelta(hours=i) for i in range(24)]
    moisture_pred = [max(0, m_val - (i * decay_rate)) for i in range(24)]
    
    # Calculate Time to Criticality (when moisture hits wilting point of 15%)
    wilting_point = 15.0
    time_to_criticality = None
    for i, moisture in enumerate(moisture_pred):
        if moisture <= wilting_point:
            time_to_criticality = i
            break
    
    # Create chart with neon glow effect using multiple line layers
    fig = go.Figure()
    # Glow layers (back to front)
    for i in range(4, 0, -1):
        opacity = 0.15 + (i * 0.1)
        width = 5 + (i * 3)
        fig.add_trace(go.Scatter(
            x=times,
            y=moisture_pred,
            mode='lines',
            line=dict(color='#00ff41', width=width),
            opacity=opacity,
            showlegend=False,
            hoverinfo='skip'
        ))
    # Main line
    line_color = '#ff4444' if time_to_criticality and time_to_criticality < 12 else '#00ff41'
    fig.add_trace(go.Scatter(
        x=times,
        y=moisture_pred,
        mode='lines+markers',
        line=dict(color=line_color, width=3),
        marker=dict(size=6, color=line_color, line=dict(width=1, color=line_color)),
        name='Moisture Projection'
    ))
    
    # Add wilting point reference line
    fig.add_hline(y=wilting_point, line_dash="dash", line_color="red", 
                  annotation_text=f"Wilting Point ({wilting_point}%)",
                  annotation_position="right")
    
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#ffffff'),
        xaxis=dict(gridcolor='rgba(0, 255, 65, 0.1)'),
        yaxis=dict(gridcolor='rgba(0, 255, 65, 0.1)')
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Display Time to Criticality
    if time_to_criticality is not None:
        st.warning(f"⚠️ **Time to Criticality**: {time_to_criticality} hours until soil moisture reaches wilting point (15%)")
    else:
        st.success(f"✅ Moisture levels remain above wilting point (15%) for the next 24 hours")
    
    # Geospatial Section
    st.divider()
    st.subheader("🌍 Geospatial Field Analysis")
    
    # Info Box with Actual Temperature and Location
    try:
        lat_float = float(lat) if lat else 28.6139
        lon_float = float(lon) if lon else 77.2090
        
        # Determine location name
        if weather_data and 'city' in weather_data:
            location_name = weather_data['city']
            location_display = f"{location_name} ({lat_float:.4f}, {lon_float:.4f})"
        else:
            location_display = f"Lat: {lat_float:.4f}, Lon: {lon_float:.4f}"
        
        # Display info box with actual temperature and location (Glassmorphism)
        info_col1, info_col2, info_col3 = st.columns(3)
        with info_col1:
            st.markdown("""
                <div class="info-box">
                    <h4 style="color: #00ff41; margin: 0; font-family: 'Monaco', monospace; text-shadow: 0 0 5px rgba(0, 255, 65, 0.5);">📍 Location</h4>
                    <p style="color: #ffffff; margin: 5px 0 0 0;">{}</p>
                </div>
            """.format(location_display), unsafe_allow_html=True)
        
        with info_col2:
            st.markdown("""
                <div class="info-box">
                    <h4 style="color: #00ff41; margin: 0; font-family: 'Monaco', monospace; text-shadow: 0 0 5px rgba(0, 255, 65, 0.5);">🌡️ Actual Temp</h4>
                    <p style="color: #ffffff; margin: 5px 0 0 0;">{}°C</p>
                </div>
            """.format(final_temp), unsafe_allow_html=True)
        
        with info_col3:
            temp_source = "🌐 LIVE" if weather_data else "🎛️ SIMULATED"
            st.markdown("""
                <div class="info-box">
                    <h4 style="color: #00ff41; margin: 0; font-family: 'Monaco', monospace; text-shadow: 0 0 5px rgba(0, 255, 65, 0.5);">📡 Data Source</h4>
                    <p style="color: #ffffff; margin: 5px 0 0 0;">{}</p>
                </div>
            """.format(temp_source), unsafe_allow_html=True)
        
        # Map visualization
        field_data = pd.DataFrame({
            'lat': [lat_float],
            'lon': [lon_float]
        })
        st.map(field_data, zoom=13, use_container_width=True)
        st.caption(f"📍 Field Coordinates: Latitude {lat_float:.4f}, Longitude {lon_float:.4f}")
        
    except ValueError:
        st.warning("Please enter valid Latitude and Longitude coordinates to view geospatial map.")

with tab_terminal:
    # Get crop parameters for biological limits display
    crop_params = CROP_PARAMETERS.get(crop_name, CROP_PARAMETERS["Tomato"])
    
    # Build terminal content with alerts
    terminal_content = f"""[LOG] Target: {crop_name}
[LOG] Temp Source: {'LIVE' if weather_data else 'SLIDER'}
[LOG] Result: {advice}
[LOG] Health Index: {h_score:.2f}
[LOG] VPD: {vpd_val:.2f} kPa
[LOG] Status: {status_tag}
[LOG] Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
[LOG] --- BIOLOGICAL PARAMETERS ---
[LOG] Opt Temp: {crop_params['t_opt']}°C | Max: {crop_params['t_max']}°C | Min: {crop_params['t_min']}°C
[LOG] Opt Moisture: {crop_params['m_opt']}%
[LOG] Current Temp: {final_temp}°C | Current Moisture: {m_val}%"""
    
    # Add alerts if present
    if alerts:
        terminal_content += "\n[LOG] --- ALERTS ---"
        for alert in alerts:
            terminal_content += f"\n{alert}"
    
    # Check for biological limit proximity
    if final_temp >= crop_params['t_max'] - 2:
        terminal_content += f"\n[ALERT] {crop_name} thermal death point approaching at {crop_params['t_max']}°C"
    if final_temp <= crop_params['t_min'] + 2:
        terminal_content += f"\n[ALERT] {crop_name} cold stress threshold approaching at {crop_params['t_min']}°C"
    
    st.markdown("""
        <div style="background: #050505; border: 2px solid rgba(0, 255, 65, 0.3); 
                    border-radius: 5px; padding: 15px; font-family: 'Monaco', monospace;
                    box-shadow: inset 0 0 20px rgba(0, 255, 65, 0.1);">
    """, unsafe_allow_html=True)
    st.code(terminal_content, language=None)
    st.markdown("</div>", unsafe_allow_html=True)
    
    if st.button("🚀 EXECUTE SYSTEM AUDIT"):
        with st.status("🔗 Neural Link Establishing...", expanded=True) as status:
            st.write("Connecting to Digital Twin Core...")
            time.sleep(0.5)
            st.write("Analyzing biological parameters...")
            time.sleep(0.5)
            st.write("Fusing sensor data streams...")
            time.sleep(0.5)
            st.write("Generating audit report...")
            time.sleep(0.5)
            pdf_report = create_report(crop_name, h_score, vpd_val, m_val, final_temp, final_humid)
            status.update(label="✅ Neural Link Established", state="complete")
        st.download_button("📥 DOWNLOAD AUDIT REPORT", data=pdf_report, file_name="Field_Audit.pdf")
        st.balloons()

st.divider()
if status_tag == "Critical": st.error(advice)
elif status_tag == "Stressed": st.warning(advice)
else: st.success(advice)
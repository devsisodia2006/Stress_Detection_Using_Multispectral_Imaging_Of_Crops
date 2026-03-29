import streamlit as st
import pandas as pd
import numpy as np
import cv2
from PIL import Image
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time

from config import CROP_PARAMETERS, MOISTURE_REQUIREMENT_FACTOR, WILTING_POINT
from engine import fetch_live_weather, neural_fusion_engine, create_report
from ui_styles import apply_custom_styles

def create_status_pill(status):
    status_lower = status.lower()
    if status_lower == "critical": return f'<span class="status-pill critical">{status}</span>'
    elif status_lower == "stressed": return f'<span class="status-pill stressed">{status}</span>'
    return f'<span class="status-pill healthy">{status}</span>'

# UI SETUP
st.set_page_config(page_title="AgriSense-Sim | Digital Twin", layout="wide", page_icon="🛰️")
apply_custom_styles()

with st.sidebar:
    st.markdown("## 🛰️ MISSION CONTROL")
    with st.expander("📡 SATELLITE CONFIG", expanded=True):
        crop_name = st.selectbox("Bio-Target Species", list(CROP_PARAMETERS.keys()))
        live_feed_enabled = st.toggle("Live Feed", value=False)
        api_key = st.text_input("OpenWeather API Key", type="password", disabled=not live_feed_enabled)
        st.write("### 🌍 Field Location")
        lat = st.text_input("Latitude", "28.6139", disabled=not live_feed_enabled)
        lon = st.text_input("Longitude", "77.2090", disabled=not live_feed_enabled)
    
    with st.expander("🧪 BIO-SIM PARAMETERS", expanded=True):
        m_val = st.slider("Soil Moisture %", 0, 100, 48)
        t_val = st.slider("Air Temperature °C", 0, 60, 28)
        h_val = st.slider("Relative Humidity %", 0, 100, 60)
        l_val = st.slider("Solar Radiation (W/m²)", 0, 1200, 650)

# DATA FETCH
weather_data, error_message = None, None
if live_feed_enabled and api_key.strip():
    result = fetch_live_weather(lat, lon, api_key)
    if result[0]:
        weather_data = result[0]
        final_temp, final_humid = weather_data['temp'], weather_data['humidity']
        st.sidebar.success(f"Connected: {weather_data['city']}")
    else:
        st.sidebar.warning(f"Error: {result[1]}")
        final_temp, final_humid = t_val, h_val
else:
    final_temp, final_humid = t_val, h_val

# ENGINE
h_score, vpd_val, advice, status_tag, alerts = neural_fusion_engine(m_val, final_temp, final_humid, l_val, crop_name)
decay_rate = max(0.1, MOISTURE_REQUIREMENT_FACTOR.get(crop_name, 0.5) * (0.3 + (final_temp / 30) * 0.7) - (final_humid / 100) * 0.15)

# DASHBOARD LOGIC
st.title("🚜 AgriSense-Sim | Digital Twin Hub")

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Health Index", f"{h_score:.2f}")
m2.metric("VPD Stress", f"{vpd_val:.2f} kPa")
m3.metric("System Risk", f"{int((1-h_score)*100)}%")
m3.markdown(f'<div style="margin-top: -10px;">{create_status_pill(status_tag)}</div>', unsafe_allow_html=True)
m4.metric("Ambient Temp", f"{final_temp}°C", delta="LIVE" if weather_data else "SIM")
m5.metric("💧 Humidity", f"{final_humid}%", delta="LIVE" if weather_data else "SIM")

tab_vis, tab_forecast, tab_terminal = st.tabs(["👁️ SCAN", "📊 ANALYTICS", "💻 TERMINAL"])

with tab_vis:
    up = st.file_uploader("Upload Image", type=['jpg', 'png'])
    if up:
        with st.spinner("Processing image..."):
            time.sleep(0.3)
            img = Image.open(up)
            raw = np.array(img)
            gray = cv2.cvtColor(raw, cv2.COLOR_RGB2GRAY)
            diag = cv2.applyColorMap(cv2.equalizeHist(255 - gray), cv2.COLORMAP_PLASMA)
        
        c1, c2 = st.columns(2)
        c1.image(img, caption="True Color", use_column_width=True)
        c2.image(diag, caption="Thermal Stress", use_column_width=True)
        
        st.subheader("Thermal Stress Distribution")
        stress_values = gray.flatten()
        hist_fig = go.Figure()
        hist_fig.add_trace(go.Histogram(x=stress_values, nbinsx=50, marker=dict(color='#00ff41', line=dict(width=2, color='#00ff41')), opacity=0.8))
        hist_fig.update_layout(title="Stress Levels", xaxis_title="Intensity", yaxis_title="Count", template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(hist_fig, use_container_width=True)

with tab_forecast:
    st.subheader("24-Hour Environmental Projection")
    times = [datetime.now() + timedelta(hours=i) for i in range(24)]
    moisture_pred = [max(0, m_val - (i * decay_rate)) for i in range(24)]
    
    time_to_criticality = next((i for i, m in enumerate(moisture_pred) if m <= WILTING_POINT), None)
    
    fig = go.Figure()
    line_color = '#ff4444' if time_to_criticality and time_to_criticality < 12 else '#00ff41'
    fig.add_trace(go.Scatter(x=times, y=moisture_pred, mode='lines+markers', line=dict(color=line_color, width=3), name='Moisture Projection'))
    fig.add_hline(y=WILTING_POINT, line_dash="dash", line_color="red", annotation_text=f"Wilting ({WILTING_POINT}%)")
    fig.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig, use_container_width=True)
    
    if time_to_criticality: st.warning(f"⚠️ **Time to Criticality**: {time_to_criticality} hours.")
    else: st.success("✅ Moisture safe for 24 hours.")
    
    st.divider()
    st.subheader("🌍 Geospatial Field Analysis")
    try:
        lat_f, lon_f = float(lat), float(lon)
        field_data = pd.DataFrame({'lat': [lat_f], 'lon': [lon_f]})
        st.map(field_data, zoom=13, use_container_width=True)
    except: st.warning("Invalid coords.")

with tab_terminal:
    crop_params = CROP_PARAMETERS[crop_name]
    terminal_content = f"""[LOG] Target: {crop_name}
[LOG] Result: {advice}
[LOG] Index: {h_score:.2f} | VPD: {vpd_val:.2f} kPa
[LOG] Status: {status_tag}"""
    if alerts: terminal_content += "\n[LOG] ALERTS\n" + "\n".join(alerts)
    
    st.markdown(f"<div style='background: #050505; border: 2px solid #00ff41; padding: 15px;'><pre style='color: #00ff41;'>{terminal_content}</pre></div>", unsafe_allow_html=True)
    
    if st.button("🚀 EXECUTE SYSTEM AUDIT"):
        with st.status("🔗 Establishing...", expanded=True) as status:
            time.sleep(1)
            pdf_report = create_report(crop_name, h_score, vpd_val, m_val, final_temp, final_humid)
            status.update(label="✅ Ready", state="complete")
        st.download_button("📥 DOWNLOAD AUDIT REPORT", data=pdf_report, file_name="Report.pdf")

st.divider()
if status_tag == "Critical": st.error(advice)
elif status_tag == "Stressed": st.warning(advice)
else: st.success(advice)
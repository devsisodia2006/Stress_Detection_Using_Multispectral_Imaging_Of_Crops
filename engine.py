import numpy as np
import requests
import streamlit as st
from fpdf import FPDF
from config import CROP_PARAMETERS

def _fetch_weather_api(lat_float, lon_float, api_key):
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat_float}&lon={lon_float}&appid={api_key}&units=metric"
    response = requests.get(url, timeout=5)
    if response.status_code == 200:
        data = response.json()
        return {"temp": data['main']['temp'], "humidity": data['main']['humidity'], "city": data['name']}
    return None

@st.cache_data(ttl=600)
def fetch_live_weather_cached(lat_float, lon_float, api_key):
    return _fetch_weather_api(lat_float, lon_float, api_key)

def fetch_live_weather(lat, lon, api_key):
    api_key = api_key.strip() if api_key else ""
    if not api_key: return None, "API key is required"
    try:
        lat_float, lon_float = float(lat), float(lon)
        if not (-90 <= lat_float <= 90) or not (-180 <= lon_float <= 180):
            return None, "Invalid coordinates"
    except (ValueError, TypeError): return None, "Invalid format"
    try:
        weather_data = fetch_live_weather_cached(lat_float, lon_float, api_key)
        if weather_data: return weather_data, None
        return None, "API unavailable/rate limit"
    except Exception as e:
        return None, f"Error: {e}"

def neural_fusion_engine(m, t, h, light, crop):
    params = CROP_PARAMETERS.get(crop, CROP_PARAMETERS["Tomato"])
    m_opt, t_min, t_opt, t_max = params["m_opt"], params["t_min"], params["t_opt"], params["t_max"]
    svp = 0.61078 * np.exp((17.27 * t) / (t + 237.3))
    avp = svp * (h / 100.0)
    vpd = svp - avp
    m_score = 1.0 - (abs(m - m_opt) / 100)

    if t < t_min:
        cold_stress_penalty = min(0.5, (t_min - t) / 10.0)
        t_score = max(0.1, 1.0 - cold_stress_penalty - (abs(t - t_opt) / 50))
    elif t > t_max:
        t_score = 0.1
    else:
        t_score = 1.0 - (abs(t - t_opt) / 50)
        
    light_score = light / 1200.0 if light <= 1200 else 1.0
    health_score = max(0.0, min(1.0, (m_score * 0.4) + (t_score * 0.4) + (light_score * 0.2)))

    alerts = []
    if t >= t_max:
        alerts.append(f"[ALERT] {crop} thermal death point approaching at {t_max}°C")
        advice, status_tag = f"🔴 DANGER: Beyond thermal death point ({t_max}°C).", "Critical"
    elif t < t_min:
        alerts.append(f"[ALERT] {crop} experiencing cold stress below {t_min}°C")
        advice, status_tag = f"🔴 DANGER: Cold stress below {t_min}°C.", "Critical"
    elif health_score < 0.4:
        advice, status_tag = f"🔴 DANGER: {crop} is currently beyond its biological limits.", "Critical"
    elif health_score < 0.7:
        advice, status_tag = f"🟡 WARNING: {crop} metabolic rate is declining.", "Stressed"
    else:
        advice, status_tag = f"🟢 OPTIMAL: {crop} metabolic efficiency is peak.", "Healthy"

    moisture_threshold = m_opt * 0.3
    if m < moisture_threshold:
        alerts.append(f"[ALERT] Severe Dehydration: Soil moisture ({m}%) below critical threshold")
        
    return health_score, vpd, advice, status_tag, alerts

def create_report(crop, h_score, vpd, m, t, h):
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
    pdf_output = pdf.output(dest='S')
    if isinstance(pdf_output, bytearray): return bytes(pdf_output)
    elif isinstance(pdf_output, str): return pdf_output.encode('latin-1', errors='replace')
    else: return pdf_output

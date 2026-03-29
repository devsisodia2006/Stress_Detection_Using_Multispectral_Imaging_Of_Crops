# AgriSense-Sim | Digital Twin

AgriSense-Sim is a mission control dashboard for agricultural monitoring.
It analyzes environmental factors (temperature, humidity, moisture, sunlight) to predict plant health (Health Index) and stress (VPD). The application supports both real-time live data feeds via OpenWeather API and simulation modes using manual sliders.

## Features
- **Thermal Stress Analysis:** Upload images of crops to view thermal stress maps and histograms.
- **24-Hour Projections:** Predictive models that calculate time-to-criticality for wilting points.
- **Geospatial Field Analysis:** Plotting field context based on coordinates.
- **System Audit Report:** Generate downloadable PDF audit reports containing vital analytics.

## Tech Stack
- Python
- Streamlit
- OpenCV / Pillow (Image processing)
- Plotly (Interactive visualizations)
- FPDF (PDF Generation)
- OpenWeather API (Live data)

## Getting Started

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
streamlit run app.py
```

## Setup API
To use live feeds, supply an OpenWeather API key inside the dashboard sidebar. You can get one for free at `https://openweathermap.org/api`.

# 🛰️ AgriSense-Sim | Digital Twin

**AgriSense-Sim** is an advanced, cyberpunk-themed agricultural dashboard designed to serve as a "Mission Control" or Digital Twin for your crops. It bridges the gap between raw environmental data and actionable biological insights using simulation modeling and real-time API integrations.

By tracking critical environmental variables—such as Air Temperature, Soil Moisture, Relative Humidity, and Solar Radiation—AgriSense-Sim computes a unified **Health Index** and calculates the **Vapor Pressure Deficit (VPD)** to determine real-time crop stress levels.

![AgriSense-Sim Background](https://img.shields.io/badge/Status-Active-brightgreen) ![Tech Stack](https://img.shields.io/badge/Tech-Python_|_Streamlit-blue)

---

## 🌟 Core Features

### 1. 🎛️ Dual-Mode Intelligence Engine
*   **Simulation Mode:** Allows users to manually adjust environmental sliders (Moisture, Temp, Humidity, Solar Radiation) to run "what-if" predictive scenarios offline.
*   **Live Feed Mode:** Connects to the **OpenWeatherMap API** to fetch real-time atmospheric data exactly at your field's geospatial coordinates.

### 2. 🧬 Biological Parameter Tracking
The system features customized crop logic for **Rice, Wheat, Tomato, Corn, Soybean,** and **Potato**. It automatically tracks:
*   Optimal moisture requirements.
*   Thermal death points ($T_{max}$) and cold stress baselines ($T_{min}$).
*   Current metabolic warnings (Healthy, Stressed, Critical).

### 3. 👁️ Multispectral / Thermal Scan Simulation
Using OpenCV, the application dynamically processes standard true-color images (e.g., from drones or phones) to generate proxy "Thermal Stress" visualizations, outputting a side-by-side comparison along with a pixel-intensity stress histogram plotted via Plotly.

### 4. 📈 24-Hour Environmental Projection
The app mathematically models the next 24 hours of soil moisture decay based on current heat and humidity. It precisely estimates the **Time-to-Criticality** (how many hours until the soil hits the 15% absolute wilting point).

### 5. 📂 System Audit Export
At the push of a button, the neural link establishes a finalized state and exports a complete, downloadable **PDF Field Audit Report** detailing the current stats of the Digital Twin.

---

## 🏗️ Project Architecture

To ensure high performance and maintainability, the project is structured systematically:

```text
├── app.py             # Main Streamlit dashboard and UI rendering logic
├── engine.py          # Core logic: Neural fusion calculations, PDF generation, API calls
├── config.py          # Biological limits, constants, and crop reference data
├── ui_styles.py       # Custom Cyberpunk & Glassmorphism CSS injection
├── requirements.txt   # Python package dependencies
└── README.md          # Project documentation
```

---

## 🚀 Installation & Setup

**1. Clone the repository:**
```bash
git clone https://github.com/devsisodia2006/Stress_Detection_Using_Multispectral_Imaging_Of_Crops.git
cd Stress_Detection_Using_Multispectral_Imaging_Of_Crops
```

**2. Install all required dependencies:**
```bash
pip install -r requirements.txt
```

**3. Launch the Digital Twin Dashboard:**
```bash
streamlit run app.py
```

---

## 🔑 Setting Up Live Weather Data
If you wish to use the **Live Feed** feature to pull accurate data based on your latitude and longitude inputs:
1. Go to [OpenWeatherMap](https://openweathermap.org/api).
2. Create a free account and generate an API key.
3. Paste that API key into the locked "OpenWeather API Key" input box located inside the Mission Control sidebar interface.

---

## 🛠️ Tech Stack & Dependencies

*   **Front-end & Deployment:** Streamlit
*   **Data Mathematics:** Pandas, NumPy
*   **Computer Vision Algorithms:** OpenCV (`opencv-python`), Pillow (PIL)
*   **Charting & Graphs:** Plotly (`plotly.graph_objects`)
*   **Dynamic Documents:** FPDF (`fpdf2`)
*   **Network Intelligence:** Requests, BeautifulSoup4

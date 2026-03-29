import streamlit as st

def apply_custom_styles():
    st.markdown("""
    <style>
    /* Global Background with Radial Gradient */
    .stApp { background: radial-gradient(circle, #101524 0%, #07090f 100%) !important; color: #ffffff; }
    .main .block-container { backdrop-filter: blur(10px); background: rgba(7, 9, 15, 0.3); }
    [data-testid="stMetric"] { background: rgba(255, 255, 255, 0.05) !important; backdrop-filter: blur(10px) !important; border-radius: 15px; border: 1px solid rgba(0, 255, 65, 0.3) !important; padding: 20px !important; box-shadow: 0 0 15px rgba(0, 255, 65, 0.1) !important; position: relative; overflow: hidden; }
    [data-testid="stMetric"]::before { content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: linear-gradient(transparent 0%, rgba(0, 255, 65, 0.03) 50%, transparent 100%); pointer-events: none; z-index: 1; }
    [data-testid="stMetricValue"] > div { color: #00ff41 !important; font-family: 'Monaco', monospace !important; font-weight: bold !important; text-shadow: 0 0 10px rgba(0, 255, 65, 0.5) !important; position: relative; z-index: 2; }
    [data-testid="stMetricLabel"] > div { color: #ffffff !important; text-transform: uppercase !important; font-size: 0.85rem !important; letter-spacing: 1px !important; position: relative; z-index: 2; }
    [data-testid="stSidebar"] { background: #0e1117 !important; border-right: 1px solid rgba(0, 255, 65, 0.2) !important; }
    [data-testid="stSidebar"] input[type="text"], [data-testid="stSidebar"] input[type="password"] { background: rgba(0, 0, 0, 0.3) !important; border: 1px solid rgba(0, 255, 65, 0.3) !important; border-radius: 5px !important; color: #00ff41 !important; padding: 8px !important; }
    [data-testid="stSidebar"] input[type="text"]:focus, [data-testid="stSidebar"] input[type="password"]:focus { border: 1px solid rgba(0, 255, 65, 0.8) !important; box-shadow: 0 0 10px rgba(0, 255, 65, 0.3) !important; outline: none !important; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { background: rgba(0, 0, 0, 0.2) !important; border-radius: 8px 8px 0 0 !important; padding: 10px 20px !important; }
    .stTabs [aria-selected="true"] { background: rgba(0, 255, 65, 0.1) !important; border-bottom: 2px solid #00ff41 !important; box-shadow: 0px 2px 5px #00ff41 !important; }
    div.stButton > button:first-child { background: linear-gradient(90deg, #00c853, #b2ff59) !important; color: #0b0f19 !important; border: none !important; font-weight: 800 !important; border-radius: 8px !important; box-shadow: 0 0 10px rgba(0, 255, 65, 0.3) !important; transition: all 0.3s ease !important; }
    div.stButton > button:first-child:hover { box-shadow: 0 0 20px rgba(0, 255, 65, 0.6) !important; transform: translateY(-2px) !important; }
    [data-testid="stExpander"] { background: rgba(0, 0, 0, 0.2) !important; border: 1px solid rgba(0, 255, 65, 0.2) !important; border-radius: 8px !important; margin-bottom: 10px !important; }
    [data-testid="stCodeBlock"] { background: #050505 !important; border: 1px solid rgba(0, 255, 65, 0.3) !important; border-radius: 5px !important; }
    [data-testid="stCodeBlock"] pre { background: #050505 !important; color: #00ff41 !important; text-shadow: 0 0 5px rgba(0, 255, 65, 0.8) !important; font-family: 'Monaco', 'Courier New', monospace !important; }
    .status-pill { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 0.75rem; font-weight: bold; text-transform: uppercase; letter-spacing: 1px; font-family: 'Monaco', monospace; }
    .status-pill.critical { background: rgba(255, 0, 0, 0.2); color: #ff4444; border: 1px solid rgba(255, 0, 0, 0.5); animation: pulse-critical 2s ease-in-out infinite; }
    .status-pill.stressed { background: rgba(255, 200, 0, 0.2); color: #ffcc00; border: 1px solid rgba(255, 200, 0, 0.5); }
    .status-pill.healthy { background: rgba(0, 255, 65, 0.2); color: #00ff41; border: 1px solid rgba(0, 255, 65, 0.5); }
    @keyframes pulse-critical { 0%, 100% { opacity: 1; box-shadow: 0 0 5px rgba(255, 0, 0, 0.5); } 50% { opacity: 0.7; box-shadow: 0 0 15px rgba(255, 0, 0, 0.8); } }
    @keyframes pulse-loading { 0%, 100% { opacity: 0.4; } 50% { opacity: 1; } }
    .pulse-loading { animation: pulse-loading 1.5s ease-in-out infinite; }
    [data-testid="stFileUploader"] { background: rgba(0, 0, 0, 0.3) !important; border: 1px dashed rgba(0, 255, 65, 0.3) !important; border-radius: 8px !important; padding: 20px !important; }
    .info-box { background: rgba(0, 255, 65, 0.1) !important; backdrop-filter: blur(10px) !important; border: 1px solid rgba(0, 255, 65, 0.3) !important; border-radius: 10px !important; padding: 15px !important; margin-bottom: 15px !important; }
    @media (max-width: 768px) { [data-testid="stMetric"] { padding: 15px !important; } }
    </style>
    """, unsafe_allow_html=True)

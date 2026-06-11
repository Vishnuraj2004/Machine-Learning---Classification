import streamlit as st
import pickle
import pandas as pd
import base64

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Tsunami Prediction AI",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# LOAD MODEL
# =========================================================

@st.cache_resource
def load_models():
    model = pickle.load(open('tsunami_model.save', 'rb'))
    scaler = pickle.load(open('tsunami_scaler.save', 'rb'))
    return model, scaler

try:
    model, scaler = load_models()
except Exception as e:
    st.error("Error loading engineering files. Verify 'tsunami_model.save' and 'tsunami_scaler.save' exist.")

# =========================================================
# BACKGROUND IMAGE
# =========================================================

def get_base64(file_path):
    try:
        with open(file_path, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()
    except FileNotFoundError:
        return ""

bg_img = get_base64("bg.jpg")

# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(f"""
<style>
/* =========================================================
BACKGROUND & GLOBALS
========================================================= */
.stApp {{
    background-image: linear-gradient(rgba(0,0,0,0.85), rgba(0,0,0,0.92)), url("data:image/jpg;base64,{bg_img}");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    color: white;
}}

/* HIDE STREAMLIT PLATFORM UI */
#MainMenu, footer, header, [data-testid="stSidebarCollapse"] {{
    visibility: hidden;
    display: none !important;
}}

/* =========================================================
TITLES & HEADERS
========================================================= */
.main-title {{
    text-align: center;
    font-size: 42px;
    font-weight: 900;
    margin-top: -35px;
    background: linear-gradient(90deg, #00F5FF, #FF00FF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 1px;
}}

.subtitle {{
    text-align: center;
    font-size: 15px;
    color: #a1a1aa;
    margin-bottom: 20px;
}}

/* =========================================================
GLASS CONTAINERS
========================================================= */
.glass-panel {{
    background: rgba(255, 255, 255, 0.04);
    border-radius: 16px;
    padding: 20px 25px;
    backdrop-filter: blur(15px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
}}

.info-panel {{
    background: rgba(255, 255, 255, 0.02);
    border-radius: 12px;
    padding: 15px 20px;
    border: 1px solid rgba(255, 255, 255, 0.05);
    margin-top: 20px;
}}

/* =========================================================
INPUT LABELS & STYLING
========================================================= */
label {{
    color: #e4e4e7 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
}}

.stNumberInput > div > div > input {{
    background-color: rgba(255, 255, 255, 0.06) !important;
    color: white !important;
    border-radius: 8px !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    height: 38px;
}}

/* =========================================================
BUTTON
========================================================= */
.stButton > button {{
    width: 100%;
    height: 50px;
    border-radius: 10px;
    border: none;
    background: linear-gradient(90deg, #ff00cc, #3333ff);
    color: white;
    font-size: 18px;
    font-weight: bold;
    transition: all 0.3s ease-in-out;
    cursor: pointer;
    margin-top: 10px;
}}

.stButton > button:hover {{
    transform: translateY(-2px);
    box-shadow: 0 0 25px rgba(255, 0, 204, 0.5);
}}

/* =========================================================
RESULT CARDS
========================================================= */
.result-card {{
    padding: 20px;
    border-radius: 12px;
    text-align: center;
    font-size: 24px;
    font-weight: 800;
    color: white;
    letter-spacing: 1px;
    line-height: 1.3;
}}
</style>
""", unsafe_allow_html=True)

# =========================================================
# HEADER DISPLAY
# =========================================================

st.markdown("<div class='main-title'>🌊 TSUNAMI PREDICTION AI</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Real-Time Seismic Evaluation & Risk Assessment Framework</div>", unsafe_allow_html=True)

# =========================================================
# SINGLE-SCREEN LAYOUT (INPUTS & ACTIONS)
# =========================================================

col_inputs, col_spacer, col_action = st.columns([6, 0.5, 4.5])

with col_inputs:
    st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
    st.caption("⚙️ Parameter Configurations (Hover [?] for descriptions)")
    
    sub_col1, sub_col2 = st.columns(2)
    
    with sub_col1:
        magnitude = st.number_input(
            "Earthquake Magnitude", min_value=0.0, max_value=10.0,  step=0.1,
            help="Measures strength of earthquake. Higher magnitude can create stronger tsunamis."
        )
        cdi = st.number_input(
            "Community Determined Intensity (CDI)", min_value=0, max_value=12,  step=1,
            help="Based on reports from people about how strongly they felt the earthquake."
        )
        mmi = st.number_input(
            "Modified Mercalli Intensity (MMI)", min_value=0, max_value=12,  step=1,
            help="Measures shaking intensity and possible damage caused by earthquake."
        )
        sig = st.number_input(
            "Significance Score (SIG)", min_value=0, max_value=2000,  step=10,
            help="Overall importance score of earthquake based on impact, magnitude, and reports."
        )
        latitude = st.number_input(
            "Latitude Coordinate", min_value=-90.0, max_value=90.0, value=0.0, step=0.1,
            help="North/South position of earthquake location on Earth."
        )

    with sub_col2:
        nst = st.number_input(
            "Number of Seismic Stations (NST)", min_value=0,  step=1,
            help="Number of stations used to record earthquake data. Higher value gives better accuracy."
        )
        dmin = st.number_input(
            "Minimum Distance (DMIN)", min_value=0.0,  step=0.1,
            help="Distance from earthquake epicenter to nearest seismic station."
        )
        gap = st.number_input(
            "Azimuthal Gap (GAP)", min_value=0.0, max_value=360.0,  step=0.5,
            help="Gap between seismic stations around earthquake location. Smaller gap means better location accuracy."
        )
        depth = st.number_input(
            "Earthquake Depth (km)", min_value=0.0,  step=1.0,
            help="How deep earthquake occurred below Earth surface. Shallow quakes may cause tsunamis."
        )
        longitude = st.number_input(
            "Longitude Coordinate", min_value=-180.0, max_value=180.0, value=0.0, step=0.1,
            help="East/West position of earthquake location on Earth."
        )
        
    st.markdown("</div>", unsafe_allow_html=True)

with col_action:
    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True) 
    st.markdown("### Execution Command")

    
    predict = st.button("🌊 Run Prediction Analysis")
    
    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
    
    if predict:
        try:
            input_data = [[
                magnitude, cdi, mmi, sig, nst, 
                dmin, gap, depth, latitude, longitude
            ]]

            scaled_data = scaler.transform(input_data)
            prediction = model.predict(scaled_data)
            result = int(prediction[0])

            if result == 1:
                label = "CRITICAL RISK:<br>TSUNAMI DETECTED"
                color = "#ff2e63"
                emoji = "⚠️ 🌊"
            else:
                label = "NO TSUNAMI RISK<br>DETECTED"
                color = "#00ff99"
                emoji = "✅"

            st.markdown(f"""
            <div class='result-card' style='border: 2px solid {color}; background: rgba(0,0,0,0.5); box-shadow: 0 0 30px {color};'>
                <span style='font-size: 36px;'>{emoji}</span><br><br>{label}
            </div>
            """, unsafe_allow_html=True)

        except Exception as e:
            st.error("Prediction Evaluation Failed.")
            st.caption(f"Traceback Log: {e}")
    else:
        st.markdown("""
        <div class='result-card' style='border: 1px dashed rgba(255,255,255,0.2); background: rgba(255,255,255,0.02); color: #71717a; padding: 45px 20px;'>
            ⏳ Waiting for Model Execution...
        </div>
        """, unsafe_allow_html=True)

# =========================================================
# ABOUT THIS PROJECT (BOTTOM FIXED SECTION)
# =========================================================

st.markdown("<div class='info-panel'>", unsafe_allow_html=True)
about_col1, about_col2 = st.columns(2)

with about_col1:
    st.markdown("<h4 style='margin:0; color:#00F5FF;'>🌐 System Purpose</h4>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:13px; color:#d1d5db; margin:5px 0 0 0;'>This Machine Learning system instantly predicts tsunami generation risks by cross-analyzing seismic activity parameters like tectonic depth, oceanic positioning configurations, and macro-seismic intensity reports.</p>", unsafe_allow_html=True)

with about_col2:
    st.markdown("<h4 style='margin:0; color:#FF00FF;'>🛠️ Core Infrastructure</h4>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:13px; color:#d1d5db; margin:5px 0 0 0;'><b>Core Technologies:</b> Python, Streamlit Framework, Scikit-Learn Pipeline Engine.<br><b>Data Source Modeling:</b> Standardized against historic global tectonic marine displacement datasets.</p>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# =========================================================
# COMPACT FOOTER
# =========================================================
st.markdown("<p style='text-align: center; color:#52525b; font-size:11px; margin-top:15px; margin-bottom: -20px;'>Developed by Vishnuraj T | 2026</p>", unsafe_allow_html=True)
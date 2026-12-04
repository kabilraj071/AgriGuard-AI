"""
AgriGuard AI - Professional Smart Agriculture Dashboard
Run with: streamlit run app.py

Important:
- Crop ranking uses transparent demonstration rules, not a trained AI/ML model.
- Suitability scores are heuristic scores, not probabilities or yield predictions.
- Plant disease classification is not included until a validated image model is connected.
- Soil nutrient interpretation depends on laboratory units and test methods.
"""

import csv
import io
from datetime import datetime

import streamlit as st
from PIL import Image

# Public Unsplash photography. An internet connection is needed to display these images.
AGRI_IMAGES = {
    "hero": "https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=1800&q=85",
    "crops": "https://images.unsplash.com/photo-1499529112087-3cb3b73cec95?w=1200&q=85",
    "plant": "https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=1200&q=85",
    "soil": "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?w=1200&q=85",
    "water": "https://images.unsplash.com/photo-1523348837708-15d4a09cfac2?w=1200&q=85",
    "records": "https://images.unsplash.com/photo-1464226184884-fa280b87c399?w=1200&q=85",
    "about": "https://images.unsplash.com/photo-1500937386664-56d1dfef3854?w=1200&q=85",
}

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AgriGuard AI | Smart Agriculture",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# PROFESSIONAL DARK-GREEN THEME
# ============================================================

st.markdown(
    """
    <style>
    :root {
        --bg: #07130f;
        --panel: #10231b;
        --panel-soft: #142c21;
        --green: #78c58a;
        --green-bright: #a5e6ae;
        --text: #edf5ef;
        --muted: #a8beb0;
        --line: rgba(184, 218, 192, .13);
    }

    .stApp {
        background:
          radial-gradient(ellipse at 80% 0%, rgba(55, 112, 73, .15), transparent 34%),
          #081610;
        color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(8, 22, 16, .88); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #091a13 0%, #0d2419 100%);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] * { color: var(--text); }

    h1, h2, h3, h4 { color: #eff8f0 !important; letter-spacing: -.025em; }
    p, label, .stMarkdown { color: #dce9df; }
    [data-testid="stCaptionContainer"] { color: var(--muted); }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #142d21, #10251b);
        border: 1px solid var(--line);
        border-radius: 15px;
        padding: 15px 17px;
        box-shadow: 0 9px 26px rgba(0,0,0,.14);
    }
    [data-testid="stMetricLabel"] { color: #b6cbbb !important; }
    [data-testid="stMetricValue"] { color: #f1fff3 !important; }

    div.stButton > button, div.stFormSubmitButton > button,
    div.stDownloadButton > button {
        background: linear-gradient(110deg, #4d9e68, #75c58a);
        color: #07170f;
        border: 1px solid rgba(180, 238, 190, .18);
        border-radius: 10px;
        font-weight: 700;
        min-height: 42px;
        transition: .18s ease;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover,
    div.stDownloadButton > button:hover {
        background: #a4e5ae;
        color: #07170f;
        border-color: #a4e5ae;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(145deg, rgba(19, 43, 31, .96), rgba(13, 32, 23, .96));
        border: 1px solid var(--line);
        border-radius: 16px;
    }
    [data-baseweb="tab"] { background: #10251b; border-radius: 9px 9px 0 0; }
    [data-baseweb="tab-list"] { gap: 7px; }

    .agri-hero {
        position: relative;
        overflow: hidden;
        padding: 30px 32px;
        border: 1px solid rgba(145, 206, 157, .19);
        border-radius: 21px;
        background: linear-gradient(112deg, #173d2a 0%, #102d20 58%, #0e251b 100%);
        margin: 2px 0 20px 0;
        box-shadow: 0 16px 42px rgba(0,0,0,.17);
    }
    .agri-hero:after {
        content: "🌾";
        position: absolute;
        right: 34px;
        top: 15px;
        font-size: 82px;
        opacity: .12;
    }
    .agri-eyebrow {
        color: #a6dfae;
        font-size: .74rem;
        font-weight: 800;
        letter-spacing: .16em;
        text-transform: uppercase;
    }
    .agri-heading {
        color: #f3fff4;
        font-size: clamp(1.8rem, 4vw, 2.55rem);
        line-height: 1.15;
        font-weight: 850;
        margin: 9px 0 8px 0;
    }
    .agri-subtitle { color: #c8ddce; font-size: 1rem; max-width: 760px; }
    .section-kicker {
        color: #9bd9a7;
        font-size: .72rem;
        font-weight: 800;
        letter-spacing: .13em;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .module-title { font-size: 1.08rem; font-weight: 750; color: #f0f8f1; }
    .module-copy { color: #b8cdbd; font-size: .9rem; min-height: 48px; }
    .status-pill {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 30px;
        color: #b9efc2;
        background: rgba(101, 190, 123, .13);
        border: 1px solid rgba(139, 212, 154, .2);
        font-size: .76rem;
        font-weight: 700;
    }
    .soft-note {
        background: rgba(104, 177, 119, .10);
        border: 1px solid rgba(139, 212, 154, .18);
        border-left: 4px solid #70c484;
        padding: 12px 15px;
        border-radius: 10px;
        color: #e8f5e9;
        margin: 10px 0 16px 0;
    }

    .dash-welcome {
        position: relative;
        overflow: hidden;
        min-height: 190px;
        padding: 28px 30px;
        border-radius: 22px;
        border: 1px solid rgba(188, 231, 192, .22);
        background:
          linear-gradient(90deg, rgba(5, 28, 17, .94) 0%, rgba(8, 43, 25, .76) 48%, rgba(8, 43, 25, .28) 100%),
          url("https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=1800&q=85") center 48% / cover;
        box-shadow: 0 18px 48px rgba(0,0,0,.22);
        margin: 4px 0 18px 0;
    }
    .dash-welcome .eyebrow {
        color: #b5e9b9; font-size: .72rem; letter-spacing: .16em;
        font-weight: 800; text-transform: uppercase;
    }
    .dash-welcome h1 {
        color: #f4fff4 !important; font-size: clamp(1.8rem, 3.6vw, 2.5rem);
        margin: 12px 0 7px 0; font-weight: 850;
    }
    .dash-welcome p { color: #d6e9d8; max-width: 650px; margin: 0; }
    .dash-panel {
        background: linear-gradient(145deg, rgba(20, 49, 34, .94), rgba(10, 31, 21, .96));
        border: 1px solid rgba(183, 220, 190, .15);
        border-radius: 17px; padding: 17px 18px; min-height: 150px;
        box-shadow: 0 10px 30px rgba(0,0,0,.14);
        margin-bottom: 12px;
    }
    .dash-panel h3 { font-size: 1rem; margin: 0 0 10px 0; }
    .dash-muted { color: #a9c4b0; font-size: .83rem; }
    .dash-big { color: #f1fff2; font-size: 2rem; font-weight: 800; line-height: 1.2; }
    .dash-chip {
        display: inline-block; border-radius: 30px; padding: 4px 9px;
        color: #b8edc0; background: rgba(109, 194, 126, .13);
        border: 1px solid rgba(145, 218, 157, .18); font-size: .72rem;
        font-weight: 700;
    }
    .dash-line {
        height: 7px; background: rgba(220,245,223,.12);
        border-radius: 20px; overflow: hidden; margin: 8px 0 5px 0;
    }
    .dash-line span { display:block; height:100%; background:linear-gradient(90deg,#64b978,#b1e6a7); border-radius:20px; }
    .dash-section { margin: 18px 0 10px 0; font-size: 1.2rem; font-weight: 800; color: #eff9f0; }
    [data-testid="stMetric"] { min-height: 105px; }
    [data-testid="stImage"] img { border-radius: 13px; }

    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# SESSION STATE
# ============================================================

if "farm_observations" not in st.session_state:
    st.session_state.farm_observations = []

if "last_recommendations" not in st.session_state:
    st.session_state.last_recommendations = []

if "last_recommendation_location" not in st.session_state:
    st.session_state.last_recommendation_location = ""

# ============================================================
# CROP RECOMMENDATION ENGINE
# Demonstration rule-based ranking; not trained AI.
# ============================================================

CROP_PROFILES = [
    {
        "name": "Pearl / Finger Millet",
        "ph": (5.0, 7.5),
        "rainfall": (25, 90),
        "temperature": (20, 35),
        "soils": ["Sandy", "Sandy loam", "Loamy", "Red", "Black"],
        "water": ["Low", "Medium"],
        "seasons": ["Kharif", "Rabi", "Summer"],
        "reason": "Some millet varieties tolerate comparatively dry conditions.",
        "tip": "Select a locally recommended variety and sow when soil moisture is dependable.",
    },
    {
        "name": "Groundnut",
        "ph": (5.8, 7.5),
        "rainfall": (40, 120),
        "temperature": (20, 33),
        "soils": ["Sandy", "Sandy loam", "Loamy", "Red"],
        "water": ["Low", "Medium"],
        "seasons": ["Kharif", "Rabi", "Summer"],
        "reason": "Often suited to warm conditions and well-drained soils.",
        "tip": "Avoid waterlogging and confirm the district-specific sowing window.",
    },
    {
        "name": "Maize",
        "ph": (5.5, 7.5),
        "rainfall": (50, 130),
        "temperature": (18, 32),
        "soils": ["Loamy", "Red", "Black", "Alluvial", "Sandy loam"],
        "water": ["Medium", "High"],
        "seasons": ["Kharif", "Rabi", "Summer"],
        "reason": "Can suit several well-drained soils with adequate moisture.",
        "tip": "Pay attention to irrigation around flowering and grain formation.",
    },
    {
        "name": "Rice",
        "ph": (5.0, 7.5),
        "rainfall": (100, 300),
        "temperature": (20, 35),
        "soils": ["Clay", "Loamy", "Alluvial"],
        "water": ["High"],
        "seasons": ["Kharif", "Rabi", "Summer"],
        "reason": "Generally needs reliable water availability and suitable field conditions.",
        "tip": "Check local water supply, field levelling, variety duration and official crop calendar.",
    },
    {
        "name": "Cotton",
        "ph": (5.5, 8.0),
        "rainfall": (50, 120),
        "temperature": (21, 35),
        "soils": ["Black", "Loamy", "Alluvial"],
        "water": ["Medium", "High"],
        "seasons": ["Kharif"],
        "reason": "Can suit warm growing conditions; soil drainage and season are important.",
        "tip": "Use locally approved varieties and follow integrated pest management advice.",
    },
    {
        "name": "Pulses",
        "ph": (6.0, 7.5),
        "rainfall": (30, 100),
        "temperature": (18, 32),
        "soils": ["Red", "Loamy", "Sandy loam", "Black"],
        "water": ["Low", "Medium"],
        "seasons": ["Kharif", "Rabi", "Summer"],
        "reason": "Several pulse crops can suit moderate or lower rainfall conditions.",
        "tip": "Choose the pulse species and variety according to local season and soil drainage.",
    },
    {
        "name": "Sorghum",
        "ph": (5.5, 8.0),
        "rainfall": (25, 100),
        "temperature": (22, 38),
        "soils": ["Black", "Red", "Loamy", "Sandy loam"],
        "water": ["Low", "Medium"],
        "seasons": ["Kharif", "Rabi"],
        "reason": "Sorghum is commonly considered for warm and relatively dry environments.",
        "tip": "Check local variety recommendations and avoid sowing into inadequate moisture.",
    },
]

def range_score(value, limits):
    """Return a transparent 0-100 score based on distance from a broad range."""
    low, high = limits
    if low <= value <= high:
        return 100.0
    distance = low - value if value < low else value - high
    return max(0.0, 100.0 - distance * 8.0)

def rank_crops(ph, rainfall, temperature, soil, water, season):
    ranked = []

    for crop in CROP_PROFILES:
        ph_points = range_score(ph, crop["ph"])
        rain_points = range_score(rainfall, crop["rainfall"])
        temp_points = range_score(temperature, crop["temperature"])
        soil_points = 100 if soil in crop["soils"] else 35
        water_points = 100 if water in crop["water"] else 40
        season_points = 100 if season in crop["seasons"] else 25

        score = (
            ph_points * 0.20
            + rain_points * 0.25
            + temp_points * 0.20
            + soil_points * 0.15
            + water_points * 0.10
            + season_points * 0.10
        )

        ranked.append({
            "crop": crop["name"],
            "score": round(score, 1),
            "reason": crop["reason"],
            "tip": crop["tip"],
        })

    return sorted(ranked, key=lambda item: item["score"], reverse=True)

# ============================================================
# SHARED HELPERS
# ============================================================

def hero(title, subtitle, kicker="AGRIGUARD AI"):
    st.markdown(
        f"""
        <div class="agri-hero">
          <div class="agri-eyebrow">{kicker}</div>
          <div class="agri-heading">{title}</div>
          <div class="agri-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def show_module_image(image_key, caption):
    """Show a decorative agriculture photo for a workspace page."""
    st.image(AGRI_IMAGES[image_key], caption=caption, use_container_width=True)

def save_observation(category, details, location="Not provided"):
    st.session_state.farm_observations.append({
        "Date and time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Category": category,
        "Location": location,
        "Details": details,
    })

def observations_csv():
    output = io.StringIO()
    fields = ["Date and time", "Category", "Location", "Details"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(st.session_state.farm_observations)
    return output.getvalue().encode("utf-8")

# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown("# 🌾 AgriGuard AI")
    st.caption("SMART AGRICULTURE PLATFORM")
    st.divider()

    pages = [
        "Dashboard",
        "Crop Recommendation",
        "Plant Disease Camera",
        "Soil Analysis",
        "Water Management",
        "Farm Records",
        "About",
    ]
    requested_page = st.session_state.pop("requested_page", "Dashboard")
    page_index = pages.index(requested_page) if requested_page in pages else 0
    page = st.radio(
        "WORKSPACE",
        pages,
        index=page_index,
        label_visibility="visible",
    )

    st.divider()
    st.markdown("**System status**")
    st.success("Application running")
    st.caption("Prototype mode Local session data")
    st.caption(f"Today: {datetime.now().strftime('%d %b %Y')}")

# ============================================================
# 1. DASHBOARD
# ============================================================

if page == "Dashboard":
    total_records = len(st.session_state.farm_observations)
    total_recommendations = len(st.session_state.last_recommendations)
    last_location = st.session_state.last_recommendation_location or "No farm selected"
    today_label = datetime.now().strftime("%A, %d %B %Y")

    st.markdown(
        f"""
        <div class="dash-welcome">
          <div class="eyebrow">SMART FARMING BETTER DECISIONS</div>
          <h1>Welcome to AgriGuard AI 🌾</h1>
          <p>Your smart agriculture workspace for crop planning, plant observations,
          soil information and practical water-management guidance.</p>
          <div style="margin-top:17px"><span class="dash-chip">{today_label}</span>
          &nbsp; <span class="dash-chip">Local prototype workspace</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Summary cards use real session values rather than invented farm statistics.
    st.markdown('<div class="section-kicker">YOUR FARM AT A GLANCE</div>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Farm observations", total_records, help="Records saved in this active session")
    m2.metric("Latest crop options", total_recommendations, help="Number of options in the latest crop ranking")
    m3.metric("Available modules", "6", help="Tools currently included in this prototype")
    m4.metric("Weather connection", "Not connected", help="Connect a weather API to show live conditions")

    st.markdown('<div class="dash-section">Farm intelligence overview</div>', unsafe_allow_html=True)
    left, middle, right = st.columns([1.05, 1.65, 1.05], gap="medium")

    with left:
        with st.container(border=True):
            st.markdown("#### 🌿 Field health overview")
            if st.session_state.last_recommendations:
                best = st.session_state.last_recommendations[0]
                st.markdown(f'<div class="dash-big">{best["score"]:.0f}<span style="font-size:1rem"> / 100</span></div>', unsafe_allow_html=True)
                st.caption("Top crop suitability score (demo)")
                st.progress(int(best["score"]))
                st.write(f"Leading option: **{best['crop']}**")
                st.caption(f"Location: {last_location}")
            else:
                st.markdown('<div class="dash-big">”</div>', unsafe_allow_html=True)
                st.caption("No crop assessment yet")
                st.info("Run Crop Recommendation to populate this panel.")
            st.markdown('<span class="dash-chip">Based on entered data only</span>', unsafe_allow_html=True)

    with middle:
        with st.container(border=True):
            st.markdown("#### 🌾 Your agriculture workspace")
            st.image(
                "https://images.unsplash.com/photo-1500937386664-56d1dfef3854?w=1200&q=85",
                use_container_width=True,
            )
            st.caption("Agricultural landscape Add your own field records and observations")
            a, b = st.columns(2)
            with a:
                st.markdown("**Field monitoring**")
                st.caption(f"{total_records} observation(s) saved")
            with b:
                st.markdown("**Crop planning**")
                st.caption(" " + (f"Latest location: {last_location}" if total_recommendations else "Awaiting first assessment"))

    with right:
        with st.container(border=True):
            st.markdown("#### 🌦️ Weather today")
            st.markdown('<div class="dash-big">”</div>', unsafe_allow_html=True)
            st.markdown("**Live weather unavailable**")
            st.caption("A weather API has not been connected to this prototype.")
            st.divider()
            st.markdown("**Weather data to connect**")
            st.caption("Temperature Humidity Rainfall Wind")
            st.markdown('<span class="dash-chip">API integration planned</span>', unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown("#### 🌾 Soil health")
            st.caption("Soil values are entered in Crop Recommendation and Soil Analysis.")
            st.markdown("**Next step**")
            st.write("Add a recent laboratory soil-test report to support reliable decisions.")

    st.markdown('<div class="dash-section">Your agriculture tools</div>', unsafe_allow_html=True)
    st.caption("Open a module to enter farm information or review guidance.")

    def module_card(column, icon, title, description, target, button_text, image_key):
        with column:
            with st.container(border=True):
                st.image(AGRI_IMAGES[image_key], use_container_width=True)
                st.markdown(f"#### {icon}  {title}")
                st.markdown(f'<div class="module-copy">{description}</div>', unsafe_allow_html=True)
                if st.button(button_text, key=f"dashboard_{target}", use_container_width=True):
                    st.session_state["requested_page"] = target
                    st.rerun()

    row1 = st.columns(3)
    module_card(
        row1[0], "🌾", "Crop recommendation",
        "Compare crop options using soil pH, soil type, rainfall, temperature, season and water availability.",
        "Crop Recommendation", "Open crop planner  →", "crops",
    )
    module_card(
        row1[1], "📷", "Plant health camera",
        "Capture or upload a plant image and save visible symptoms for follow-up.",
        "Plant Disease Camera", "Open plant camera  →", "plant",
    )
    module_card(
        row1[2], "🧪", "Soil analysis",
        "Record pH and laboratory N-P-K values with basic pH guidance.",
        "Soil Analysis", "Open soil analysis  →", "soil",
    )

    row2 = st.columns(3)
    module_card(
        row2[0], "💧", "Water management",
        "Review a soil-moisture reading and receive a preliminary irrigation attention indicator.",
        "Water Management", "Open water tools  →", "water",
    )
    module_card(
        row2[1], "📚", "Farm records",
        "Review observations saved in this session and export them as a CSV file.",
        "Farm Records", "View farm records  →", "records",
    )
    module_card(
        row2[2], "ℹ️", "About the platform",
        "Explore the current prototype capabilities and the next development milestones.",
        "About", "View project details  →", "about",
    )

    st.markdown('<div class="dash-section">Farm activity & crop analytics</div>', unsafe_allow_html=True)
    activity_col, analytics_col = st.columns([1, 1.4], gap="medium")
    with activity_col:
        with st.container(border=True):
            st.markdown("####‹ Recent activity")
            if st.session_state.farm_observations:
                for record in st.session_state.farm_observations[-5:][::-1]:
                    st.markdown(f"**{record['Category']}**")
                    st.caption(f"{record['Date and time']} {record['Location']}")
                    st.write(record["Details"])
                    st.divider()
            else:
                st.info("No activity recorded yet. Your saved farm observations will appear here.")
    with analytics_col:
        with st.container(border=True):
            st.markdown("#### Crop suitability comparison")
            if st.session_state.last_recommendations:
                chart_data = {
                    "Crop": [item["crop"] for item in st.session_state.last_recommendations[:5]],
                    "Demo score": [item["score"] for item in st.session_state.last_recommendations[:5]],
                }
                st.bar_chart(chart_data, x="Crop", y="Demo score", use_container_width=True)
                st.caption("Relative rule-based scores, not yield predictions or AI confidence.")
            else:
                st.info("Your crop comparison chart will appear after the first crop recommendation.")

    st.markdown(
        '<div class="soft-note"><b>Important:</b> This is a local prototype. Crop ranking uses illustrative rule-based scores, '
        'not a trained machine-learning model. Weather is not live-connected, and plant photos are not automatically diagnosed. '
        'Verify farm decisions with soil-test reports and local agricultural experts.</div>',
        unsafe_allow_html=True,
    )

# ============================================================
# 2. CROP RECOMMENDATION
# ============================================================

elif page == "Crop Recommendation":
    hero(
        "AI Crop Recommendation",
        "Enter your field conditions to compare crops using a transparent suitability scoring prototype.",
        "CROP PLANNING",
    )
    show_module_image("crops", "Crop planning Match crops to field conditions")

    st.markdown(
        '<div class="soft-note">The current crop engine uses demonstration rules, not a trained machine-learning model. Scores are relative heuristic scores, not probabilities or yield forecasts.</div>',
        unsafe_allow_html=True,
    )

    with st.form("crop_recommendation_form"):
        st.markdown("#### 📋 Farm details")
        a, b = st.columns(2)
        with a:
            location = st.text_input("District / Location", placeholder="Example: Salem, Tamil Nadu")
            season = st.selectbox("Farming season", ["Kharif", "Rabi", "Summer"])
        with b:
            soil = st.selectbox(
                "Soil type",
                ["Loamy", "Clay", "Sandy", "Sandy loam", "Red", "Black", "Alluvial"],
            )
            water = st.selectbox("Water availability", ["Low", "Medium", "High"])

        st.divider()
        st.markdown("#### 🧪 Soil test information")
        c1, c2, c3 = st.columns(3)
        ph = c1.number_input("Soil pH", min_value=0.0, max_value=14.0, value=6.5, step=0.1)
        nitrogen = c2.number_input("Nitrogen (lab report value)", min_value=0.0, max_value=10000.0, value=50.0)
        phosphorus = c3.number_input("Phosphorus (lab report value)", min_value=0.0, max_value=10000.0, value=30.0)
        potassium = st.number_input("Potassium (lab report value)", min_value=0.0, max_value=10000.0, value=40.0)

        st.divider()
        st.markdown("#### 🌤️ Climate information")
        d1, d2 = st.columns(2)
        rainfall = d1.number_input(
            "Expected seasonal rainfall (mm)",
            min_value=0.0, max_value=3000.0, value=80.0, step=5.0,
        )
        temperature = d2.number_input(
            "Average temperature (Â°C)",
            min_value=-10.0, max_value=60.0, value=28.0, step=0.5,
        )

        submitted = st.form_submit_button(
            "🌱 Generate crop recommendations",
            use_container_width=True,
        )

    if submitted:
        if not location.strip():
            st.error("Please enter your district or farm location.")
        else:
            results = rank_crops(ph, rainfall, temperature, soil, water, season)
            st.session_state.last_recommendations = results
            st.session_state.last_recommendation_location = location.strip()

            save_observation(
                "Crop recommendation",
                (
                    f"Season={season}; soil={soil}; water={water}; pH={ph}; "
                    f"rainfall={rainfall} mm; temperature={temperature} C; "
                    f"top option={results[0]['crop']} ({results[0]['score']}%)"
                ),
                location.strip(),
            )

            st.divider()
            st.markdown("### 🏆 Top 3 crop options")
            st.caption(f"Farm location: {location.strip()} Season: {season}")

            for index, item in enumerate(results[:3], start=1):
                with st.container(border=True):
                    r1, r2 = st.columns([3, 1])
                    with r1:
                        st.markdown(f"#### {index}. 🌾 {item['crop']}")
                        st.write(item["reason"])
                        st.caption(f"Planning tip: {item['tip']}")
                    with r2:
                        st.metric("Demo score", f"{item['score']}%")
                    st.progress(int(item["score"]))

            st.markdown("### Soil nutrient values entered")
            n1, n2, n3 = st.columns(3)
            n1.metric("Nitrogen", f"{nitrogen:g}")
            n2.metric("Phosphorus", f"{phosphorus:g}")
            n3.metric("Potassium", f"{potassium:g}")

            st.warning(
                "N-P-K values are recorded for reference but are not included in the crop ranking. "
                "Their meaning depends on units, extraction method and the laboratory's reporting scale. "
                "Use a soil-test interpretation from a qualified local source before fertilizer decisions."
            )
            st.info(
                "Before planting, confirm the crop variety, sowing date, local crop calendar, "
                "irrigation supply, drainage, market access and current agricultural advisories."
            )

# ============================================================
# 3. PLANT DISEASE CAMERA / OBSERVATIONS
# ============================================================

elif page == "Plant Disease Camera":
    hero(
        "Plant Health Camera",
        "Capture a leaf image or upload a photo, then record symptoms for follow-up.",
        "PLANT OBSERVATION",
    )
    show_module_image("plant", "Plant health observation Photograph leaves clearly")

    st.warning(
        "Automated disease classification is not connected yet. This page stores observations "
        "for the current session; it does not diagnose a disease from the image."
    )

    camera_tab, upload_tab = st.tabs(["📷 Use camera", "📁 Upload image"])
    image_file = None

    with camera_tab:
        camera_file = st.camera_input("Take a clear photo of the affected plant or leaf")
        if camera_file is not None:
            image_file = camera_file

    with upload_tab:
        uploaded_file = st.file_uploader(
            "Choose a plant image",
            type=["jpg", "jpeg", "png"],
            key="plant_upload",
        )
        if uploaded_file is not None:
            image_file = uploaded_file

    if image_file is not None:
        try:
            image = Image.open(image_file).convert("RGB")
            st.image(image, caption="Selected plant image", use_container_width=True)

            with st.form("plant_observation_form"):
                crop_name = st.text_input("Crop name")
                plant_part = st.selectbox("Affected plant part", ["Leaf", "Stem", "Fruit", "Root", "Whole plant", "Not sure"])
                symptoms = st.text_area(
                    "Visible symptoms",
                    placeholder="Example: yellow patches, brown spots, curling or wilting",
                )
                location = st.text_input("Farm location (optional)", key="plant_location")
                save = st.form_submit_button("Save plant observation", use_container_width=True)

            if save:
                if not crop_name.strip() or not symptoms.strip():
                    st.error("Enter the crop name and describe the symptoms.")
                else:
                    save_observation(
                        "Plant observation",
                        f"Crop={crop_name}; plant part={plant_part}; symptoms={symptoms}",
                        location.strip() or "Not provided",
                    )
                    st.success("Observation saved for this session.")
        except Exception as error:
            st.error(f"Could not open this image: {error}")
    else:
        st.caption("Tip: take the photo in natural light and include the affected area clearly.")

# ============================================================
# 4. SOIL ANALYSIS
# ============================================================

elif page == "Soil Analysis":
    hero(
        "Soil Analysis",
        "Record soil pH and laboratory nutrient values, then review basic pH guidance.",
        "SOIL HEALTH",
    )
    show_module_image("soil", "Soil health Start with a reliable soil test")

    st.info("Enter results from a soil laboratory report where possible. N-P-K interpretation is lab- and unit-specific.")

    with st.form("soil_analysis_form"):
        a, b = st.columns(2)
        with a:
            location = st.text_input("Farm location", placeholder="District / Village")
            ph = st.number_input("Soil pH", min_value=0.0, max_value=14.0, value=6.5, step=0.1)
        with b:
            soil_type = st.selectbox("Soil type", ["Loamy", "Clay", "Sandy", "Sandy loam", "Red", "Black", "Other"])
            test_date = st.date_input("Soil test date")

        st.markdown("#### Laboratory nutrient values")
        c1, c2, c3 = st.columns(3)
        nitrogen = c1.number_input("Nitrogen (reported value)", min_value=0.0, value=50.0)
        phosphorus = c2.number_input("Phosphorus (reported value)", min_value=0.0, value=30.0)
        potassium = c3.number_input("Potassium (reported value)", min_value=0.0, value=40.0)
        units = st.text_input("N-P-K units / report reference", placeholder="Copy the units shown on your lab report")
        submitted = st.form_submit_button("Review soil information", use_container_width=True)

    if submitted:
        st.markdown("### Soil report summary")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("pH", f"{ph:.1f}")
        m2.metric("Nitrogen", f"{nitrogen:g}")
        m3.metric("Phosphorus", f"{phosphorus:g}")
        m4.metric("Potassium", f"{potassium:g}")

        if ph < 5.5:
            st.warning("The entered pH is acidic compared with the broad 5.5–7.5 reference interval.")
        elif ph > 7.5:
            st.warning("The entered pH is alkaline compared with the broad 5.5–7.5 reference interval.")
        else:
            st.success("The entered pH is within the broad 5.5“7.5 reference interval.")

        st.write(f"**Soil type:** {soil_type}  |  **Test date:** {test_date}")
        if units.strip():
            st.write(f"**N-P-K report units:** {units}")
        st.warning(
            "This is not a complete soil diagnosis. Nutrient status cannot be classified reliably "
            "without the lab's units, extraction method, local interpretation ranges and crop requirement."
        )
        save_observation(
            "Soil analysis",
            f"pH={ph}; soil={soil_type}; N={nitrogen}; P={phosphorus}; K={potassium}; units={units}; test date={test_date}",
            location.strip() or "Not provided",
        )
        st.success("Soil summary added to Farm Records for this session.")

# ============================================================
# 5. WATER MANAGEMENT
# ============================================================

elif page == "Water Management":
    hero(
        "Smart Water Management",
        "Use a field or sensor moisture reading to get a preliminary irrigation attention indicator.",
        "WATER PLANNING",
    )
    show_module_image("water", "Water management Monitor field moisture")

    st.caption("The result is general guidance only. It is not an automated irrigation controller.")

    with st.form("water_management_form"):
        a, b = st.columns(2)
        moisture = a.slider("Soil moisture reading (%)", 0, 100, 35)
        temperature = b.slider("Air temperature (Â°C)", 0, 50, 30)
        crop = st.selectbox("Crop", ["Rice", "Maize", "Groundnut", "Millets", "Cotton", "Pulses", "Other"])
        growth_stage = st.selectbox("Crop growth stage", ["Sowing / Establishment", "Vegetative", "Flowering", "Maturity", "Not sure"])
        location = st.text_input("Farm location (optional)")
        submitted = st.form_submit_button("Get irrigation guidance", use_container_width=True)

    if submitted:
        if moisture < 20:
            level = "High attention"
            advice = "The entered reading is low. Inspect the field and check crop-specific irrigation needs."
        elif moisture < 40:
            level = "Moderate attention"
            advice = "Moisture may be getting low. Recheck the root zone and local conditions."
        elif moisture <= 70:
            level = "Lower attention"
            advice = "The entered reading is in a middle range. Continue monitoring before irrigating."
        else:
            level = "Check before watering"
            advice = "The reading is high. Check for waterlogging and avoid unnecessary irrigation."

        if temperature >= 35:
            advice += " Hot weather can increase water loss, so monitor the field more frequently."

        st.metric("Preliminary irrigation indicator", level)
        st.info(advice)
        st.write(f"**Crop:** {crop}  |  **Growth stage:** {growth_stage}")
        st.progress(moisture, text=f"Entered soil moisture: {moisture}%")

        save_observation(
            "Water management",
            f"Crop={crop}; stage={growth_stage}; moisture={moisture}%; temperature={temperature} C; indicator={level}",
            location.strip() or "Not provided",
        )
        st.success("Water-management entry saved to Farm Records for this session.")
        st.caption("Sensor calibration, soil texture, rooting depth, crop stage and recent rainfall affect interpretation.")

# ============================================================
# 6. FARM RECORDS
# ============================================================

elif page == "Farm Records":
    hero(
        "Farm Records",
        "Review observations created during this browser session and export them as a CSV file.",
        "FIELD HISTORY",
    )
    show_module_image("records", "Farm records Keep field observations organised")

    records = st.session_state.farm_observations
    if not records:
        st.info("No records yet. Save a crop recommendation, plant observation, soil review or water-management entry first.")
    else:
        st.metric("Saved session records", len(records))
        for item in reversed(records):
            with st.container(border=True):
                st.markdown(f"**{item['Category']}**")
                st.caption(f"{item['Date and time']} {item['Location']}")
                st.write(item["Details"])

        st.download_button(
            "â¬‡ï¸ Download farm records (CSV)",
            data=observations_csv(),
            file_name="agriguard_farm_records.csv",
            mime="text/csv",
            use_container_width=True,
        )

        if st.button("Clear session records", type="secondary"):
            st.session_state.farm_observations = []
            st.rerun()

    st.caption("Records are stored only in the current Streamlit session. They are not yet saved to a permanent database.")

# ============================================================
# 7. ABOUT
# ============================================================

elif page == "About":
    hero(
        "About AgriGuard AI",
        "A student-friendly smart agriculture decision-support prototype built with Python and Streamlit.",
        "PROJECT INFORMATION",
    )
    show_module_image("about", "Smart agriculture Practical tools for farmers")

    st.markdown("### Current modules")
    st.markdown(
        """
        - **Dashboard:** overview of the available tools and session activity.
        - **Crop Recommendation:** transparent rule-based crop ranking from field inputs.
        - **Plant Disease Camera:** camera/upload and symptom observation capture.
        - **Soil Analysis:** pH review and soil-test value recording.
        - **Water Management:** preliminary irrigation attention guidance.
        - **Farm Records:** session record review and CSV export.
        """
    )

    st.markdown("### Development roadmap")
    st.markdown(
        """
        1. Connect a validated crop recommendation ML model trained on suitable local data.
        2. Connect a validated plant-disease image model and test it across field conditions.
        3. Add trusted weather data with location permission and source attribution.
        4. Add permanent database storage and farmer accounts.
        5. Test crop and irrigation guidance with local agricultural experts.
        6. Package and test the web app for Android use.
        """
    )

    st.warning(
        "The current version does not contain a trained disease model, live weather integration, "
        "permanent database, user login or automatic irrigation hardware control."
    )

    st.markdown("### Technical information")
    st.write("Built with Python, Streamlit and Pillow.")
    st.write(f"Application session started: {datetime.now().strftime('%d %B %Y, %I:%M %p')}")

# ============================================================
# FOOTER
# ============================================================

st.divider()
st.caption(
    " AgriGuard AI Smart Agriculture Decision Support "
    "Verify recommendations with soil-test reports and local agricultural experts."
)
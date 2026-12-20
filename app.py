
import streamlit as st
from services.disposal_guide import get_disposal_recommendation
from PIL import Image
from datetime import datetime
from services.predict import predict_waste
from services.chatbot import get_chatbot_response
from services.live_camera import show_live_camera

from services.history import (
    save_prediction,
    get_predictions,
    get_prediction_count,
    delete_prediction,
    clear_history
)

from services.rewards import (
    award_points,
    get_total_points,
    get_reward_history
)

import folium
from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation

from services.recycling_locator import (
    find_recycling_centres,
    get_coordinates
)

from services.impact_tracker import (
    save_impact_entry,
    get_impact_entries,
    get_impact_summary,
    delete_impact_entry,
    clear_impact_entries,
    CO2_FACTOR_KG_PER_KG
)

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="EcoSortAI | Smart Waste Management",
    page_icon="♻️",
    layout="wide"
)

# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
/* EcoSortAI - bright botanical dashboard */
:root {
    --eco-ink: #173b2e;
    --eco-muted: #557568;
    --eco-green: #16834b;
    --eco-mint: #dff7e8;
    --eco-border: #cce8d6;
}
.stApp {
    background:
        radial-gradient(ellipse at 88% 8%, rgba(111, 214, 151, .38), transparent 28%),
        radial-gradient(ellipse at 8% 35%, rgba(186, 235, 199, .55), transparent 32%),
        radial-gradient(ellipse at 78% 88%, rgba(193, 238, 219, .55), transparent 30%),
        linear-gradient(135deg, #f4fbf4 0%, #e8f6ec 48%, #f7fcf7 100%);
    color: var(--eco-ink);
}
[data-testid="stHeader"] {
    background: rgba(244, 251, 244, .88);
}
[data-testid="stMain"] { color: var(--eco-ink); }
.main .block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}
[data-testid="stImage"] img {
    border-radius: 20px;
    border: 1px solid #cce8d6;
    box-shadow: 0 12px 30px rgba(31, 100, 62, .12);
}
.main-title {
    display: inline-block;
    padding: .65rem 1.2rem .65rem 0;
    color: #11683d;
    font-size: clamp(2.4rem, 5vw, 3.5rem);
    font-weight: 850;
    letter-spacing: -1.5px;
    line-height: 1.12;
    text-shadow: 0 5px 22px rgba(27, 126, 72, .12);
}
.subtitle {
    color: #426b57;
    font-size: 1.08rem;
    margin-top: .45rem;
    font-weight: 550;
}
h1, h2, h3, h4, p, label,
[data-testid="stMarkdownContainer"],
[data-testid="stCaptionContainer"] {
    color: var(--eco-ink);
}
h1, h2, h3 { letter-spacing: -.4px; }
[data-testid="stCaptionContainer"], .stCaption {
    color: var(--eco-muted) !important;
}
div[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(255,255,255,.96), rgba(225,246,232,.96));
    padding: 1.15rem 1.25rem;
    border-radius: 20px;
    border: 1px solid #c6e6d1;
    box-shadow: 0 10px 28px rgba(31, 100, 62, .09);
}
div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
    color: #456b56 !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #126c40 !important;
    font-weight: 850;
}
[data-testid="stSidebar"] {
    background:
        radial-gradient(circle at 15% 5%, rgba(139, 220, 161, .32), transparent 34%),
        linear-gradient(180deg, #e3f5e8 0%, #d5efdf 100%);
    border-right: 1px solid #bfdfca;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #174a31 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap: .42rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(255,255,255,.58);
    border: 1px solid rgba(35, 125, 72, .10);
    border-radius: 12px;
    padding: .48rem .62rem;
    transition: .2s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #ffffff;
    border-color: #8dcba1;
    box-shadow: 0 4px 12px rgba(31, 100, 62, .08);
}
.stButton > button, .stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #219653, #087443);
    color: #ffffff !important;
    border: 0;
    border-radius: 12px;
    font-weight: 750;
    padding: .58rem 1rem;
    box-shadow: 0 7px 18px rgba(21, 126, 68, .18);
    transition: transform .18s ease, filter .18s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    filter: brightness(1.08);
    transform: translateY(-2px);
}
.stTextInput input, .stNumberInput input, .stTextArea textarea,
[data-baseweb="select"] > div, [data-testid="stDateInput"] input {
    background: #ffffff !important;
    color: #173b2e !important;
    border: 1px solid #b9dcc5 !important;
    border-radius: 10px !important;
}
input::placeholder, textarea::placeholder { color: #718b7c !important; }
[data-testid="stFileUploader"], [data-testid="stCameraInput"] {
    background: rgba(255,255,255,.76);
    border: 1px dashed #83bd96;
    border-radius: 16px;
    padding: .7rem;
}
[data-testid="stExpander"] {
    background: rgba(255,255,255,.78);
    border: 1px solid #cce8d6;
    border-radius: 14px;
}
[data-testid="stAlert"] { border-radius: 13px; }
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid #cce8d6;
    border-radius: 12px;
    overflow: hidden;
}
hr { border-color: #c6e3cf; }
footer { visibility: hidden; }

/* Dashboard feature cards */
.eco-stat-card {
    min-height: 126px; padding: 18px 20px; border-radius: 20px;
    border: 1px solid rgba(40,130,75,.16);
    box-shadow: 0 10px 25px rgba(30,90,55,.08);
    display: flex; align-items: center; gap: 15px;
    margin-bottom: 10px;
}
.eco-stat-icon {
    width: 56px; height: 56px; border-radius: 18px;
    display:flex; align-items:center; justify-content:center;
    font-size: 29px; flex-shrink:0; background:rgba(255,255,255,.72);
}
.eco-stat-label {font-size: .92rem; color:#456b56; font-weight:650; margin-bottom:5px;}
.eco-stat-value {font-size: clamp(1.45rem,2.4vw,2rem); color:#143f2b; font-weight:850; line-height:1.12;}
.eco-stat-note {font-size:.78rem; color:#62816e; margin-top:5px;}
.eco-panel {
    background:rgba(255,255,255,.88); border:1px solid #d4eadb;
    border-radius:20px; padding:20px 22px; min-height:245px;
    box-shadow:0 9px 24px rgba(30,90,55,.07); margin-bottom:12px;
}
.eco-panel-title {font-size:1.18rem; font-weight:800; color:#173f2d; margin-bottom:17px;}
.eco-bar-row {display:grid; grid-template-columns:100px 1fr 42px; gap:10px; align-items:center; margin:13px 0; color:#315844; font-size:.9rem;}
.eco-bar-track {height:12px; background:#e8f3eb; border-radius:99px; overflow:hidden;}
.eco-bar-fill {height:100%; border-radius:99px;}
.eco-activity {display:flex; align-items:center; gap:12px; padding:11px 0; border-bottom:1px solid #edf4ef; color:#244a35;}
.eco-activity:last-child {border-bottom:0;}
.eco-activity-icon {width:36px;height:36px;border-radius:12px;background:#e5f6e9;display:flex;align-items:center;justify-content:center;font-size:18px;}
.eco-activity-main {font-weight:700; font-size:.9rem;}
.eco-activity-sub {font-size:.76rem;color:#668171;margin-top:3px;}
.eco-impact-number {font-size:1.75rem;font-weight:850;color:#137442;margin:5px 0;}
.eco-impact-caption {font-size:.82rem;color:#5b7867;}
.eco-quick-card {background:linear-gradient(145deg,#f0fbf2,#e0f4e6);border:1px solid #d1ead8;border-radius:16px;padding:16px 12px;text-align:center;min-height:120px;}
.eco-quick-icon {font-size:28px;margin-bottom:7px;}
.eco-quick-title {font-weight:800;color:#1a5735;font-size:.92rem;}
.eco-quick-desc {font-size:.75rem;color:#63806e;margin-top:4px;}
.eco-banner-note {background:linear-gradient(110deg,#0b6840,#39a85e);color:white;border-radius:18px;padding:18px 22px;margin:10px 0 18px;font-weight:700;box-shadow:0 9px 22px rgba(20,110,60,.16);}
.eco-banner-note span {color:#e0ff9c;}

/* =====================================
   RESPONSIVE DESIGN - ECOSORTAI
===================================== */

/* Tablet screens */
@media screen and (max-width: 1024px) {
    .main .block-container {
        padding-left: 1.5rem;
        padding-right: 1.5rem;
        padding-top: 1.5rem;
    }

    .main-title {
        font-size: 2.5rem;
    }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap;
    }
}

/* Mobile screens */
@media screen and (max-width: 768px) {

    .main .block-container {
        padding: 1rem 0.8rem 2rem 0.8rem;
    }

    .main-title {
        font-size: 2rem;
        letter-spacing: -0.8px;
        line-height: 1.2;
    }

    .subtitle {
        font-size: 0.95rem;
    }

    /* Stack columns vertically */
    [data-testid="stHorizontalBlock"] {
        flex-direction: column;
        gap: 0.8rem;
    }

    [data-testid="column"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 0 !important;
    }

    /* Full-width buttons */
    .stButton > button {
        width: 100%;
        min-height: 44px;
        font-size: 15px;
    }

    /* Responsive images */
    [data-testid="stImage"] img {
        width: 100%;
        height: auto;
        border-radius: 14px;
    }

    /* Responsive input fields */
    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox div {
        font-size: 16px;
    }

    /* Tables */
    [data-testid="stDataFrame"] {
        overflow-x: auto;
    }

    /* Reduce unnecessary spacing */
    h1 {
        font-size: 1.8rem !important;
    }

    h2 {
        font-size: 1.5rem !important;
    }

    h3 {
        font-size: 1.2rem !important;
    }
}

/* Small mobile screens */
@media screen and (max-width: 480px) {

    .main .block-container {
        padding-left: 0.6rem;
        padding-right: 0.6rem;
    }

    .main-title {
        font-size: 1.7rem;
    }

    .stButton > button {
        min-height: 46px;
    }
}


/* ================= MOBILE RESPONSIVE DESIGN ================= */

/* Tablets and mobile phones */
@media screen and (max-width: 768px) {

    /* Main page spacing */
    .main .block-container {
        padding: 1rem 0.8rem 2rem 0.8rem !important;
        max-width: 100% !important;
    }

    /* Responsive headings */
    .main-title {
        font-size: 2rem !important;
        letter-spacing: -0.8px;
    }

    .subtitle {
        font-size: 0.95rem !important;
    }

    h1 {
        font-size: 1.7rem !important;
    }

    h2 {
        font-size: 1.4rem !important;
    }

    h3 {
        font-size: 1.2rem !important;
    }

    /* Stack columns vertically on mobile */
    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.8rem !important;
    }

    [data-testid="column"] {
        width: 100% !important;
        min-width: 100% !important;
        flex: 1 1 100% !important;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        padding: 0.8rem !important;
        border-radius: 14px !important;
    }

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        width: 100% !important;
        min-height: 44px;
        font-size: 0.95rem !important;
    }

    /* Images */
    [data-testid="stImage"] img {
        max-width: 100% !important;
        height: auto !important;
        border-radius: 14px !important;
    }

    /* File uploader and camera */
    [data-testid="stFileUploader"],
    [data-testid="stCameraInput"] {
        padding: 0.5rem !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        width: 85vw !important;
        max-width: 320px !important;
    }

    /* Tables and dataframes */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        max-width: 100% !important;
        overflow-x: auto !important;
    }

    /* Form fields */
    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea {
        font-size: 16px !important;
    }

    /* Dashboard cards */
    .eco-stat-card {
        min-height: auto !important;
        padding: 14px !important;
        gap: 10px !important;
    }

    .eco-stat-icon {
        width: 45px !important;
        height: 45px !important;
        font-size: 23px !important;
    }

    /* Prevent horizontal overflow */
    .stApp {
        overflow-x: hidden !important;
    }
}

/* Extra-small phones */
@media screen and (max-width: 480px) {

    .main .block-container {
        padding-left: 0.6rem !important;
        padding-right: 0.6rem !important;
    }

    .main-title {
        font-size: 1.7rem !important;
    }

    div[data-testid="stMetric"] {
        padding: 0.65rem !important;
    }

    [data-testid="stMarkdownContainer"] {
        overflow-wrap: anywhere;
    }
}

@media (max-width: 768px) {
    .main .block-container {
        padding: 1rem 0.6rem !important;
        max-width: 100% !important;
    }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 12px !important;
    }

    [data-testid="column"] {
        min-width: 100% !important;
        width: 100% !important;
    }

    [data-testid="stImage"] img {
        width: 100% !important;
        height: auto !important;
    }

    .stButton button,
    .stDownloadButton button {
        width: 100% !important;
        min-height: 44px !important;
    }

    .eco-panel {
        padding: 14px !important;
        min-height: auto !important;
    }

    [data-testid="stDataFrame"] {
        overflow-x: auto !important;
    }
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
st.sidebar.title("♻️ EcoSortAI")
st.sidebar.caption("AI-Powered Smart Waste Management")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "YOLO Multi-Object Detection",
        "Waste Detection",
        "Prediction History",
        "Analytics",
        "Environmental Impact",
        "Eco Rewards",
        "Recycling Locator",
        "AI Recycling Assistant",
        "Waste Guide",
        "About Project"
    ]
)

st.sidebar.divider()
st.sidebar.info(
    "Identify waste, understand its category, "
    "and learn responsible disposal methods."
)

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    # Local nature-themed hero banner
    from pathlib import Path
    from collections import Counter
    from datetime import datetime
    import html

    hero_banner = Path(__file__).parent / "assets" / "ecosortai_hero_banner.png"
    if hero_banner.exists():
        st.image(str(hero_banner), use_container_width=True)
    else:
        st.markdown('<div class="main-title">♻️ EcoSortAI</div>', unsafe_allow_html=True)
        st.markdown('<div class="subtitle">Smart Waste Management for a Sustainable Future</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="eco-banner-note">🌿 Small actions, <span>big impact</span> — '
        'identify waste, recycle responsibly, and help build a cleaner tomorrow.</div>',
        unsafe_allow_html=True
    )

    # Use saved application records; no sample or fabricated statistics.
    records = get_predictions()
    total = len(records)
    category_counts = Counter(record[1].title() for record in records)
    most_detected = max(category_counts, key=category_counts.get) if category_counts else "—"
    eco_points = get_total_points()

    def stat_card(icon, label, value, note, background):
        return (
            f'<div class="eco-stat-card" style="background:{background};">'
            f'<div class="eco-stat-icon">{icon}</div><div>'
            f'<div class="eco-stat-label">{html.escape(str(label))}</div>'
            f'<div class="eco-stat-value">{html.escape(str(value))}</div>'
            f'<div class="eco-stat-note">{html.escape(str(note))}</div>'
            '</div></div>'
        )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(stat_card("📷", "Images Analyzed", total, "Total saved predictions", "linear-gradient(135deg,#dcfce7,#baf0cc)"), unsafe_allow_html=True)
    with m2:
        st.markdown(stat_card("♻️", "Waste Categories", 6, "Supported by the classifier", "linear-gradient(135deg,#d8fbef,#b7f0df)"), unsafe_allow_html=True)
    with m3:
        st.markdown(stat_card("🧴", "Most Detected", most_detected, f"{category_counts.get(most_detected, 0) if category_counts else 0} saved detections", "linear-gradient(135deg,#fff3d4,#ffe5a3)"), unsafe_allow_html=True)
    with m4:
        st.markdown(stat_card("⭐", "Eco Points", eco_points, "Points earned from successful scans", "linear-gradient(135deg,#eefbd7,#d8f4ad)"), unsafe_allow_html=True)

    left, right = st.columns([1, 1.25], gap="large")

    # Category distribution panel
    with left:
        st.markdown('<div class="eco-panel"><div class="eco-panel-title">📊 Waste Category Distribution</div>', unsafe_allow_html=True)
        if category_counts:
            palette = {
                "Plastic": "#2498e8", "Paper": "#45b96a", "Metal": "#f59e0b",
                "Glass": "#9561d8", "Cardboard": "#16aaa6", "Trash": "#8b9aa3"
            }
            for category, count in category_counts.most_common():
                pct = (count / total) * 100 if total else 0
                color = palette.get(category, "#6aab7d")
                safe_category = html.escape(category)
                st.markdown(
                    f'<div class="eco-bar-row"><div>{safe_category}</div>'
                    f'<div class="eco-bar-track"><div class="eco-bar-fill" style="width:{pct:.1f}%;background:{color};"></div></div>'
                    f'<div style="text-align:right;font-weight:750;">{count}</div></div>',
                    unsafe_allow_html=True
                )
            st.markdown(f'<div class="eco-activity-sub" style="margin-top:16px;">{total} saved image predictions across {len(category_counts)} detected categories.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<p style="color:#668171;">Your category chart will appear here after your first waste image analysis.</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Environmental impact panel: based only on manually recorded recycled weights.
    with right:
        impact_totals = get_impact_summary()
        recorded_total = sum(impact_totals.values()) if impact_totals else 0
        recyclable_names = ["Cardboard", "Glass", "Metal", "Paper", "Plastic"]
        recyclable_weight = sum(impact_totals.get(name, 0) for name in recyclable_names) if impact_totals else 0
        co2_estimate = recyclable_weight * CO2_FACTOR_KG_PER_KG
        st.markdown('<div class="eco-panel"><div class="eco-panel-title">🌍 Environmental Impact</div>', unsafe_allow_html=True)
        i1, i2, i3 = st.columns(3)
        with i1:
            st.markdown(f'<div style="text-align:center;padding:10px 2px;"><div style="font-size:30px;">☁️</div><div class="eco-impact-number">{co2_estimate:.2f} kg</div><div class="eco-impact-caption">Estimated CO₂e avoided</div></div>', unsafe_allow_html=True)
        with i2:
            st.markdown(f'<div style="text-align:center;padding:10px 2px;border-left:1px solid #dcebe0;border-right:1px solid #dcebe0;"><div style="font-size:30px;">♻️</div><div class="eco-impact-number">{recyclable_weight:.2f} kg</div><div class="eco-impact-caption">Recorded recyclables</div></div>', unsafe_allow_html=True)
        with i3:
            st.markdown(f'<div style="text-align:center;padding:10px 2px;"><div style="font-size:30px;">⚖️</div><div class="eco-impact-number">{recorded_total:.2f} kg</div><div class="eco-impact-caption">Total recorded waste</div></div>', unsafe_allow_html=True)
        st.markdown('<div class="eco-banner-note" style="margin:12px 0 0;text-align:center;padding:12px;">🌱 Every correctly sorted item is a step toward a greener planet!</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.caption("Impact estimates use only weights you entered in Environmental Impact. CO₂e is illustrative, not a verified personal saving.")

    # Recent activity and quick navigation guide
    recent_col, quick_col = st.columns([1.15, 1], gap="large")
    with recent_col:
        st.markdown('<div class="eco-panel"><div class="eco-panel-title">🕒 Recent Detection Activity</div>', unsafe_allow_html=True)
        if records:
            for record in records[:4]:
                _, category, confidence, date_value = record
                safe_cat = html.escape(str(category).title())
                safe_date = html.escape(str(date_value))
                st.markdown(
                    f'<div class="eco-activity"><div class="eco-activity-icon">♻️</div>'
                    f'<div><div class="eco-activity-main">{safe_cat} detected · {float(confidence):.1f}% confidence</div>'
                    f'<div class="eco-activity-sub">{safe_date}</div></div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown('<p style="color:#668171;">No detections yet. Your latest scans will appear here.</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with quick_col:
        st.markdown('<div class="eco-panel"><div class="eco-panel-title">⚡ Explore EcoSortAI</div>', unsafe_allow_html=True)
        q1, q2 = st.columns(2)
        with q1:
            st.markdown('<div class="eco-quick-card"><div class="eco-quick-icon">📸</div><div class="eco-quick-title">Waste Detection</div><div class="eco-quick-desc">Upload or capture a waste image</div></div>', unsafe_allow_html=True)
            st.markdown('<div class="eco-quick-card" style="margin-top:10px;"><div class="eco-quick-icon">🤖</div><div class="eco-quick-title">AI Recycling Assistant</div><div class="eco-quick-desc">Ask questions about recycling</div></div>', unsafe_allow_html=True)
        with q2:
            st.markdown('<div class="eco-quick-card"><div class="eco-quick-icon">🏆</div><div class="eco-quick-title">Eco Rewards</div><div class="eco-quick-desc">View your earned points</div></div>', unsafe_allow_html=True)
            st.markdown('<div class="eco-quick-card" style="margin-top:10px;"><div class="eco-quick-icon">📍</div><div class="eco-quick-title">Recycling Locator</div><div class="eco-quick-desc">Find nearby recycling centres</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(
        '<div style="text-align:center;padding:16px;color:#3e7654;font-weight:750;">'
        '🌿 Reduce · Reuse · Recycle · Reimagine — Together for a cleaner tomorrow 🌿</div>',
        unsafe_allow_html=True
    )


# ---------------- WASTE DETECTION ----------------

# ---------------- YOLO MULTI-OBJECT DETECTION ----------------
elif page == "YOLO Multi-Object Detection":

    st.title("YOLO Multi-Object Waste Detection")

    st.write(
        "Detect multiple waste objects in a single image "
        "using YOLO11n."
    )

    input_method = st.radio(
        "Choose image source",
        ["Upload Image", "Use Camera"],
        horizontal=True,
        key="yolo_input_method"
    )

    if input_method == "Upload Image":
        uploaded_image = st.file_uploader(
            "Upload waste image",
            type=["jpg", "jpeg", "png"],
            key="yolo_upload"
        )
    else:
        uploaded_image = st.camera_input(
            "Capture waste image",
            key="yolo_camera"
        )

    confidence_threshold = st.slider(
        "Detection confidence threshold",
        min_value=0.10,
        max_value=0.90,
        value=0.25,
        step=0.05
    )

    if uploaded_image is not None:

        image = Image.open(uploaded_image).convert("RGB")

        st.image(
            image,
            caption="Input Image",
            width="stretch"
        )

        if st.button(
            "Detect Multiple Waste Objects",
            type="primary",
            key="run_yolo_detection"
        ):

            try:
                from services.yolo_detector import detect_multiple_waste

                with st.spinner("Detecting waste objects..."):

                    annotated_image, detections = detect_multiple_waste(
                        image,
                        confidence=confidence_threshold
                    )

                    st.session_state.yolo_detections = detections
                    st.session_state.yolo_annotated = annotated_image

            except Exception as error:
                st.error(f"YOLO detection failed: {error}")

    if "yolo_detections" in st.session_state:

        detections = st.session_state.yolo_detections

        st.divider()
        st.subheader("Detection Results")

        if detections:

            st.image(
                st.session_state.yolo_annotated,
                caption="Detected Waste Objects",
                width="stretch"
            )

            st.metric("Total Objects Detected", len(detections))

            counts = {}

            for item in detections:
                category = item["class"]
                counts[category] = counts.get(category, 0) + 1

            st.subheader("Waste Category Counts")

            for category, count in counts.items():
                st.write(f"**{category.title()}**: {count}")
            st.subheader("♻️ Smart Disposal Recommendations")

            for category in counts:
                recommendation = get_disposal_recommendation(category)
 
                st.markdown(f"**{category.replace('_', ' ').title()}**")
                st.write(f"🗑️ Recommended Bin: {recommendation['bin']}")
                st.info(recommendation['advice'])

            st.subheader("Individual Detection Details")

            st.dataframe(
                detections,
                use_container_width=True
            )

        else:
            st.warning(
                "No waste objects detected. Try another image "
                "or lower the confidence threshold."
            )
elif page == "Waste Detection":
    st.title("🔍 Waste Detection")
    st.write("Upload a waste image or capture one using your webcam.")
    model_choice = st.selectbox(
        "Choose Waste Detection Model",
        ["17-class", "6-class"],
        index=0
        )


    input_method = st.radio(
        "Choose image source",
        ["Upload Image", "Use Camera"],
        horizontal=True
    )

    uploaded_image = None

    if input_method == "Upload Image":
        uploaded_image = st.file_uploader(
            "Choose an image",
            type=["jpg", "jpeg", "png"]
        )
    else:
        uploaded_image = st.camera_input("Capture waste image")

    if uploaded_image is not None:

        image = Image.open(uploaded_image).convert("RGB")

        col1, col2 = st.columns(2)

        with col1:
            st.image(
                image,
                caption="Selected Waste Image",
                width="stretch"
            )

        with col2:
            st.subheader("Ready for Analysis")
            st.write("Your image is ready.")

            analyze = st.button(
                "🔍 Analyze Waste Image",
                type="primary",
                width="stretch"
            )

        
        if analyze:
            with st.spinner(f"Analyzing image using {model_choice} MobileNetV2..."):
                try:
                    result = predict_waste(image, model_type=model_choice)

                    save_prediction(
                        result["category"],
                        result["confidence"]
                    )

                    award_points(
                        10,
                        "Successful waste image scan"
                    )

                    st.session_state.last_result = result

                except Exception as error:
                    st.error(f"Prediction failed: {error}")
                    result = None

            if result is not None:
                st.session_state.last_result = result


        result = st.session_state.last_result

        if result is not None:

            st.divider()
            st.subheader("🎯 Prediction Result")

            result_col1, result_col2 = st.columns(2)

            with result_col1:
                st.success(
                    f"Detected Category: **{result['category'].title()}**"
                )

            with result_col2:
                confidence = result["confidence"]
                st.metric("Model Confidence", f"{confidence:.2f}%")
                st.progress(min(confidence / 100, 1.0))

            if confidence < 60:
                st.warning(
                    "The model is uncertain. Try a clearer image "
                    "with one main waste object."
                )
            else:
                st.info(
                    "This is the model's predicted category. "
                    "Confidence does not guarantee correctness."
                )

            st.divider()
            st.subheader("🌱 Waste Management Recommendations")

            recommendation = result["recommendation"]

            r1, r2 = st.columns(2)

            with r1:
                st.markdown("### 🗑️ Disposal Method")
                st.write(recommendation["disposal"])

                st.markdown("### ♻️ Recycling")
                st.write(recommendation["recycling"])

            with r2:
                st.markdown("### 🔄 Reuse Suggestions")
                st.write(recommendation["reuse"])

                st.markdown("### 🌍 Eco-Friendly Tip")
                st.write(recommendation["tip"])

            st.divider()
            st.subheader("📊 Alternative Predictions")

            predictions = result["top_predictions"]

            chart_data = {
                item["category"].title(): item["confidence"]
                for item in predictions
            }

            st.bar_chart(chart_data)

            with st.expander("View prediction details"):
                for item in predictions:
                    st.write(
                        f"**{item['category'].title()}** — "
                        f"{item['confidence']:.2f}%"
                    )

            st.caption(
                "Follow your local waste collection and recycling rules."
            )

    else:
        st.info("Upload or capture a waste image to begin.")

# ---------------- PREDICTION HISTORY ----------------

elif page == "Prediction History":

    st.title("📊 Prediction History")
    st.write("All your permanently saved predictions.")

    records = get_predictions()

    st.metric("Total Predictions", len(records))

    if records:

        for record in records:
            prediction_id, category, confidence, date = record

            with st.expander(
                f"{category.title()} — {confidence:.2f}%"
            ):
                st.write("Date:", date)
                st.write("Category:", category.title())
                st.write("Confidence:", f"{confidence:.2f}%")

                if st.button(
                    "Delete Record",
                    key=f"delete_{prediction_id}"
                ):
                    delete_prediction(prediction_id)
                    st.rerun()

        if st.button("Clear All History"):
            clear_history()
            st.rerun()

    else:
        st.info("No saved predictions yet.")


# ---------------- ANALYTICS ----------------

elif page == "Analytics":

    import csv
    import io
    from collections import Counter

    st.title("📈 Waste Analytics")
    st.write("Analyze your saved waste detection predictions.")

    records = get_predictions()

    if records:

        categories = Counter(record[1].title() for record in records)

        total = len(records)
        average_confidence = sum(
            record[2] for record in records
        ) / total

        most_detected = categories.most_common(1)[0]
        least_detected = min(
            categories.items(), key=lambda item: item[1]
        )

        # Summary metrics
        c1, c2, c3 = st.columns(3)

        c1.metric("Total Predictions", total)
        c2.metric(
            "Average Confidence",
            f"{average_confidence:.2f}%"
        )
        c3.metric("Categories Detected", len(categories))

        st.divider()

        # Category distribution
        st.subheader("♻️ Category Distribution")

        st.bar_chart(dict(categories))

        st.write(
            f"**Most detected:** {most_detected[0]} "
            f"({most_detected[1]} predictions)"
        )

        st.write(
            f"**Least detected:** {least_detected[0]} "
            f"({least_detected[1]} predictions)"
        )

        st.divider()

        # Confidence analysis
        st.subheader("🎯 Prediction Confidence Analysis")

        high_confidence = sum(
            1 for record in records if record[2] >= 80
        )

        medium_confidence = sum(
            1 for record in records if 60 <= record[2] < 80
        )

        low_confidence = sum(
            1 for record in records if record[2] < 60
        )

        confidence_data = {
            "High (80% and above)": high_confidence,
            "Medium (60–79.99%)": medium_confidence,
            "Low (Below 60%)": low_confidence
        }

        st.bar_chart(confidence_data)

        st.caption(
            "Confidence indicates the model's prediction score, "
            "not a guarantee of correctness."
        )

        st.divider()

        # Daily activity
        st.subheader("📅 Daily Prediction Activity")

        daily_counts = {}

        for record in records:
            date = record[3][:10]
            daily_counts[date] = daily_counts.get(date, 0) + 1

        daily_counts = dict(sorted(daily_counts.items()))

        st.line_chart(daily_counts)

        st.divider()

        # CSV download
        st.subheader("📥 Download Analytics Report")

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "ID", "Category", "Confidence (%)", "Date"
        ])

        for record in records:
            writer.writerow(record)

        st.download_button(
            "Download CSV Report",
            data=output.getvalue(),
            file_name="ecosortai_analytics.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "No prediction records available. "
            "Analyze some waste images to generate analytics."
        )

# ---------------- ECO REWARDS ----------------

elif page == "Eco Rewards":

    st.title("🏆 Eco Rewards")
    st.write("Earn points by identifying waste and supporting better segregation.")

    total_points = get_total_points()
    reward_history = get_reward_history()

    # Reward summary
    col1, col2, col3 = st.columns(3)

    col1.metric("🌱 Total Eco Points", total_points)
    col2.metric("📷 Successful Scans", get_prediction_count())
    col3.metric("🏅 Achievements", sum([
        get_prediction_count() >= 1,
        get_prediction_count() >= 10,
        get_prediction_count() >= 50,
        get_prediction_count() >= 100
    ]))

    st.divider()

    # Achievement badges
    st.subheader("🏅 Your Achievements")

    scan_count = get_prediction_count()

    achievements = [
        ("🌱 First Scan", 1),
        ("♻️ Eco Beginner", 10),
        ("🌍 Eco Explorer", 50),
        ("🏆 Eco Champion", 100)
    ]

    for title, required in achievements:

        if scan_count >= required:
            st.success(f"Unlocked: {title}")
        else:
            st.info(
                f"🔒 {title} — "
                f"{required - scan_count} more scans needed"
            )

    st.divider()

    # Points progress
    st.subheader("🎯 Next Achievement")

    next_target = next(
        (target for _, target in achievements if scan_count < target),
        None
    )

    if next_target:
        progress = min(scan_count / next_target, 1.0)

        st.progress(progress)

        st.write(
            f"{scan_count} / {next_target} scans completed"
        )
    else:
        st.success("Congratulations! You unlocked every scan achievement.")

    st.divider()

    # Reward history
    st.subheader("📜 Reward History")

    if reward_history:

        for points, reason, reward_date in reward_history[:10]:

            st.write(
                f"🌱 **+{points} points** — {reason} "
                f"({reward_date})"
            )

    else:
        st.info("No rewards earned yet. Analyze a waste image to earn points!")

    st.divider()

    st.caption("Each successful waste image scan earns 10 Eco Points.")

# ---------------- WASTE GUIDE ----------------

# ---------------- AI RECYCLING ASSISTANT ----------------

elif page == "AI Recycling Assistant":

    from streamlit_mic_recorder import speech_to_text
    from gtts import gTTS
    from io import BytesIO
    from langdetect import detect, LangDetectException

    st.title("🤖 AI Recycling Assistant")

    st.write(
        "Ask EcoSortAI anything about waste classification, "
        "recycling, disposal and environmental protection."
    )

    # Supported languages
    LANGUAGES = {
        "English": {"speech": "en-IN", "tts": "en"},
        "Kannada": {"speech": "kn-IN", "tts": "kn"},
        "Hindi": {"speech": "hi-IN", "tts": "hi"},
        "Tamil": {"speech": "ta-IN", "tts": "ta"},
        "Telugu": {"speech": "te-IN", "tts": "te"}
    }

        # Language selection
    default_language = st.session_state.get(
        "detected_language",
        "English"
    )

    language_options = list(LANGUAGES.keys())

    selected_language = st.selectbox(
        "🌐 Select Your Language",
        language_options,
        index=language_options.index(default_language)
    )

    # Initialize voice draft
    if "voice_draft" not in st.session_state:
        st.session_state.voice_draft = ""

    # Voice input
    st.subheader("🎙️ Voice Question")

    voice_text = speech_to_text(
        language=LANGUAGES[selected_language]["speech"],
        start_prompt="🎙️ Start Speaking",
        stop_prompt="⏹️ Stop Recording",
        just_once=True,
        use_container_width=True,
        key="ecosort_voice_input"
    )

    if voice_text:
        st.session_state.voice_draft = voice_text        
        try:
            detected_language = detect(voice_text)

            language_codes = {
                "en": "English",
                "kn": "Kannada",
                "hi": "Hindi",
                "ta": "Tamil",
                "te": "Telugu"
            }

            detected_name = language_codes.get(
                detected_language,
                "English"
            )

            st.session_state.detected_language = detected_name

            st.success(
                f"🌐 Detected Language: {detected_name}"
            )

        except LangDetectException:
            st.warning("Could not detect the language. Please try again.")

    # Allow user to review recognized speech
    voice_draft = st.text_area(
        "Review or edit your voice question:",
        key="voice_draft"
    )

    send_voice = st.button("📨 Send Voice Question")

    # Initialize chat history
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Display previous messages
    for message in st.session_state.chat_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Normal text input
    typed_message = st.chat_input(
        "Type your recycling question here..."
    )

    # Choose submitted message
    user_message = None

    if typed_message:
        user_message = typed_message

    elif send_voice and voice_draft.strip():
        user_message = voice_draft.strip()
        st.session_state.voice_draft = ""

    # Generate chatbot response
    if user_message:

        st.session_state.chat_messages.append({
            "role": "user",
            "content": user_message
        })

        with st.chat_message("user"):
            st.markdown(user_message)

        with st.chat_message("assistant"):

            with st.spinner("EcoSortAI is thinking..."):

                response = get_chatbot_response(
                    user_message,
                    language=selected_language
                )

                st.markdown(response)

                # Generate spoken response
                try:
                    audio_buffer = BytesIO()

                    tts = gTTS(
                        text=response,
                        lang=LANGUAGES[selected_language]["tts"]
                    )

                    tts.write_to_fp(audio_buffer)

                    st.audio(
                        audio_buffer.getvalue(),
                        format="audio/mp3"
                    )

                except Exception as error:
                    st.warning(
                        f"Voice playback unavailable: {error}"
                    )

        # Save assistant response
        st.session_state.chat_messages.append({
            "role": "assistant",
            "content": response
        })

    # Clear conversation
    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_messages = []
        st.session_state.voice_draft = ""
        st.rerun()

    st.caption(
        "EcoSortAI AI Assistant is powered by Google Gemini."
    )

# ---------------- RECYCLING LOCATOR ----------------

elif page == "Recycling Locator":

    st.title("🗺️ Recycling Centre Locator")

    st.write(
        "Find recycling centres near you using your "
        "current location or search for a city."
    )

    st.subheader("📍 Find Using Current Location")

    location = streamlit_geolocation()

    if isinstance(location, dict):
        latitude = location.get("latitude")
        longitude = location.get("longitude")

        if latitude is not None and longitude is not None:
            st.session_state.locator_coordinates = (
                latitude,
                longitude
            )

    st.divider()

    st.subheader("🔎 Search by City or PIN Code")

    with st.form("manual_location_form"):

        place = st.text_input(
            "Enter your city or PIN code",
            placeholder="Example: Bengaluru or 560001"
        )

        search_clicked = st.form_submit_button(
            "Search Location"
        )

    if search_clicked:

        if place.strip():

            coordinates = get_coordinates(place.strip())

            if coordinates:
                st.session_state.locator_coordinates = coordinates
                st.success(f"Location found: {place}")
            else:
                st.error("Location not found. Try another city or PIN code.")

        else:
            st.warning("Please enter a city or PIN code.")

    coordinates = st.session_state.get(
        "locator_coordinates"
    )

    if coordinates:

        latitude, longitude = coordinates

        st.success("Location available!")

        st.write("Searching within 30 km...")

        try:

            centres = find_recycling_centres(
                latitude,
                longitude,
                radius=30000
            )

            map_object = folium.Map(
                location=[latitude, longitude],
                zoom_start=13
            )

            folium.Marker(
                [latitude, longitude],
                popup="Your Location",
                tooltip="Your Location",
                icon=folium.Icon(color="blue")
            ).add_to(map_object)

            for centre in centres:

                folium.Marker(
                    [
                        centre["latitude"],
                        centre["longitude"]
                    ],
                    popup=(
                        f"<b>{centre['name']}</b><br>"
                        f"{centre['address']}"
                    ),
                    tooltip=centre["name"],
                    icon=folium.Icon(
                        color="green",
                        icon="recycle",
                        prefix="fa"
                    )
                ).add_to(map_object)

            st.subheader("📌 Nearby Recycling Centres")

            st_folium(
                map_object,
                width=700,
                height=450,
                key="recycling_map"
            )

            st.write(f"Found {len(centres)} mapped centres.")

            if centres:

                for index, centre in enumerate(centres, 1):

                    st.markdown(f"### {index}. {centre['name']}")

                    st.write(
                        f"**Address:** {centre['address']}"
                    )

                    st.write(
                        f"**Opening Hours:** "
                        f"{centre['opening_hours']}"
                    )

                    st.write(
                        f"**Accepted Materials:** "
                        f"{centre['accepted_materials']}"
                    )

                    directions_url = (
                        "https://www.google.com/maps/dir/?api=1"
                        f"&destination={centre['latitude']},"
                        f"{centre['longitude']}"
                    )

                    st.markdown(
                        f"[Get Directions]({directions_url})"
                    )

                    st.divider()

            else:
                st.info(
                    "No mapped recycling centres were found "
                    "within 30 km. Try another location."
                )

        except Exception as error:
            st.error(f"Unable to find centres: {error}")

    else:
        st.info(
            "Click the location button above and allow "
            "browser location access, or search manually."
        )
# ---------------- ENVIRONMENTAL IMPACT ----------------
elif page == "Environmental Impact":

    st.title("🌍 Environmental Impact Tracker")

    st.write(
        "Record the weight of waste that you have actually "
        "recycled or diverted from landfill. EcoSortAI uses "
        "these entries to estimate your environmental impact."
    )

    st.info(
        "Only enter material that was actually recycled or "
        "properly diverted. Previous image scans do not include "
        "weight and are not included in these calculations."
    )

    # Waste weight entry
    st.subheader("➕ Record Recycled Waste")

    with st.form("impact_entry_form"):

        category = st.selectbox(
            "Select waste category",
            [
                "Cardboard",
                "Glass",
                "Metal",
                "Paper",
                "Plastic",
                "Trash"
            ]
        )

        weight = st.number_input(
            "Enter weight (kg)",
            min_value=0.01,
            value=1.0,
            step=0.1
        )

        submitted = st.form_submit_button(
            "Save Waste Record"
        )

        if submitted:
            try:
                save_impact_entry(category, weight)
                st.success("Waste record saved successfully!")
            except Exception as error:
                st.error(f"Unable to save record: {error}")

    st.divider()

    # Retrieve stored records
    impact_entries = get_impact_entries()
    category_totals = get_impact_summary()

    total_recorded = sum(category_totals.values())

    recyclable_weight = sum(
        category_totals.get(name, 0)
        for name in [
            "Cardboard",
            "Glass",
            "Metal",
            "Paper",
            "Plastic"
        ]
    )

    co2_saved = (
        recyclable_weight * CO2_FACTOR_KG_PER_KG
    )

    # Environmental metrics
    st.subheader("🌱 Your Environmental Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Recorded Waste",
        f"{total_recorded:.2f} kg"
    )

    col2.metric(
        "Recorded Recyclables",
        f"{recyclable_weight:.2f} kg"
    )

    col3.metric(
        "Estimated CO₂e Avoided",
        f"{co2_saved:.2f} kg"
    )

    st.caption(
        "CO₂e is an illustrative estimate based on the EPA "
        "mixed-recyclables reference factor. It is not an "
        "India-specific measurement or a verified personal saving."
    )

    st.divider()

    # Category chart
    st.subheader("📊 Waste Category Analysis")

    if category_totals:

        st.bar_chart(category_totals)

        st.subheader("Category-wise Recorded Weight")

        for name, amount in category_totals.items():
            st.write(f"**{name}:** {amount:.2f} kg")

    else:
        st.info(
            "No waste weight records yet. Add your first "
            "record above to see the environmental dashboard."
        )

    st.divider()

    # Record history
    st.subheader("📋 Impact Record History")

    if impact_entries:

        display_records = []

        for entry_id, name, amount, date in impact_entries:
            display_records.append({
                "ID": entry_id,
                "Category": name,
                "Weight (kg)": round(amount, 2),
                "Date": date
            })

        st.dataframe(
            display_records,
            use_container_width=True
        )

        selected_entry = st.selectbox(
            "Select a record to delete",
            impact_entries,
            format_func=lambda item: (
                f"ID {item[0]} - {item[1]} "
                f"({item[2]:.2f} kg)"
            )
        )

        if st.button("Delete Selected Record"):
            delete_impact_entry(selected_entry[0])
            st.success("Record deleted.")
            st.rerun()

        if st.button("Clear All Impact Records"):
            clear_impact_entries()
            st.success("All impact records cleared.")
            st.rerun()

    else:
        st.info("No impact records available yet.")
        
elif page == "Waste Guide":

    st.title("🌍 Waste Category Guide")

    categories = {
        "Cardboard": "Used packaging boxes and cardboard materials. "
                     "Keep them dry and clean before recycling.",
        "Glass": "Glass bottles and jars can often be recycled. "
                 "Handle broken glass carefully.",
        "Metal": "Metal cans and containers can often be recycled. "
                 "Keep them reasonably clean.",
        "Paper": "Newspapers, notebooks and clean paper can be recycled. "
                 "Avoid mixing wet or oily paper.",
        "Plastic": "Plastic bottles and containers may be recyclable "
                   "depending on local collection rules.",
        "Trash": "Mixed or non-recyclable waste should be separated "
                 "according to local waste-management rules."
    }

    for category, description in categories.items():
        with st.expander(f"♻️ {category}"):
            st.write(description)

# ---------------- ABOUT PROJECT ----------------
elif page == "About Project":

    st.title("ℹ️ About EcoSortAI")

    st.write(
        "EcoSortAI is an AI-based waste classification project "
        "designed to support better waste segregation and recycling."
    )

    st.subheader("Technologies Used")

    technologies = [
        "Python",
        "TensorFlow and Keras",
        "MobileNetV2",
        "Streamlit",
        "Pillow",
        "NumPy"
    ]

    for technology in technologies:
        st.write(f"✅ {technology}")

    st.subheader("Supported Waste Categories")

    st.write(
        "Cardboard | Glass | Metal | Paper | Plastic | Trash"
    )

    st.subheader("Project Objective")

    st.write(
        "To make waste identification easier and encourage "
        "responsible waste disposal through image classification."
    )

    st.warning(
        "EcoSortAI provides general waste-management guidance. "
        "Always follow local recycling and disposal regulations."
    )

# ---------------- FOOTER ----------------
st.divider()

st.markdown(
    "<center>♻️ EcoSortAI | Smart Waste Management System"
    "<br>Powered by Python, TensorFlow, MobileNetV2 and Streamlit"
    "</center>",
    unsafe_allow_html=True
)

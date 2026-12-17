"""
app.py
------
Fresh Vision AI - Beginner-Friendly Streamlit Dashboard
Frontend + Clearly Labelled Demo Analysis (No Fake AI Claims)
"""

from html import escape
from pathlib import Path
from PIL import Image, ImageOps, UnidentifiedImageError
import streamlit as st

from demo_analyzer import CATEGORIES, CATEGORY_META, run_demo_analysis
from history_store import (
    BASE_DIR,
    add_history_entry,
    clear_history,
    delete_history_entry,
    load_history,
)


# ---------------------------------------------------------------------------
# Page Configuration (must be the first Streamlit command)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Fresh Vision AI",
    page_icon="🥬",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------------
# Custom Green & White Dashboard Styling
# ---------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
/* Main app background */
.stApp {
    background-color: #F4FAF5;
    color: #16301B;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #DCECDD;
}

/* Hero header banner */
.fv-hero {
    background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 55%, #43A047 100%);
    padding: 1.6rem 2rem;
    border-radius: 18px;
    color: #FFFFFF;
    box-shadow: 0 10px 25px rgba(27, 94, 32, 0.16);
    margin-bottom: 1.25rem;
}

.fv-hero-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.75rem;
}

.fv-hero h1 {
    margin: 0;
    font-size: 2.1rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #FFFFFF;
}

.fv-hero p {
    margin: 0.45rem 0 0 0;
    font-size: 1rem;
    color: #E8F5E9;
}

.fv-demo-pill {
    display: inline-block;
    background-color: rgba(255, 255, 255, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.45);
    color: #FFFFFF;
    padding: 0.35rem 0.85rem;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 700;
    letter-spacing: 0.03em;
}

/* Demo disclaimer banner */
.fv-demo-banner {
    background-color: #FFFDE7;
    border: 1px solid #FFE082;
    border-left: 5px solid #F9A825;
    border-radius: 12px;
    padding: 0.85rem 1.1rem;
    margin-bottom: 1.25rem;
    color: #5D4037;
    font-size: 0.93rem;
}

/* Bordered Streamlit containers styled as crisp white cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #DCECDD !important;
    border-radius: 16px !important;
    padding: 0.4rem 0.6rem;
    box-shadow: 0 4px 14px rgba(27, 94, 32, 0.05);
}

/* White dashboard cards (for pure HTML blocks) */
.fv-card {
    background-color: #FFFFFF;
    border: 1px solid #DCECDD;
    border-radius: 16px;
    padding: 1.25rem 1.35rem;
    box-shadow: 0 4px 14px rgba(27, 94, 32, 0.05);
    margin-bottom: 1rem;
}

.fv-card-title {
    font-size: 1.08rem;
    font-weight: 700;
    color: #1B5E20;
    margin: 0 0 0.75rem 0;
}

/* Category overview cards */
.fv-cat-card {
    background-color: #FFFFFF;
    border: 1px solid #DCECDD;
    border-radius: 14px;
    padding: 0.95rem 1.1rem;
    box-shadow: 0 2px 10px rgba(27, 94, 32, 0.04);
    height: 100%;
}

.fv-badge {
    display: inline-block;
    padding: 0.3rem 0.8rem;
    border-radius: 999px;
    font-size: 0.85rem;
    font-weight: 700;
}

/* Progress bar for demo score */
.fv-score-track {
    width: 100%;
    height: 12px;
    background-color: #E8F5E9;
    border-radius: 999px;
    overflow: hidden;
    margin: 0.45rem 0 0.35rem 0;
}

.fv-score-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.3s ease;
}

/* Small KPI boxes */
.fv-kpi {
    background-color: #FFFFFF;
    border: 1px solid #DCECDD;
    border-radius: 14px;
    padding: 1rem 1.1rem;
    text-align: center;
    box-shadow: 0 2px 8px rgba(27, 94, 32, 0.04);
}

.fv-kpi-num {
    font-size: 1.65rem;
    font-weight: 800;
    color: #1B5E20;
    line-height: 1.2;
}

.fv-kpi-label {
    font-size: 0.84rem;
    color: #4A6B50;
    margin-top: 0.25rem;
    font-weight: 600;
}

/* Subtle info rows */
.fv-meta-row {
    display: flex;
    justify-content: space-between;
    padding: 0.4rem 0;
    border-bottom: 1px dashed #E4EFE5;
    font-size: 0.92rem;
}

.fv-meta-row:last-child {
    border-bottom: none;
}

/* Primary Streamlit button polish */
div.stButton > button[kind="primary"] {
    background-color: #2E7D32;
    border-color: #2E7D32;
    color: #FFFFFF;
    border-radius: 10px;
    font-weight: 600;
}

div.stButton > button[kind="primary"]:hover {
    background-color: #1B5E20;
    border-color: #1B5E20;
}
</style>
"""


PRODUCE_OPTIONS = [
    "Unspecified Produce",
    "Apple",
    "Banana",
    "Tomato",
    "Orange",
    "Mango",
    "Strawberry",
    "Grapes",
    "Spinach / Leafy Greens",
    "Potato",
    "Carrot",
    "Cucumber",
    "Bell Pepper",
    "Other Fruit / Vegetable",
]


def render_hero() -> None:
    """Render the green and white top header."""
    st.markdown(
        """
        <div class="fv-hero">
            <div class="fv-hero-top">
                <div>
                    <h1>🥬 Fresh Vision AI</h1>
                    <p>Fruit &amp; Vegetable Freshness Inspection Dashboard</p>
                </div>
                <span class="fv-demo-pill">DEMO MODE • FRONTEND PROTOTYPE</span>
            </div>
        </div>
        <div class="fv-demo-banner">
            <strong>Demo Notice:</strong> This dashboard currently runs a
            <strong>simulated demo analysis</strong> (simple RGB color statistics or manual UI preview).
            Results shown here are <strong>placeholder outputs for demonstration</strong>, not real AI/ML predictions.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_category_overview() -> None:
    """Render the three freshness category cards."""
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="fv-cat-card">
                <span class="fv-badge" style="background:#E8F5E9; color:#1B5E20; border:1px solid #66BB6A;">
                    Fresh
                </span>
                <p style="margin:0.6rem 0 0 0; font-size:0.9rem; color:#35533A;">
                    Vibrant natural color, firm surface, and minimal dark blemishes (Demo Score: 70–100).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="fv-cat-card">
                <span class="fv-badge" style="background:#FFF8E1; color:#8D4E00; border:1px solid #FFB300;">
                    Moderately Fresh
                </span>
                <p style="margin:0.6rem 0 0 0; font-size:0.9rem; color:#35533A;">
                    Slight dullness or early ripening spots; recommended for near-term use (Demo Score: 45–69).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
            <div class="fv-cat-card">
                <span class="fv-badge" style="background:#FFEBEE; color:#8E0000; border:1px solid #EF5350;">
                    Spoiled
                </span>
                <p style="margin:0.6rem 0 0 0; font-size:0.9rem; color:#35533A;">
                    Heavy darkening, dullness, or possible spoilage signs; inspect closely (Demo Score: 0–44).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_category_badge(category: str) -> str:
    """Return an HTML badge string for Fresh, Moderately Fresh, or Spoiled."""
    meta = CATEGORY_META.get(category, CATEGORY_META["Moderately Fresh"])
    safe_cat = escape(category)
    return (
        f'<span class="fv-badge" '
        f'style="background:{meta["badge_bg"]}; color:{meta["badge_text"]}; '
        f'border:1px solid {meta["badge_border"]};">{safe_cat}</span>'
    )


def render_analyze_page(demo_mode_choice: str, forced_category: str | None) -> None:
    """Main dashboard page for uploading images and viewing demo analysis results."""
    render_category_overview()
    st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

    left_col, right_col = st.columns([1.05, 1.0], gap="large")

    uploaded_image = None
    file_sig = None

    with left_col:
        with st.container(border=True):
            st.markdown(
                '<div class="fv-card-title">📤 Upload Fruit or Vegetable Image</div>',
                unsafe_allow_html=True,
            )

            produce_choice = st.selectbox(
                "Produce Type (Optional Label)",
                PRODUCE_OPTIONS,
                help="Tag the fruit or vegetable you are uploading so it is saved clearly in History.",
            )

            if produce_choice == "Other Fruit / Vegetable":
                custom_name = st.text_input("Enter fruit or vegetable name", placeholder="e.g., Papaya")
                produce_label = custom_name.strip() or "Other Fruit / Vegetable"
            else:
                produce_label = produce_choice

            uploaded_file = st.file_uploader(
                "Choose an image file (JPG, JPEG, PNG, WEBP)",
                type=["jpg", "jpeg", "png", "webp"],
                help="Upload a clear photo of a fruit or vegetable to inspect it in demo mode.",
            )

            if uploaded_file is not None:
                file_sig = (uploaded_file.name, uploaded_file.size)
                if st.session_state.get("last_file_sig") != file_sig:
                    st.session_state["last_file_sig"] = file_sig
                    st.session_state["latest_result"] = None

                try:
                    uploaded_image = ImageOps.exif_transpose(Image.open(uploaded_file))
                    st.image(
                        uploaded_image,
                        caption=f"Uploaded: {uploaded_file.name} ({uploaded_image.width} × {uploaded_image.height} px)",
                        width="stretch",
                    )
                    file_kb = round(uploaded_file.size / 1024, 1)
                    st.caption(f"Image loaded • Format: {uploaded_image.format or 'Image'} • Size: {file_kb} KB")
                except UnidentifiedImageError:
                    st.error("Could not read this file as a valid image. Please upload a PNG, JPG, or WEBP photo.")
                    uploaded_image = None
            else:
                st.info("Upload a fruit or vegetable photo above to preview it here.")

    with right_col:
        with st.container(border=True):
            st.markdown(
                '<div class="fv-card-title">🧪 Analysis Results (Demo Mode)</div>',
                unsafe_allow_html=True,
            )

            if uploaded_image is None:
                st.markdown(
                    """
                    <p style="color:#4A6B50; margin-bottom:0.5rem;">
                        No image analyzed yet. Once you upload a fruit or vegetable image on the left,
                        click <strong>Run Demo Analysis</strong> to see the simulated result card and save it to History.
                    </p>
                    <p style="color:#607D66; font-size:0.88rem; margin:0;">
                        Categories supported: <strong>Fresh</strong>, <strong>Moderately Fresh</strong>, and <strong>Spoiled</strong>.
                    </p>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                run_clicked = st.button(
                    "Run Demo Analysis & Save to History",
                    type="primary",
                    width="stretch",
                )

                if run_clicked:
                    selected_forced = (
                        forced_category
                        if demo_mode_choice == "Manual Category Preview (Test UI)"
                        else None
                    )
                    result = run_demo_analysis(
                        image=uploaded_image,
                        produce_label=produce_label,
                        forced_category=selected_forced,
                    )
                    add_history_entry(
                        image=uploaded_image,
                        filename=uploaded_file.name,
                        produce_label=result.produce_label,
                        category=result.category,
                        demo_score=result.demo_score,
                        mode_label=result.mode_label,
                        metrics=result.metrics,
                    )
                    st.session_state["latest_result"] = result
                    st.success("Demo analysis complete and saved to History!")

                result = st.session_state.get("latest_result")
                if result is None:
                    st.info("Image ready! Click **Run Demo Analysis & Save to History** above.")
                else:
                    meta = CATEGORY_META[result.category]
                    badge_html = render_category_badge(result.category)

                    st.markdown(
                        f"""
                        <div style="margin-bottom:0.85rem;">
                            <div style="font-size:0.8rem; font-weight:700; color:#6D4C41;
                                        background:#FFF8E1; border:1px solid #FFE082;
                                        display:inline-block; padding:0.2rem 0.6rem; border-radius:6px;
                                        margin-bottom:0.65rem;">
                                {escape(result.mode_label)}
                            </div>
                            <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:0.5rem;">
                                <div>
                                    <div style="font-size:0.85rem; color:#4A6B50;">Demo Category</div>
                                    <div style="margin-top:0.25rem;">{badge_html}</div>
                                </div>
                                <div style="text-align:right;">
                                    <div style="font-size:0.85rem; color:#4A6B50;">Produce Tag</div>
                                    <div style="font-weight:700; color:#1B5E20;">{escape(result.produce_label)}</div>
                                </div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    st.markdown(
                        f"""
                        <div style="margin:0.75rem 0;">
                            <div style="display:flex; justify-content:space-between; font-size:0.9rem; font-weight:600;">
                                <span>Demo Freshness Score (Placeholder)</span>
                                <span style="color:{meta['accent']};">{result.demo_score} / 100</span>
                            </div>
                            <div class="fv-score-track">
                                <div class="fv-score-fill" style="width:{result.demo_score}%; background:{meta['accent']};"></div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    st.markdown(
                        f"""
                        <div style="background:#F7FBF7; border:1px solid #E0EFE1; border-radius:12px; padding:0.8rem 1rem; margin:0.75rem 0;">
                            <div style="font-weight:700; font-size:0.9rem; color:#1B5E20; margin-bottom:0.35rem;">
                                Measured Color Stats (Pillow)
                            </div>
                            <div class="fv-meta-row">
                                <span>Average Brightness</span>
                                <strong>{result.metrics['avg_brightness_pct']}%</strong>
                            </div>
                            <div class="fv-meta-row">
                                <span>Vivid Color Pixels</span>
                                <strong>{result.metrics['vivid_color_pct']}%</strong>
                            </div>
                            <div class="fv-meta-row">
                                <span>Dark / Dull Pixels</span>
                                <strong>{result.metrics['dark_dull_pct']}%</strong>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    st.info(result.recommendation)
                    st.caption(f"How this demo result was produced: {result.explanation}")


def render_history_page() -> None:
    """Render the Analysis History page with summary stats, filtering, and delete actions."""
    entries = load_history()

    st.markdown("### 🕒 Analysis History (Demo Scans)")
    st.caption("All saved scans below are clearly marked as Demo Mode placeholder records.")

    total_count = len(entries)
    fresh_count = sum(1 for e in entries if e.get("category") == "Fresh")
    mod_count = sum(1 for e in entries if e.get("category") == "Moderately Fresh")
    spoiled_count = sum(1 for e in entries if e.get("category") == "Spoiled")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f'<div class="fv-kpi"><div class="fv-kpi-num">{total_count}</div>'
            '<div class="fv-kpi-label">Total Scans</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f'<div class="fv-kpi"><div class="fv-kpi-num" style="color:#2E7D32;">{fresh_count}</div>'
            '<div class="fv-kpi-label">Fresh</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f'<div class="fv-kpi"><div class="fv-kpi-num" style="color:#EF6C00;">{mod_count}</div>'
            '<div class="fv-kpi-label">Moderately Fresh</div></div>',
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f'<div class="fv-kpi"><div class="fv-kpi-num" style="color:#C62828;">{spoiled_count}</div>'
            '<div class="fv-kpi-label">Spoiled</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

    filter_col, search_col, clear_col = st.columns([1.2, 1.5, 0.9])
    with filter_col:
        category_filter = st.selectbox("Filter by Category", ["All", *CATEGORIES])
    with search_col:
        search_text = st.text_input("Search by filename or produce", placeholder="e.g., apple")
    with clear_col:
        st.markdown("<div style='height: 1.7rem;'></div>", unsafe_allow_html=True)
        if st.button("Clear All History", width="stretch", disabled=(total_count == 0)):
            clear_history()
            st.rerun()

    filtered = entries
    if category_filter != "All":
        filtered = [e for e in filtered if e.get("category") == category_filter]
    if search_text.strip():
        query = search_text.strip().lower()
        filtered = [
            e
            for e in filtered
            if query in e.get("filename", "").lower()
            or query in e.get("produce_label", "").lower()
        ]

    if not filtered:
        st.info("No matching history records found. Run a demo analysis on the Dashboard page to see entries here.")
        return

    for entry in filtered:
        entry_id = entry.get("id", "")
        category = entry.get("category", "Moderately Fresh")
        badge_html = render_category_badge(category)
        produce_label = escape(entry.get("produce_label", "Unspecified Produce"))
        filename = escape(entry.get("filename", "image"))
        timestamp = escape(entry.get("timestamp", ""))
        demo_score = entry.get("demo_score", 0)
        mode_label = escape(entry.get("mode_label", "DEMO MODE"))

        with st.container(border=True):
            img_col, info_col, action_col = st.columns([0.9, 2.3, 0.7])

            with img_col:
                rel_thumb = entry.get("thumbnail_path", "")
                thumb_file = Path(BASE_DIR) / rel_thumb if rel_thumb else None
                if thumb_file and thumb_file.exists():
                    st.image(str(thumb_file), width="stretch")
                else:
                    st.caption("Thumbnail unavailable")

            with info_col:
                st.markdown(
                    f"""
                    <div style="display:flex; align-items:center; gap:0.6rem; flex-wrap:wrap; margin-bottom:0.4rem;">
                        {badge_html}
                        <span style="font-size:0.78rem; font-weight:700; color:#6D4C41; background:#FFF8E1;
                                     border:1px solid #FFE082; padding:0.18rem 0.55rem; border-radius:6px;">
                            DEMO PLACEHOLDER
                        </span>
                    </div>
                    <div style="font-size:1.05rem; font-weight:700; color:#1B5E20;">
                        {produce_label} <span style="font-weight:400; color:#4A6B50; font-size:0.9rem;">({filename})</span>
                    </div>
                    <div style="font-size:0.88rem; color:#4A6B50; margin-top:0.25rem;">
                        Demo Score: <strong>{demo_score}/100</strong> • Scanned: {timestamp}
                    </div>
                    <div style="font-size:0.8rem; color:#607D66; margin-top:0.2rem;">
                        Mode: {mode_label}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with action_col:
                if st.button("Delete", key=f"del_{entry_id}", width="stretch"):
                    delete_history_entry(entry_id)
                    st.rerun()


def render_about_page() -> None:
    """Explain the project structure and how to add a real AI model later."""
    st.markdown("### 📘 About Fresh Vision AI (College Project Guide)")

    st.markdown(
        """
        <div class="fv-card">
            <div class="fv-card-title">Current Stage: Frontend + Demo Analysis</div>
            <p style="margin-bottom:0.6rem;">
                This application provides the complete green-and-white Streamlit dashboard,
                image upload &amp; preview, category display (<strong>Fresh</strong>,
                <strong>Moderately Fresh</strong>, <strong>Spoiled</strong>), and persistent scan history.
            </p>
            <p style="margin-bottom:0;">
                <strong>Honest Demo Disclaimer:</strong> No deep learning model is connected yet.
                The current results use simple RGB color measurements in <code>demo_analyzer.py</code>
                or manual preview mode so you can test and present the UI cleanly.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="fv-card">
            <div class="fv-card-title">How to Connect a Real AI Model Later</div>
            <ol style="margin-bottom:0; padding-left:1.2rem; color:#27442B;">
                <li>Train an image classifier (e.g., MobileNetV2 / ResNet in TensorFlow or PyTorch) on Fresh, Moderately Fresh, and Spoiled produce images.</li>
                <li>Open <code>demo_analyzer.py</code> and replace the placeholder heuristic inside <code>run_demo_analysis()</code> with model inference.</li>
                <li>Update the UI labels from <em>Demo Mode</em> to your trained model name and validation accuracy.</li>
            </ol>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Application entrypoint."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("## 🌿 Fresh Vision AI")
        st.caption("College Project • Green & White UI")

        page = st.radio(
            "Navigation",
            ["Analyze Produce", "History", "Project Guide"],
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown("#### 🧪 Demo Controls")
        demo_mode_choice = st.radio(
            "Demo Result Method",
            [
                "Color-Based Demo Heuristic",
                "Manual Category Preview (Test UI)",
            ],
            help="Both modes are clearly labelled as demo placeholders, not real AI.",
        )

        forced_category = None
        if demo_mode_choice == "Manual Category Preview (Test UI)":
            forced_category = st.selectbox("Preview Category", list(CATEGORIES))

        st.divider()
        history_count = len(load_history())
        st.metric("Saved Demo Scans", history_count)
        st.caption("Tip: Upload any JPG, PNG, or WEBP fruit/vegetable photo to test.")

    render_hero()

    if page == "Analyze Produce":
        render_analyze_page(demo_mode_choice, forced_category)
    elif page == "History":
        render_history_page()
    else:
        render_about_page()


if __name__ == "__main__":
    main()

import streamlit as st

from config import APP_NAME, APP_VERSION, SUPPORTED_LANGUAGES
from src.components.dashboard import render_dashboard
from src.components.detection import render_disease_detection
from src.utils.database import (
    clear_scan_history,
    delete_scan,
    get_all_scans,
    initialize_database,
)
from src.utils.disease_info import get_disease_info
from src.utils.translations import (
    DEFAULT_LANGUAGE,
    get_display_label,
    get_text,
    localize_disease_info,
)

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------
# CUSTOM STYLING
# --------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #f5f8f4;
        color: #203528;
    }

    .stApp p,
    .stApp li,
    .stApp label,
    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4 {
        color: #203528;
    }

    .main-title {
        color: #176b3a !important;
        font-size: 36px;
        font-weight: 800;
    }

    .subtitle {
        color: #647568 !important;
        font-size: 16px;
    }

    section[data-testid="stSidebar"] {
        background-color: #e8f0e7;
    }

    section[data-testid="stSidebar"] * {
        color: #203528;
    }

    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #d7e4d6;
        border-left: 4px solid #176b3a;
        border-radius: 10px;
        padding: 14px 16px;
        box-shadow: 0 1px 3px rgba(23, 107, 58, 0.08);
    }

    div[data-testid="stMetricValue"] {
        color: #176b3a;
        font-weight: 700;
    }

    div[data-testid="stMetricLabel"] {
        color: #405746;
    }

    div[data-testid="stFileUploader"] {
        color: #203528;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------
# LOAD AI MODEL
# --------------------------------

@st.cache_resource
def load_predictor():
    from src.utils.predictor import AgroVisionPredictor
    return AgroVisionPredictor()


@st.cache_resource
def load_leaf_validator():
    from src.utils.leaf_validator import LeafScreeningValidator
    return LeafScreeningValidator()


# --------------------------------
# DATABASE & SESSION STATE INITIALIZATION
# --------------------------------

initialize_database()

if "language" not in st.session_state or st.session_state.language not in SUPPORTED_LANGUAGES:
    st.session_state.language = DEFAULT_LANGUAGE

if "latest_result" not in st.session_state:
    st.session_state.latest_result = None

if "confirm_clear_history" not in st.session_state:
    st.session_state.confirm_clear_history = False

if "history_feedback" not in st.session_state:
    st.session_state.history_feedback = None

if "current_page" not in st.session_state:
    st.session_state.current_page = "dashboard"


# --------------------------------
# SIDEBAR LANGUAGE & NAVIGATION
# --------------------------------

st.sidebar.title(f"🌱 {APP_NAME}")

selected_language = st.sidebar.selectbox(
    get_text("language_label", st.session_state.language),
    options=SUPPORTED_LANGUAGES,
    key="language",
)

lang = selected_language


def t(key: str, **kwargs) -> str:
    return get_text(key, lang, **kwargs)


st.sidebar.caption(t("sidebar_tagline"))

PAGE_KEYS = ["dashboard", "detection", "history", "about"]
PAGE_LABELS = {
    "dashboard": t("nav_dashboard"),
    "detection": t("nav_detection"),
    "history": t("nav_history"),
    "about": t("nav_about"),
}

st.sidebar.markdown(f"**{t('navigation_label')}**")
page = st.sidebar.radio(
    "navigation_menu",
    options=PAGE_KEYS,
    index=PAGE_KEYS.index(st.session_state.current_page),
    format_func=lambda k: PAGE_LABELS[k],
    key=f"active_page_{lang}",
    label_visibility="collapsed",
)
st.session_state.current_page = page


# --------------------------------
# MAIN HEADING
# --------------------------------

st.markdown(
    f'<div class="main-title">{t("welcome_title", app_name=APP_NAME)} 🌱</div>',
    unsafe_allow_html=True,
)

st.markdown(
    f'<div class="subtitle">{t("app_subtitle")}</div>',
    unsafe_allow_html=True,
)

st.write("")


# ================================================
# DASHBOARD
# ================================================

if page == "dashboard":
    render_dashboard(lang)


# ================================================
# DISEASE DETECTION
# ================================================

elif page == "detection":
    render_disease_detection(lang, load_predictor, load_leaf_validator)


# ================================================
# SCAN HISTORY
# ================================================

elif page == "history":

    st.subheader(f"📋 {t('history_heading')}")

    if st.session_state.history_feedback:
        feedback_key, feedback_kwargs = st.session_state.history_feedback
        st.success(t(feedback_key, **feedback_kwargs))
        st.session_state.history_feedback = None

    history = get_all_scans()

    if history:
        if not st.session_state.confirm_clear_history:
            if st.button(f"🗑️ {t('history_clear_button')}", key="btn_request_clear_history"):
                st.session_state.confirm_clear_history = True
                st.rerun()
        else:
            st.warning(t("history_clear_confirm_warning", count=len(history)))
            confirm_col, cancel_col = st.columns(2)
            with confirm_col:
                if st.button(
                    f"⚠️ {t('history_clear_confirm_button')}",
                    type="primary",
                    key="btn_confirm_clear_history",
                ):
                    try:
                        deleted_count = clear_scan_history()
                        st.session_state.confirm_clear_history = False
                        st.session_state.latest_result = None
                        st.session_state.history_feedback = (
                            "history_cleared_message",
                            {"count": deleted_count},
                        )
                        st.rerun()
                    except Exception as error:
                        st.error(t("database_error", error=error))
            with cancel_col:
                if st.button(t("history_clear_cancel_button"), key="btn_cancel_clear_history"):
                    st.session_state.confirm_clear_history = False
                    st.rerun()

        st.divider()

        for index, scan in enumerate(history, start=1):
            base_info = get_disease_info(scan["class_name"])
            localized_info = localize_disease_info(scan["class_name"], base_info, lang)
            display_label = get_display_label(scan["class_name"], base_info, lang)

            header_col, action_col = st.columns([4, 1])
            with header_col:
                st.markdown(f"### {t('history_item_title', index=index)}")
            with action_col:
                if st.button(
                    f"🗑️ {t('history_delete_button')}",
                    key=f"delete_scan_{scan['id']}",
                ):
                    try:
                        delete_scan(scan["id"])
                        if (
                            st.session_state.latest_result is not None
                            and st.session_state.latest_result.get("id") == scan["id"]
                        ):
                            st.session_state.latest_result = None
                        st.session_state.history_feedback = (
                            "history_deleted_message",
                            {"scan_id": scan["id"]},
                        )
                        st.rerun()
                    except Exception as error:
                        st.error(t("database_error", error=error))

            st.write(f"**{t('history_scan_id_label')}** #{scan['id']}")
            st.write(f"**{t('history_crop_label')}** {localized_info['crop']}")
            st.write(f"**{t('history_prediction_label')}** {display_label}")
            st.write(f"**{t('history_confidence_label')}** {scan['confidence']:.2f}%")
            st.write(f"**{t('history_datetime_label')}** {scan['scan_time']}")

            if scan["healthy"]:
                st.success(t("history_healthy_status"))
            else:
                st.warning(t("history_disease_status"))

            st.divider()
    else:
        st.session_state.confirm_clear_history = False
        st.info(t("history_empty"))


# ================================================
# ABOUT
# ================================================

elif page == "about":

    st.subheader(f"🌱 {t('about_heading')}")
    st.write(t("about_description"))

    st.subheader(t("about_features_heading"))
    st.markdown("\n".join([
        f"- {t('about_feature_1')}",
        f"- {t('about_feature_2')}",
        f"- {t('about_feature_3')}",
        f"- {t('about_feature_4')}",
        f"- {t('about_feature_5')}",
    ]))

    st.subheader(t("about_tech_heading"))
    st.markdown("\n".join([
        f"- {t('about_tech_1')}",
        f"- {t('about_tech_2')}",
        f"- {t('about_tech_3')}",
        f"- {t('about_tech_4')}",
        f"- {t('about_tech_5')}",
    ]))

    st.subheader(t("about_note_heading"))
    st.info(t("about_note_body"))


# --------------------------------
# FOOTER
# --------------------------------

st.divider()
st.caption(t("footer_text", app_name=APP_NAME, version=APP_VERSION))

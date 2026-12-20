"""Advanced AI Crop Disease Detection UI component for AgroVision AI."""

from datetime import datetime
from io import BytesIO
from typing import Callable, Dict, List

import plotly.graph_objects as go
import streamlit as st

from src.utils.database import save_scan
from src.utils.disease_info import get_disease_info, is_healthy_class
from src.utils.image_validator import MAX_FILE_SIZE_MB, validate_uploaded_image
from src.utils.translations import get_text, localize_disease_info

PRIMARY_GREEN = "#176b3a"
SECONDARY_GREEN = "#2e8b57"
LIGHT_GREEN = "#74b47d"
DISEASE_AMBER = "#d97706"
LOW_RED = "#b91c1c"
TEXT_COLOR = "#1a2e22"
MUTED_TEXT_COLOR = "#2f4738"
GRID_COLOR = "#dbe5da"

HIGH_SCORE_THRESHOLD = 80.0
MEDIUM_SCORE_THRESHOLD = 55.0


def get_confidence_tier(confidence_pct: float) -> str:
    """Classify a model score percentage into 'high', 'medium', or 'low'."""
    if confidence_pct >= HIGH_SCORE_THRESHOLD:
        return "high"
    if confidence_pct >= MEDIUM_SCORE_THRESHOLD:
        return "medium"
    return "low"


def build_top_predictions(
    all_predictions: List[float],
    class_names: List[str],
    top_k: int = 3,
) -> List[Dict]:
    """Return the top-K predicted classes sorted from highest to lowest score.

    Does not re-run model inference. Scores are raw model outputs scaled to 0–100.
    """
    if not all_predictions or not class_names or len(all_predictions) != len(class_names):
        return []

    paired = sorted(
        zip(class_names, all_predictions),
        key=lambda item: float(item[1]),
        reverse=True,
    )
    top_items = paired[: max(1, top_k)]
    return [
        {
            "rank": rank,
            "class_name": class_name,
            "score": float(score) * 100.0,
        }
        for rank, (class_name, score) in enumerate(top_items, start=1)
    ]


def build_top_predictions_chart(top_preds: List[Dict], lang: str) -> go.Figure:
    """Build a crisp horizontal bar chart of the Top-3 model scores."""
    labels: List[str] = []
    scores: List[float] = []
    colors: List[str] = []

    for item in reversed(top_preds):
        base = get_disease_info(item["class_name"])
        loc = localize_disease_info(item["class_name"], base, lang)
        labels.append(f"#{item['rank']} {loc['crop']} — {loc['disease']}")
        scores.append(item["score"])
        colors.append(PRIMARY_GREEN if item["rank"] == 1 else LIGHT_GREEN)

    fig = go.Figure(
        data=[
            go.Bar(
                x=scores,
                y=labels,
                orientation="h",
                marker=dict(color=colors, line=dict(color="#ffffff", width=1)),
                text=[f"{s:.2f}%" for s in scores],
                textposition="outside",
                textfont=dict(color=TEXT_COLOR, size=12),
                cliponaxis=False,
                hovertemplate="<b>%{y}</b><br>%{x:.2f}%<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title=dict(
            text=f"<b>{get_text('top3_chart_title', lang)}</b>",
            font=dict(size=15, color=TEXT_COLOR),
            x=0.01,
            xanchor="left",
        ),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#f8fbf7",
        font=dict(color=TEXT_COLOR, size=12),
        margin=dict(l=20, r=55, t=48, b=35),
        height=230,
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=PRIMARY_GREEN,
            font=dict(color=TEXT_COLOR, size=12),
        ),
        xaxis=dict(
            range=[0, 112],
            gridcolor=GRID_COLOR,
            ticksuffix="%",
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
            automargin=True,
        ),
        yaxis=dict(
            tickfont=dict(color=TEXT_COLOR, size=12),
            automargin=True,
        ),
    )
    return fig


def _render_summary_card(result: Dict, lang: str) -> None:
    t = lambda key, **kwargs: get_text(key, lang, **kwargs)
    class_name = result["class_name"]
    confidence = float(result["confidence"])
    healthy = bool(result["healthy"])
    tier = get_confidence_tier(confidence)

    base_info = get_disease_info(class_name)
    loc = localize_disease_info(class_name, base_info, lang)

    border_color = SECONDARY_GREEN if healthy else DISEASE_AMBER
    badge_bg = "#e6f4ea" if healthy else "#fef3c7"
    badge_color = PRIMARY_GREEN if healthy else "#b45309"
    badge_text = (
        f"✅ {t('result_healthy_status')}"
        if healthy
        else f"⚠️ {t('result_disease_status')}"
    )
    tier_label = t(f"confidence_level_{tier}")
    tier_color = (
        PRIMARY_GREEN if tier == "high" else (DISEASE_AMBER if tier == "medium" else LOW_RED)
    )

    card_html = (
        f'<div style="background:#ffffff;border:1px solid #d7e4d6;border-left:6px solid {border_color};'
        f'border-radius:12px;padding:18px 20px;box-shadow:0 2px 6px rgba(23,107,58,0.08);margin-bottom:12px;">'
        f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;">'
        f'<div>'
        f'<span style="background:{badge_bg};color:{badge_color};padding:4px 12px;border-radius:14px;'
        f'font-size:12px;font-weight:700;">{badge_text}</span>'
        f'<h3 style="margin:10px 0 4px 0;color:{TEXT_COLOR};">{loc["crop"]} — {loc["disease"]}</h3>'
        f'<div style="color:{MUTED_TEXT_COLOR};font-size:14px;">'
        f'<strong>{t("label_crop")}</strong> {loc["crop"]} &nbsp;|&nbsp; '
        f'<strong>{t("label_condition")}</strong> {loc["disease"]}'
        f'</div></div>'
        f'<div style="text-align:right;min-width:150px;">'
        f'<div style="font-size:12px;color:{MUTED_TEXT_COLOR};font-weight:600;">{t("summary_card_score")}</div>'
        f'<div style="font-size:30px;font-weight:800;color:{tier_color};line-height:1.1;">{confidence:.2f}%</div>'
        f'<div style="font-size:12px;color:{tier_color};font-weight:600;margin-top:2px;">{tier_label}</div>'
        f'</div></div></div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)
    st.progress(min(max(confidence / 100.0, 0.0), 1.0))

    if tier == "low":
        st.error(f"🚨 {t('low_confidence_warning')}")
    elif tier == "medium":
        st.warning(f"⚠️ {t('medium_confidence_warning')}")
    else:
        st.info(f"ℹ️ {t('high_confidence_info')}")


def _render_top_predictions(top_preds: List[Dict], lang: str) -> None:
    if not top_preds:
        return
    t = lambda key, **kwargs: get_text(key, lang, **kwargs)

    st.divider()
    st.subheader(f"📊 {t('top3_heading')}")

    rows_html = []
    for item in top_preds:
        base = get_disease_info(item["class_name"])
        loc = localize_disease_info(item["class_name"], base, lang)
        rank_badge = f"#{item['rank']}"
        bg = "#f2f8f3" if item["rank"] == 1 else "#ffffff"
        rows_html.append(
            f'<tr style="background:{bg};border-bottom:1px solid #e2ebe1;">'
            f'<td style="padding:9px 12px;font-weight:700;color:{PRIMARY_GREEN};">{rank_badge}</td>'
            f'<td style="padding:9px 12px;font-weight:600;">{loc["crop"]}</td>'
            f'<td style="padding:9px 12px;">{loc["disease"]}</td>'
            f'<td style="padding:9px 12px;font-weight:700;color:{TEXT_COLOR};">{item["score"]:.2f}%</td>'
            f'</tr>'
        )

    table_html = (
        '<div style="overflow-x:auto;background:#ffffff;border:1px solid #d7e4d6;'
        'border-radius:10px;margin-bottom:12px;">'
        '<table style="width:100%;border-collapse:collapse;color:#203528;font-size:14px;">'
        '<thead><tr style="background:#e8f0e7;text-align:left;">'
        f'<th style="padding:9px 12px;">{t("top3_rank")}</th>'
        f'<th style="padding:9px 12px;">{t("top3_crop")}</th>'
        f'<th style="padding:9px 12px;">{t("top3_disease")}</th>'
        f'<th style="padding:9px 12px;">{t("top3_score")}</th>'
        '</tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody>'
        '</table></div>'
    )
    st.markdown(table_html, unsafe_allow_html=True)

    st.plotly_chart(
        build_top_predictions_chart(top_preds, lang),
        use_container_width=True,
    )
    st.caption(t("top3_disclaimer"))


def render_prediction_result(result: Dict, lang: str) -> None:
    """Render the full prediction summary card, Top-3 section, and disease info."""
    t = lambda key, **kwargs: get_text(key, lang, **kwargs)
    class_name = result["class_name"]
    base_info = get_disease_info(class_name)
    disease_info = localize_disease_info(class_name, base_info, lang)

    st.divider()
    st.subheader(f"🌱 {t('result_heading')}")

    _render_summary_card(result, lang)

    top_preds = result.get("top_predictions", [])
    if top_preds:
        _render_top_predictions(top_preds, lang)

    st.divider()
    st.subheader(f"🌾 {t('disease_info_heading')}")

    if not disease_info.get("is_known", True):
        st.warning(t("unknown_class_warning"))

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"#### 🔍 {t('symptoms_heading')}")
        for symptom in disease_info["symptoms"]:
            st.markdown(f"- {symptom}")

        st.markdown(f"#### 🧬 {t('causes_heading')}")
        for cause in disease_info["causes"]:
            st.markdown(f"- {cause}")

    with col2:
        st.markdown(f"#### 🛡️ {t('prevention_heading')}")
        for prevention in disease_info["prevention"]:
            st.markdown(f"- {prevention}")

        st.markdown(f"#### ✅ {t('recommendations_heading')}")
        for recommendation in disease_info["recommendations"]:
            st.markdown(f"- {recommendation}")

    st.info(t("expert_confirm_info"))
    st.caption(t("dataset_caption"))


def render_disease_detection(
    lang: str,
    load_predictor_fn: Callable,
    load_leaf_validator_fn: Callable = None,
) -> None:
    """Render the Disease Detection page with two-stage validation and single-save SQLite logic.

    Stage 1: file extension, size limit, format, and pixel decoding validation.
    Stage 2: binary Leaf vs Non-Leaf MobileNetV2 screening before calling the
    15-class disease classifier.
    """
    t = lambda key, **kwargs: get_text(key, lang, **kwargs)

    st.subheader(f"🔬 {t('detection_heading')}")
    st.write(t("detection_intro"))

    uploaded_file = st.file_uploader(
        t("upload_label"),
        type=["jpg", "jpeg", "png"],
        help=t("upload_help"),
    )

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        is_valid, error_key, metadata = validate_uploaded_image(
            file_bytes=file_bytes,
            filename=uploaded_file.name,
        )

        if not is_valid:
            if error_key == "error_file_too_large":
                st.error(
                    t(
                        error_key,
                        size_mb=len(file_bytes) / (1024 * 1024),
                        max_mb=MAX_FILE_SIZE_MB,
                    )
                )
            else:
                st.error(t(error_key or "error_corrupted_image"))
        else:
            preview_col, action_col = st.columns([1, 1])
            with preview_col:
                st.image(
                    BytesIO(file_bytes),
                    caption=t("uploaded_caption"),
                    use_container_width=True,
                )
                if metadata:
                    st.caption(t("image_meta_caption", **metadata))

            with action_col:
                st.write("")
                if st.button(f"🔍 {t('detect_button')}", type="primary", use_container_width=True):
                    # Stage 2: Binary Leaf vs Non-Leaf screening BEFORE disease classification
                    screening_passed = False
                    screening_result = None
                    validator = None

                    if load_leaf_validator_fn is not None:
                        try:
                            with st.spinner(t("screening_spinner")):
                                validator = load_leaf_validator_fn()
                                screening_result = validator.predict(BytesIO(file_bytes))
                        except Exception as exc:
                            screening_result = {
                                "status": "error",
                                "leaf_probability": None,
                                "non_leaf_probability": None,
                                "error": str(exc),
                            }

                        status = screening_result.get("status", "error")
                        p_leaf = screening_result.get("leaf_probability")
                        p_non_leaf = screening_result.get("non_leaf_probability")

                        if status in ("leaf", "leaf_only"):
                            screening_passed = True
                        elif status == "whole_plant":
                            # Do not automatically send whole-plant photos to the single-leaf
                            # 15-class disease classifier; guide user to upload a close-up leaf.
                            st.session_state.latest_result = None
                            st.info(f"🌿 {t('info_whole_plant_detected')}")
                            whole_probs = screening_result.get("probabilities") or {}
                            whole_score = whole_probs.get("whole_plant")
                            if whole_score is not None:
                                st.caption(
                                    t("screening_status_whole_plant", score=float(whole_score) * 100.0)
                                )
                        elif status in ("non_leaf", "non_plant"):
                            st.session_state.latest_result = None
                            st.warning(f"🚫 {t('error_non_leaf_image')}")
                            if p_leaf is not None and p_non_leaf is not None:
                                st.caption(
                                    t(
                                        "screening_status_non_leaf",
                                        non_leaf=p_non_leaf * 100.0,
                                        leaf=p_leaf * 100.0,
                                    )
                                )
                        elif status == "uncertain":
                            st.session_state.latest_result = None
                            st.warning(f"⚠️ {t('warning_uncertain_leaf')}")
                            if p_leaf is not None and p_non_leaf is not None:
                                st.caption(
                                    t(
                                        "screening_status_uncertain",
                                        leaf=p_leaf * 100.0,
                                        non_leaf=p_non_leaf * 100.0,
                                    )
                                )
                        else:
                            st.session_state.latest_result = None
                            if validator is not None and not getattr(validator, "is_available", False):
                                st.error(t("error_screening_unavailable"))
                            else:
                                st.error(
                                    t(
                                        "error_screening_failed",
                                        error=screening_result.get("error", "Unknown error"),
                                    )
                                )
                    else:
                        st.session_state.latest_result = None
                        st.error(t("error_screening_unavailable"))

                    if screening_passed:
                        try:
                            with st.spinner(t("analyzing_spinner")):
                                predictor = load_predictor_fn()
                                result = predictor.predict(BytesIO(file_bytes))

                                class_name = result["class_name"]
                                confidence = float(result["confidence"]) * 100.0
                                is_healthy = is_healthy_class(class_name)
                                top_preds = build_top_predictions(
                                    result.get("all_predictions", []),
                                    predictor.class_names,
                                    top_k=3,
                                )

                            base_info = get_disease_info(class_name)
                            scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            scan_id = save_scan(
                                class_name=class_name,
                                crop_name=base_info["crop"],
                                disease_name=base_info["disease"],
                                confidence=confidence,
                                healthy=is_healthy,
                                scan_time=scan_time,
                            )

                            st.session_state.latest_result = {
                                "id": scan_id,
                                "class_name": class_name,
                                "crop_name": base_info["crop"],
                                "disease_name": base_info["disease"],
                                "confidence": confidence,
                                "healthy": is_healthy,
                                "scan_time": scan_time,
                                "time": scan_time,
                                "top_predictions": top_preds,
                                "leaf_screening_score": (
                                    float(screening_result["leaf_probability"]) * 100.0
                                    if screening_result and screening_result.get("leaf_probability") is not None
                                    else None
                                ),
                            }
                        except Exception as error:
                            st.error(t("prediction_error", error=error))

    # Re-render latest result on reruns / language switches without saving again
    if st.session_state.latest_result is not None:
        leaf_score = st.session_state.latest_result.get("leaf_screening_score")
        if leaf_score is not None:
            st.caption(f"🌿 {t('screening_status_leaf', score=leaf_score)}")
        render_prediction_result(st.session_state.latest_result, lang)

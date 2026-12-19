"""Interactive Plotly analytics dashboard component for AgroVision AI."""

from datetime import date, datetime
from typing import Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.utils.database import get_all_scans
from src.utils.disease_info import get_disease_info
from src.utils.translations import get_text, localize_disease_info

# Agricultural color palette matching app.py
PRIMARY_GREEN = "#176b3a"
SECONDARY_GREEN = "#2e8b57"
LIGHT_GREEN = "#74b47d"
DISEASE_AMBER = "#d97706"
DISEASE_CORAL = "#c2410c"
TEXT_COLOR = "#1a2e22"
MUTED_TEXT_COLOR = "#2f4738"
GRID_COLOR = "#dbe5da"
CHART_PALETTE = [
    "#176b3a",
    "#2e8b57",
    "#52a367",
    "#d97706",
    "#0f766e",
    "#65a30d",
    "#b45309",
    "#4d7c0f",
    "#15803d",
    "#c2410c",
]


def _parse_scan_date(scan_time: str) -> Optional[date]:
    """Parse stored timestamp into a date object safely."""
    for fmt in ("%Y-%m-%d %H:%M:%S", "%d-%m-%Y %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(scan_time, fmt).date()
        except (ValueError, TypeError):
            continue
    return None


def filter_scans(
    scans: List[Dict],
    date_range: Optional[Tuple[date, date]] = None,
    crop_filter: str = "ALL",
    status_filter: str = "ALL",
) -> List[Dict]:
    """Filter scan records in memory without modifying the SQLite database."""
    filtered: List[Dict] = []
    for scan in scans:
        if date_range is not None and len(date_range) == 2:
            start_date, end_date = date_range
            scan_date = _parse_scan_date(scan.get("scan_time", ""))
            if scan_date is not None and not (start_date <= scan_date <= end_date):
                continue

        if crop_filter != "ALL" and scan.get("crop_name") != crop_filter:
            continue

        if status_filter == "HEALTHY" and not scan.get("healthy", False):
            continue
        if status_filter == "DISEASED" and scan.get("healthy", False):
            continue

        filtered.append(scan)
    return filtered


def compute_dashboard_metrics(scans: List[Dict]) -> Dict:
    """Calculate real KPI metrics from a list of scan dictionaries."""
    total_scans = len(scans)
    healthy_scans = sum(1 for s in scans if s.get("healthy", False))
    diseased_scans = total_scans - healthy_scans
    avg_confidence = (
        sum(float(s.get("confidence", 0.0)) for s in scans) / total_scans
        if total_scans > 0
        else 0.0
    )
    return {
        "total_scans": total_scans,
        "healthy_scans": healthy_scans,
        "diseased_scans": diseased_scans,
        "average_confidence": avg_confidence,
    }


def _apply_common_layout(
    fig: go.Figure,
    title: str,
    bottom_margin: int = 75,
    legend_y: float = -0.22,
) -> go.Figure:
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>",
            font=dict(size=16, color=TEXT_COLOR),
            x=0.02,
            xanchor="left",
        ),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#f8fbf7",
        font=dict(color=TEXT_COLOR, size=13),
        margin=dict(l=55, r=30, t=60, b=bottom_margin),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=legend_y,
            xanchor="center",
            x=0.5,
            font=dict(color=TEXT_COLOR, size=12),
            bgcolor="rgba(255,255,255,0.9)",
            itemwidth=30,
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=PRIMARY_GREEN,
            font=dict(color=TEXT_COLOR, size=13),
        ),
        xaxis=dict(
            title_font=dict(color=TEXT_COLOR, size=13),
            tickfont=dict(color=MUTED_TEXT_COLOR, size=12),
            automargin=True,
        ),
        yaxis=dict(
            title_font=dict(color=TEXT_COLOR, size=13),
            tickfont=dict(color=MUTED_TEXT_COLOR, size=12),
            automargin=True,
        ),
    )
    return fig


def build_disease_distribution_chart(scans: List[Dict], lang: str) -> go.Figure:
    """Bar chart showing scan count for each predicted disease/condition."""
    counts: Dict[Tuple[str, str], int] = {}
    for scan in scans:
        class_name = scan["class_name"]
        base_info = get_disease_info(class_name)
        loc = localize_disease_info(class_name, base_info, lang)
        key = (loc["crop"], loc["disease"])
        counts[key] = counts.get(key, 0) + 1

    rows = [
        {
            "label": f"{crop} — {disease}",
            "crop": crop,
            "disease": disease,
            "count": count,
        }
        for (crop, disease), count in counts.items()
    ]
    df = pd.DataFrame(rows).sort_values(by=["count", "label"], ascending=[False, True])
    max_count = int(df["count"].max()) if not df.empty else 1

    crop_label = get_text("recent_scan_crop", lang)
    disease_label = get_text("recent_scan_disease", lang)
    scans_label = get_text("chart_disease_dist_y", lang)

    fig = px.bar(
        df,
        x="label",
        y="count",
        text="count",
        color="count",
        custom_data=["crop", "disease"],
        color_continuous_scale=[LIGHT_GREEN, SECONDARY_GREEN, PRIMARY_GREEN],
        labels={
            "label": get_text("chart_disease_dist_x", lang),
            "count": scans_label,
        },
    )
    fig.update_traces(
        textposition="outside",
        textfont=dict(color=TEXT_COLOR, size=12),
        cliponaxis=False,
        hovertemplate=(
            f"<b>%{{customdata[1]}}</b><br>"
            f"{crop_label}: %{{customdata[0]}}<br>"
            f"{scans_label}: %{{y}}<extra></extra>"
        ),
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_yaxes(
        dtick=1,
        gridcolor=GRID_COLOR,
        range=[0, max_count + max(1, max_count * 0.22)],
        title_font=dict(color=TEXT_COLOR, size=13),
        tickfont=dict(color=MUTED_TEXT_COLOR, size=12),
        automargin=True,
    )
    fig.update_xaxes(
        tickangle=-25,
        title_font=dict(color=TEXT_COLOR, size=13),
        tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        automargin=True,
    )
    return _apply_common_layout(
        fig,
        get_text("chart_disease_dist_title", lang),
        bottom_margin=95,
    )


def build_crop_distribution_chart(scans: List[Dict], lang: str) -> go.Figure:
    """Donut chart showing share of scans per crop with percentages."""
    counts: Dict[str, int] = {}
    for scan in scans:
        class_name = scan["class_name"]
        base_info = get_disease_info(class_name)
        loc = localize_disease_info(class_name, base_info, lang)
        crop = loc["crop"]
        counts[crop] = counts.get(crop, 0) + 1

    crop_label = get_text("recent_scan_crop", lang)
    scans_label = get_text("chart_scan_activity_y", lang)

    df = pd.DataFrame([{"crop": k, "count": v} for k, v in counts.items()])
    fig = px.pie(
        df,
        names="crop",
        values="count",
        hole=0.46,
        color_discrete_sequence=CHART_PALETTE,
    )
    fig.update_traces(
        textinfo="percent+label",
        textposition="auto",
        insidetextfont=dict(color="#ffffff", size=12),
        outsidetextfont=dict(color=TEXT_COLOR, size=12),
        marker=dict(line=dict(color="#ffffff", width=2)),
        hovertemplate=(
            f"<b>%{{label}}</b><br>"
            f"{crop_label}: %{{label}}<br>"
            f"{scans_label}: %{{value}} (%{{percent}})<extra></extra>"
        ),
    )
    return _apply_common_layout(
        fig,
        get_text("chart_crop_dist_title", lang),
        bottom_margin=75,
        legend_y=-0.1,
    )


def build_health_status_chart(scans: List[Dict], lang: str) -> go.Figure:
    """Donut comparison chart of healthy vs diseased predictions."""
    healthy_label = get_text("filter_healthy_only", lang)
    diseased_label = get_text("filter_diseased_only", lang)
    status_label = get_text("recent_scan_status", lang)
    scans_label = get_text("chart_scan_activity_y", lang)

    healthy_count = sum(1 for s in scans if s.get("healthy", False))
    diseased_count = len(scans) - healthy_count

    df = pd.DataFrame(
        [
            {"status": healthy_label, "count": healthy_count},
            {"status": diseased_label, "count": diseased_count},
        ]
    )
    fig = px.pie(
        df,
        names="status",
        values="count",
        hole=0.48,
        color="status",
        color_discrete_map={
            healthy_label: SECONDARY_GREEN,
            diseased_label: DISEASE_AMBER,
        },
    )
    fig.update_traces(
        textinfo="percent+value",
        textposition="auto",
        insidetextfont=dict(color="#ffffff", size=12),
        outsidetextfont=dict(color=TEXT_COLOR, size=12),
        marker=dict(line=dict(color="#ffffff", width=2)),
        hovertemplate=(
            f"<b>%{{label}}</b><br>"
            f"{status_label}: %{{label}}<br>"
            f"{scans_label}: %{{value}} (%{{percent}})<extra></extra>"
        ),
    )
    return _apply_common_layout(
        fig,
        get_text("chart_health_status_title", lang),
        bottom_margin=75,
        legend_y=-0.1,
    )


def build_scan_activity_chart(scans: List[Dict], lang: str) -> go.Figure:
    """Area/line chart showing scan counts grouped by date."""
    daily_counts: Dict[date, int] = {}
    for scan in scans:
        scan_date = _parse_scan_date(scan.get("scan_time", ""))
        if scan_date is None:
            continue
        daily_counts[scan_date] = daily_counts.get(scan_date, 0) + 1

    if not daily_counts:
        fig = go.Figure()
        return _apply_common_layout(fig, get_text("chart_scan_activity_title", lang))

    date_label = get_text("chart_scan_activity_x", lang)
    scans_label = get_text("chart_scan_activity_y", lang)

    df = pd.DataFrame(
        [{"date": d, "count": c} for d, c in sorted(daily_counts.items())]
    )
    max_count = int(df["count"].max()) if not df.empty else 1

    fig = px.area(
        df,
        x="date",
        y="count",
        markers=True,
        labels={
            "date": date_label,
            "count": scans_label,
        },
        color_discrete_sequence=[PRIMARY_GREEN],
    )
    fig.update_traces(
        line=dict(width=3, color=PRIMARY_GREEN),
        fillcolor="rgba(46, 139, 87, 0.18)",
        marker=dict(size=8, color=PRIMARY_GREEN, line=dict(width=1.5, color="#ffffff")),
        hovertemplate=(
            f"<b>{date_label}: %{{x|%d %b %Y}}</b><br>"
            f"{scans_label}: %{{y}}<extra></extra>"
        ),
    )
    fig.update_yaxes(
        dtick=1,
        gridcolor=GRID_COLOR,
        range=[0, max_count + max(1, max_count * 0.2)],
        title_font=dict(color=TEXT_COLOR, size=13),
        tickfont=dict(color=MUTED_TEXT_COLOR, size=12),
        automargin=True,
    )
    fig.update_xaxes(
        gridcolor=GRID_COLOR,
        tickformat="%d %b %Y",
        title_font=dict(color=TEXT_COLOR, size=13),
        tickfont=dict(color=MUTED_TEXT_COLOR, size=12),
        automargin=True,
    )
    return _apply_common_layout(
        fig,
        get_text("chart_scan_activity_title", lang),
        bottom_margin=75,
    )


def _render_kpi_cards(metrics: Dict, lang: str) -> None:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric(get_text("metric_total_scans", lang), metrics["total_scans"])
    col2.metric(get_text("metric_healthy_crops", lang), metrics["healthy_scans"])
    col3.metric(get_text("metric_diseased_crops", lang), metrics["diseased_scans"])
    col4.metric(
        get_text("metric_avg_confidence", lang),
        f"{metrics['average_confidence']:.1f}%",
    )


def render_dashboard(lang: str) -> None:
    """Render the full AgroVision AI analytics dashboard."""
    t = lambda key, **kwargs: get_text(key, lang, **kwargs)

    st.subheader(f"🌾 {t('dashboard_heading')}")

    all_scans = get_all_scans()

    # Empty database state: show zero KPIs and friendly guidance, no misleading charts
    if not all_scans:
        _render_kpi_cards(compute_dashboard_metrics([]), lang)
        st.divider()
        st.info(f"🌱 **{t('dashboard_empty_title')}** — {t('dashboard_empty_body')}")
        return

    # Filters (in-memory only; never modify database records)
    all_dates = [
        d for s in all_scans if (d := _parse_scan_date(s.get("scan_time", ""))) is not None
    ]
    min_date = min(all_dates) if all_dates else date.today()
    max_date = max(all_dates) if all_dates else date.today()

    crop_codes = sorted({s["crop_name"] for s in all_scans})
    crop_display_map = {"ALL": t("filter_all")}
    for crop_code in crop_codes:
        # Find a sample scan for localized crop display
        sample = next(s for s in all_scans if s["crop_name"] == crop_code)
        loc = localize_disease_info(
            sample["class_name"], get_disease_info(sample["class_name"]), lang
        )
        crop_display_map[crop_code] = loc["crop"]

    status_options = ["ALL", "HEALTHY", "DISEASED"]
    status_display_map = {
        "ALL": t("filter_all"),
        "HEALTHY": t("filter_healthy_only"),
        "DISEASED": t("filter_diseased_only"),
    }

    with st.expander(f"🔎 {t('dashboard_filters_heading')}", expanded=True):
        fcol1, fcol2, fcol3 = st.columns(3)
        with fcol1:
            selected_dates = st.date_input(
                t("filter_date_range"),
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="dashboard_date_range",
            )
        with fcol2:
            selected_crop = st.selectbox(
                t("filter_crop_type"),
                options=["ALL"] + crop_codes,
                format_func=lambda c: crop_display_map[c],
                key="dashboard_crop_filter",
            )
        with fcol3:
            selected_status = st.selectbox(
                t("filter_health_status"),
                options=status_options,
                format_func=lambda s: status_display_map[s],
                key="dashboard_status_filter",
            )

    date_range: Optional[Tuple[date, date]] = None
    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        date_range = selected_dates
    elif isinstance(selected_dates, date):
        date_range = (selected_dates, selected_dates)

    filtered_scans = filter_scans(
        all_scans,
        date_range=date_range,
        crop_filter=selected_crop,
        status_filter=selected_status,
    )

    metrics = compute_dashboard_metrics(filtered_scans)
    _render_kpi_cards(metrics, lang)

    st.divider()

    if not filtered_scans:
        st.warning(t("dashboard_filter_empty"))
        return

    # 2x2 interactive Plotly chart grid
    chart_row1_col1, chart_row1_col2 = st.columns(2)
    with chart_row1_col1:
        st.plotly_chart(
            build_disease_distribution_chart(filtered_scans, lang),
            use_container_width=True,
        )
    with chart_row1_col2:
        st.plotly_chart(
            build_crop_distribution_chart(filtered_scans, lang),
            use_container_width=True,
        )

    chart_row2_col1, chart_row2_col2 = st.columns(2)
    with chart_row2_col1:
        st.plotly_chart(
            build_health_status_chart(filtered_scans, lang),
            use_container_width=True,
        )
    with chart_row2_col2:
        st.plotly_chart(
            build_scan_activity_chart(filtered_scans, lang),
            use_container_width=True,
        )

    # Recent scans section (five most recent matching scans)
    # Rendered as clean HTML cards/table to avoid Streamlit's pyarrow dependency
    # when running TensorFlow 2.16.2 with NumPy 1.26.x.
    st.divider()
    st.subheader(f"📋 {t('recent_scans_heading')}")

    rows_html = []
    for scan in filtered_scans[:5]:
        base_info = get_disease_info(scan["class_name"])
        loc = localize_disease_info(scan["class_name"], base_info, lang)
        if scan["healthy"]:
            badge_html = (
                f'<span style="background:#e6f4ea;color:#176b3a;padding:3px 10px;'
                f'border-radius:12px;font-weight:600;font-size:12px;">'
                f'✅ {t("status_healthy_badge")}</span>'
            )
        else:
            badge_html = (
                f'<span style="background:#fef3c7;color:#b45309;padding:3px 10px;'
                f'border-radius:12px;font-weight:600;font-size:12px;">'
                f'⚠️ {t("status_disease_badge")}</span>'
            )
        rows_html.append(
            f'<tr style="border-bottom:1px solid #e2ebe1;">'
            f'<td style="padding:10px 12px;font-weight:600;">{loc["crop"]}</td>'
            f'<td style="padding:10px 12px;">{loc["disease"]}</td>'
            f'<td style="padding:10px 12px;font-weight:600;color:#176b3a;">{scan["confidence"]:.2f}%</td>'
            f'<td style="padding:10px 12px;color:#4f6354;">{scan["scan_time"]}</td>'
            f'<td style="padding:10px 12px;">{badge_html}</td>'
            f'</tr>'
        )

    table_html = (
        '<div style="overflow-x:auto;background:#ffffff;border:1px solid #d7e4d6;'
        'border-radius:10px;box-shadow:0 1px 3px rgba(23,107,58,0.06);">'
        '<table style="width:100%;border-collapse:collapse;color:#203528;font-size:14px;">'
        '<thead><tr style="background:#e8f0e7;text-align:left;">'
        f'<th style="padding:10px 12px;">{t("recent_scan_crop")}</th>'
        f'<th style="padding:10px 12px;">{t("recent_scan_disease")}</th>'
        f'<th style="padding:10px 12px;">{t("recent_scan_confidence")}</th>'
        f'<th style="padding:10px 12px;">{t("recent_scan_time")}</th>'
        f'<th style="padding:10px 12px;">{t("recent_scan_status")}</th>'
        '</tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody>'
        '</table></div>'
    )
    st.markdown(table_html, unsafe_allow_html=True)

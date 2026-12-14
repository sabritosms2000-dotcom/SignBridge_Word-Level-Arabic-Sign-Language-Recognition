import base64
import html
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Paths & Constants (read-only access to SignBridge_Dashboard_Data)
# ---------------------------------------------------------------------------
ROOT = Path(__file__).parent
DATA_DIR = ROOT / "SignBridge_Dashboard_Data"
EDA_DIR = DATA_DIR / "02_Dataset_EDA"
ST_DIR = DATA_DIR / "03_Deep_Learning" / "ST_Transformer"
BASELINES_DIR = DATA_DIR / "04_Classical_Baselines" / "LOSO_Baselines"
OTHER_BASELINES_DIR = DATA_DIR / "04_Classical_Baselines" / "Other_Experiments"
LOGS_DIR = DATA_DIR / "08_Experiment_Logs"

BG_DARK = "#140B24"
CARD_BG = "#221338"
SURFACE_DARK = "#1B0F30"
PURPLE = "#7C3AED"
PURPLE_SOFT = "#A78BFA"
GOLD = "#D4AF37"
GOLD_LIGHT = "#F5E6A8"
TEXT_LIGHT = "#F8F5FF"
TEXT_MUTED = "#C8BBE4"

STRING_COLS = {"fold": str, "held_out_signer": str, "signer": str}

st.set_page_config(
    page_title="SignBridge | Arabic Sign Language Recognition",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Theme CSS (Dark Royal Purple & Gold, Cairo Font for UI + Arabic)
# ---------------------------------------------------------------------------
THEME_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

:root {{
    --primary-color: {GOLD};
    --sb-bg: {BG_DARK};
    --sb-card: {CARD_BG};
    --sb-purple: {PURPLE};
    --sb-purple-soft: {PURPLE_SOFT};
    --sb-gold: {GOLD};
    --sb-gold-light: {GOLD_LIGHT};
    --sb-text: {TEXT_LIGHT};
    --sb-muted: {TEXT_MUTED};
}}

/* Global background and typography (preserve Streamlit Material icon font) */
.stApp {{
    background:
        radial-gradient(ellipse 80% 45% at 50% -10%, rgba(124, 58, 237, 0.22), transparent 65%),
        radial-gradient(circle at 90% 15%, rgba(212, 175, 55, 0.08), transparent 40%),
        {BG_DARK};
    color: {TEXT_LIGHT};
}}

.stApp, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp p, .stApp label, .stApp li, .stApp td, .stApp th,
.sb-hero, .sb-card, .sb-note, .sb-table-wrap,
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{
    font-family: 'Cairo', sans-serif !important;
    color: {TEXT_LIGHT};
}}

[data-testid="stIconMaterial"],
.material-symbols-rounded,
.material-icons {{
    font-family: 'Material Symbols Rounded' !important;
}}

/* Layout spacing */
.block-container {{
    padding-top: 2rem;
    padding-bottom: 3.5rem;
    max-width: 1320px;
}}

/* Top navigation bar */
header[data-testid="stHeader"] {{
    background: rgba(20, 11, 36, 0.92) !important;
    backdrop-filter: blur(12px);
    border-bottom: 1px solid rgba(212, 175, 55, 0.28);
}}

[data-testid="stToolbar"] {{
    color: {GOLD_LIGHT};
}}

/* Top navigation links/buttons */
header[data-testid="stHeader"] a,
header[data-testid="stHeader"] button,
[data-testid="stTopNav"] a,
[data-testid="stTopNav"] button,
nav[aria-label="Primary"] a {{
    font-family: 'Cairo', sans-serif !important;
    font-weight: 600 !important;
    color: {TEXT_MUTED} !important;
    border-radius: 10px !important;
    transition: color 0.2s ease, background-color 0.2s ease !important;
}}

header[data-testid="stHeader"] a:hover,
[data-testid="stTopNav"] a:hover,
nav[aria-label="Primary"] a:hover {{
    color: {GOLD_LIGHT} !important;
    background: rgba(124, 58, 237, 0.18) !important;
}}

header[data-testid="stHeader"] a[aria-current="page"],
[data-testid="stTopNav"] a[aria-current="page"],
nav[aria-label="Primary"] a[aria-current="page"] {{
    color: {GOLD_LIGHT} !important;
    background: rgba(212, 175, 55, 0.14) !important;
    border-bottom: 2px solid {GOLD} !important;
}}

/* Headings */
.sb-page-title {{
    font-size: clamp(1.8rem, 3vw, 2.4rem);
    font-weight: 800;
    letter-spacing: -0.01em;
    color: {TEXT_LIGHT};
    margin: 0 0 0.25rem 0;
}}

.sb-page-subtitle {{
    color: {TEXT_MUTED};
    font-size: 1rem;
    margin: 0 0 1.4rem 0;
}}

.sb-section-title {{
    font-size: 1.25rem;
    font-weight: 700;
    color: {GOLD_LIGHT};
    margin: 1.8rem 0 0.9rem 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}}

/* Gradient Hero */
.sb-hero {{
    background: linear-gradient(135deg, #2B1254 0%, #5B21B6 55%, #1E0F3A 100%);
    border: 1px solid rgba(212, 175, 55, 0.55);
    border-radius: 24px;
    padding: 36px 38px;
    margin-bottom: 26px;
    box-shadow:
        0 20px 50px rgba(0, 0, 0, 0.45),
        inset 0 1px 0 rgba(245, 230, 168, 0.22);
    position: relative;
    overflow: hidden;
}}

.sb-hero::after {{
    content: "";
    position: absolute;
    top: -40%;
    right: -10%;
    width: 340px;
    height: 340px;
    background: radial-gradient(circle, rgba(212, 175, 55, 0.18), transparent 70%);
    pointer-events: none;
}}

.sb-hero-eyebrow {{
    display: inline-block;
    font-size: 0.85rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: {GOLD_LIGHT};
    background: rgba(212, 175, 55, 0.14);
    border: 1px solid rgba(212, 175, 55, 0.4);
    padding: 4px 14px;
    border-radius: 999px;
    margin-bottom: 14px;
}}

.sb-hero-number {{
    font-size: clamp(3.4rem, 7vw, 5.5rem);
    font-weight: 800;
    line-height: 1.05;
    background: linear-gradient(135deg, {GOLD_LIGHT} 0%, {GOLD} 60%, #FDE68A 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 4px 0 10px 0;
    filter: drop-shadow(0 4px 18px rgba(212, 175, 55, 0.25));
}}

.sb-hero-caption {{
    font-size: 1.08rem;
    color: {TEXT_LIGHT};
    opacity: 0.94;
    margin: 0 0 18px 0;
    max-width: 700px;
}}

.sb-hero-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
}}

.sb-pill {{
    background: rgba(20, 11, 36, 0.55);
    border: 1px solid rgba(212, 175, 55, 0.35);
    border-radius: 12px;
    padding: 8px 16px;
    font-size: 0.94rem;
    color: {TEXT_LIGHT};
}}

.sb-pill strong {{
    color: {GOLD_LIGHT};
    font-weight: 700;
}}

/* Responsive Card Grid */
.sb-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 18px;
    margin-bottom: 24px;
}}

.sb-grid-2 {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
    gap: 20px;
    margin-bottom: 24px;
}}

.sb-card {{
    background: {CARD_BG};
    border: 1px solid rgba(212, 175, 55, 0.34);
    border-radius: 18px;
    padding: 22px 24px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28);
    transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
}}

.sb-card:hover {{
    transform: translateY(-3px);
    border-color: {GOLD};
    box-shadow: 0 14px 32px rgba(124, 58, 237, 0.22), 0 0 18px rgba(212, 175, 55, 0.14);
}}

.sb-card-label {{
    font-size: 0.88rem;
    font-weight: 600;
    color: {TEXT_MUTED};
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 6px;
}}

.sb-card-value {{
    font-size: 2.15rem;
    font-weight: 800;
    color: {GOLD_LIGHT};
    line-height: 1.15;
    margin-bottom: 8px;
}}

.sb-card-sub {{
    font-size: 0.92rem;
    color: {TEXT_MUTED};
    line-height: 1.45;
}}

.sb-badge {{
    display: inline-block;
    font-size: 0.78rem;
    font-weight: 700;
    color: {GOLD_LIGHT};
    background: rgba(124, 58, 237, 0.28);
    border: 1px solid rgba(212, 175, 55, 0.38);
    border-radius: 999px;
    padding: 2px 10px;
    margin-top: 8px;
}}

/* Gold progress bar */
.sb-bar-track {{
    width: 100%;
    height: 8px;
    background: rgba(124, 58, 237, 0.24);
    border-radius: 999px;
    margin: 10px 0 12px 0;
    overflow: hidden;
}}

.sb-bar-fill {{
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, {PURPLE} 0%, {GOLD} 70%, {GOLD_LIGHT} 100%);
}}

/* Subtle accuracy/context note */
.sb-note {{
    background: rgba(34, 19, 56, 0.82);
    border: 1px solid rgba(212, 175, 55, 0.22);
    border-left: 3px solid {GOLD};
    border-radius: 12px;
    padding: 12px 16px;
    margin: 10px 0 22px 0;
    font-size: 0.92rem;
    color: {TEXT_MUTED};
    line-height: 1.5;
}}

.sb-note strong {{
    color: {GOLD_LIGHT};
}}

/* Styled HTML Data Table (guarantees Cairo font + RTL Arabic support) */
.sb-table-wrap {{
    background: {CARD_BG};
    border: 1px solid rgba(212, 175, 55, 0.32);
    border-radius: 16px;
    overflow-x: auto;
    margin: 10px 0 22px 0;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
}}

.sb-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.95rem;
}}

.sb-table thead th {{
    background: rgba(124, 58, 237, 0.24);
    color: {GOLD_LIGHT};
    font-weight: 700;
    text-align: left;
    padding: 13px 16px;
    border-bottom: 1px solid rgba(212, 175, 55, 0.38);
    white-space: nowrap;
}}

.sb-table tbody td {{
    padding: 11px 16px;
    border-bottom: 1px solid rgba(212, 175, 55, 0.12);
    color: {TEXT_LIGHT};
    vertical-align: middle;
}}

.sb-table tbody tr:last-child td {{
    border-bottom: none;
}}

.sb-table tbody tr:hover td {{
    background: rgba(124, 58, 237, 0.14);
}}

.sb-ar {{
    font-family: 'Cairo', sans-serif !important;
    font-weight: 600;
    font-size: 1.03rem;
    color: {GOLD_LIGHT};
    direction: rtl;
    unicode-bidi: isolate;
    text-align: right;
}}

/* Streamlit widget styling */
div[data-testid="stRadio"] > div {{
    background: {CARD_BG};
    border: 1px solid rgba(212, 175, 55, 0.28);
    border-radius: 12px;
    padding: 8px 14px;
    display: inline-flex;
}}

div[data-testid="stRadio"] [data-baseweb="radio"] > div:first-child {{
    border-color: {GOLD} !important;
}}

div[data-testid="stRadio"] input:checked + div {{
    background-color: {GOLD} !important;
}}

div[data-testid="stSlider"] [role="slider"] {{
    background-color: {GOLD} !important;
    border-color: {GOLD_LIGHT} !important;
}}

div[data-testid="stSlider"] [data-testid="stSliderTickBar"],
div[data-testid="stSlider"] [data-testid="stSliderThumbValue"] {{
    color: {GOLD_LIGHT} !important;
}}

div[data-baseweb="select"] > div {{
    background-color: {CARD_BG} !important;
    border-color: rgba(212, 175, 55, 0.38) !important;
    color: {TEXT_LIGHT} !important;
    border-radius: 12px !important;
}}

div[data-baseweb="select"] svg {{
    fill: {GOLD_LIGHT} !important;
}}

div[data-testid="stPlotlyChart"] {{
    background: {CARD_BG};
    border: 1px solid rgba(212, 175, 55, 0.3);
    border-radius: 18px;
    padding: 12px 14px 6px 14px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    margin-bottom: 18px;
}}

.sb-img-card {{
    background: {CARD_BG};
    border: 1px solid rgba(212, 175, 55, 0.34);
    border-radius: 18px;
    padding: 18px 20px;
    transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
}}

.sb-img-card:hover {{
    transform: translateY(-3px);
    border-color: {GOLD};
    box-shadow: 0 12px 30px rgba(124, 58, 237, 0.22);
}}

.sb-img-title {{
    font-size: 1.05rem;
    font-weight: 700;
    color: {GOLD_LIGHT};
    margin-bottom: 12px;
}}

.sb-img-card img {{
    width: 100%;
    border-radius: 12px;
    border: 1px solid rgba(212, 175, 55, 0.2);
}}
</style>
"""


# ---------------------------------------------------------------------------
# Data Loading & UI Helpers
# ---------------------------------------------------------------------------
@st.cache_data
def read_csv_data(path: Path) -> pd.DataFrame:
    """Read a CSV file with utf-8-sig encoding and string-safe ID columns."""
    return pd.read_csv(path, encoding="utf-8-sig", dtype=STRING_COLS)


@st.cache_data
def load_image_b64(path: Path) -> str:
    """Encode an image file as base64 for styled card rendering."""
    return base64.b64encode(path.read_bytes()).decode("ascii")


def style_plotly(fig: go.Figure, height: int = 420) -> go.Figure:
    """Apply the dark royal purple and gold Plotly theme."""
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(20, 11, 36, 0.55)",
        font=dict(family="Cairo, sans-serif", color=TEXT_LIGHT, size=13),
        title_font=dict(family="Cairo, sans-serif", color=GOLD_LIGHT, size=17),
        legend=dict(
            bgcolor="rgba(20, 11, 36, 0.65)",
            bordercolor="rgba(212, 175, 55, 0.28)",
            borderwidth=1,
            font=dict(color=TEXT_LIGHT),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
        margin=dict(l=24, r=24, t=54, b=28),
        hoverlabel=dict(
            bgcolor=CARD_BG,
            bordercolor=GOLD,
            font=dict(family="Cairo, sans-serif", color=TEXT_LIGHT),
        ),
    )
    fig.update_xaxes(
        gridcolor="rgba(167, 139, 250, 0.12)",
        zerolinecolor="rgba(212, 175, 55, 0.2)",
        tickfont=dict(color=TEXT_LIGHT),
        title_font=dict(color=TEXT_MUTED),
    )
    fig.update_yaxes(
        gridcolor="rgba(167, 139, 250, 0.14)",
        zerolinecolor="rgba(212, 175, 55, 0.2)",
        tickfont=dict(color=TEXT_LIGHT),
        title_font=dict(color=TEXT_MUTED),
    )
    return fig


def clean_html(markup: str) -> str:
    """Strip leading indentation and blank lines so Markdown never renders HTML as code."""
    return "\n".join(line.strip() for line in markup.splitlines() if line.strip())


def render_html(markup: str, target=None) -> None:
    """Render cleaned HTML safely inside Streamlit."""
    (target or st).markdown(clean_html(markup), unsafe_allow_html=True)


def render_note(title: str, body: str) -> None:
    """Render a subtle, gold-accented accuracy or context note."""
    render_html(f'<div class="sb-note"><strong>{title}:</strong> {body}</div>')


def render_table(df: pd.DataFrame, arabic_cols: set[str] | None = None) -> None:
    """Render a styled HTML table with Cairo font and proper Arabic direction."""
    arabic_cols = arabic_cols or set()
    headers = "".join(f"<th>{col}</th>" for col in df.columns)
    body_rows = []
    for _, row in df.iterrows():
        cells = []
        for col in df.columns:
            val = row[col]
            text = html.escape("" if pd.isna(val) else str(val))
            if col in arabic_cols:
                cells.append(f'<td class="sb-ar" dir="rtl">{text}</td>')
            else:
                cells.append(f"<td>{text}</td>")
        body_rows.append(f"<tr>{''.join(cells)}</tr>")
    table_html = (
        '<div class="sb-table-wrap"><table class="sb-table">'
        f"<thead><tr>{headers}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody>"
        "</table></div>"
    )
    render_html(table_html)


def render_page_header(title: str, subtitle: str) -> None:
    """Render a uniform page title and subtitle."""
    render_html(
        f'<h1 class="sb-page-title">{title}</h1>'
        f'<p class="sb-page-subtitle">{subtitle}</p>'
    )


# ---------------------------------------------------------------------------
# Page 1: Overview
# ---------------------------------------------------------------------------
def page_overview() -> None:
    df = read_csv_data(ST_DIR / "Ensemble_Results" / "ensemble_results.csv")
    ens = df[df["mode"].str.contains("ensemble", case=False, na=False)].copy()
    single = df[df["mode"].str.contains("single", case=False, na=False)].copy()

    mean_top1, std_top1 = ens["top1"].mean(), ens["top1"].std()
    mean_top5, std_top5 = ens["top5"].mean(), ens["top5"].std()
    mean_f1, std_f1 = ens["f1"].mean(), ens["f1"].std()
    single_mean_top1 = single["top1"].mean()
    gain_top1 = mean_top1 - single_mean_top1

    render_html(
        f"""
        <div class="sb-hero">
            <div class="sb-hero-eyebrow">SignBridge · ST-Transformer v2 · 3-Fold LOSO</div>
            <div class="sb-hero-number">{mean_top1:.2f}%</div>
            <p class="sb-hero-caption">
                Mean unseen-signer Top-1 accuracy across all 3 held-out signers (3-seed probability ensemble, 502 Arabic sign words).
            </p>
            <div class="sb-hero-pills">
                <div class="sb-pill">Top-1: <strong>{mean_top1:.2f}% ± {std_top1:.2f}%</strong></div>
                <div class="sb-pill">Top-5: <strong>{mean_top5:.2f}% ± {std_top5:.2f}%</strong></div>
                <div class="sb-pill">Macro F1: <strong>{mean_f1:.2f}% ± {std_f1:.2f}%</strong></div>
                <div class="sb-pill">Ensemble Gain: <strong>+{gain_top1:.2f} pts</strong> vs single model</div>
            </div>
        </div>
        """
    )

    render_html('<div class="sb-section-title">Held-Out Signer Performance (Ensemble)</div>')

    single_by_fold = single.set_index("fold")
    signer_cards = []
    for row in ens.itertuples():
        single_top1 = float(single_by_fold.loc[row.fold, "top1"])
        delta = row.top1 - single_top1
        signer_cards.append(
            f"""
            <div class="sb-card">
                <div class="sb-card-label">Held-Out Signer {row.fold}</div>
                <div class="sb-card-value">{row.top1:.2f}%</div>
                <div class="sb-bar-track"><div class="sb-bar-fill" style="width:{min(row.top1, 100):.1f}%"></div></div>
                <div class="sb-card-sub">
                    Top-5: <strong style="color:{GOLD_LIGHT};">{row.top5:.2f}%</strong> &nbsp;·&nbsp;
                    Macro F1: <strong style="color:{GOLD_LIGHT};">{row.f1:.2f}%</strong>
                </div>
                <div class="sb-badge">+{delta:.2f} pts over single mean</div>
            </div>
            """
        )
    render_html(f'<div class="sb-grid">{"".join(signer_cards)}</div>')

    render_html('<div class="sb-section-title">Single Model vs. 3-Seed Ensemble</div>')
    metric_map = {
        "Top-1 Accuracy (%)": "top1",
        "Top-5 Accuracy (%)": "top5",
        "Macro F1 (%)": "f1",
    }
    selected_label = st.radio("Metric", list(metric_map.keys()), horizontal=True, label_visibility="collapsed")
    metric_col = metric_map[selected_label]

    plot_df = df.copy()
    plot_df["Signer"] = "Signer " + plot_df["fold"].astype(str)
    fig = px.bar(
        plot_df,
        x="Signer",
        y=metric_col,
        color="mode",
        barmode="group",
        text_auto=".2f",
        color_discrete_map={
            "single (mean of 3 seeds)": PURPLE,
            "ensemble (3 seeds)": GOLD,
        },
        labels={"Signer": "Held-Out Signer", metric_col: selected_label, "mode": "Evaluation Mode"},
        title=f"{selected_label} by Held-Out Signer",
    )
    fig.update_traces(texttemplate="%{y:.2f}%", textposition="outside", cliponaxis=False)
    fig.update_yaxes(range=[0, 108])
    st.plotly_chart(style_plotly(fig, height=430), width="stretch")

    display_df = df.rename(
        columns={
            "fold": "Held-Out Signer",
            "mode": "Mode",
            "top1": "Top-1 (%)",
            "top5": "Top-5 (%)",
            "f1": "Macro F1 (%)",
        }
    ).copy()
    for col in ["Top-1 (%)", "Top-5 (%)", "Macro F1 (%)"]:
        display_df[col] = display_df[col].map(lambda v: f"{v:.2f}")
    render_table(display_df)


# ---------------------------------------------------------------------------
# Page 2: Folds and Seeds
# ---------------------------------------------------------------------------
def page_folds_and_seeds() -> None:
    render_page_header(
        "Folds and Seeds",
        "All 9 ST-Transformer v2 runs across 3 Leave-One-Signer-Out folds and 3 random seeds (42, 43, 44).",
    )

    df = read_csv_data(LOGS_DIR / "results_9_runs.csv")
    df["seed_str"] = "Seed " + df["seed"].astype(str)
    df["signer_label"] = "Fold " + df["fold"].astype(str) + " (Signer " + df["held_out_signer"].astype(str) + ")"

    best_row = df.loc[df["unseen_top1"].idxmax()]
    cards_html = f"""
    <div class="sb-grid">
        <div class="sb-card">
            <div class="sb-card-label">Mean Unseen Top-1 (9 runs)</div>
            <div class="sb-card-value">{df['unseen_top1'].mean():.2f}%</div>
            <div class="sb-card-sub">Std across runs: ± {df['unseen_top1'].std():.2f}%</div>
        </div>
        <div class="sb-card">
            <div class="sb-card-label">Mean Unseen Top-5 (9 runs)</div>
            <div class="sb-card-value">{df['unseen_top5'].mean():.2f}%</div>
            <div class="sb-card-sub">Std across runs: ± {df['unseen_top5'].std():.2f}%</div>
        </div>
        <div class="sb-card">
            <div class="sb-card-label">Mean Unseen Macro F1</div>
            <div class="sb-card-value">{df['unseen_macro_f1'].mean():.2f}%</div>
            <div class="sb-card-sub">Std across runs: ± {df['unseen_macro_f1'].std():.2f}%</div>
        </div>
        <div class="sb-card">
            <div class="sb-card-label">Best Single Run</div>
            <div class="sb-card-value">{best_row['unseen_top1']:.2f}%</div>
            <div class="sb-card-sub">Fold {best_row['fold']} · Signer {best_row['held_out_signer']} · Seed {best_row['seed']}</div>
        </div>
    </div>
    """
    render_html(cards_html)

    metric_map = {
        "Unseen Top-1 (%)": "unseen_top1",
        "Unseen Top-5 (%)": "unseen_top5",
        "Unseen Macro F1 (%)": "unseen_macro_f1",
    }
    selected_metric = st.radio("Run Metric", list(metric_map.keys()), horizontal=True, label_visibility="collapsed")
    metric_col = metric_map[selected_metric]

    fig_runs = px.bar(
        df,
        x="signer_label",
        y=metric_col,
        color="seed_str",
        barmode="group",
        color_discrete_map={"Seed 42": GOLD, "Seed 43": PURPLE, "Seed 44": PURPLE_SOFT},
        labels={"signer_label": "Fold / Held-Out Signer", metric_col: selected_metric, "seed_str": "Seed"},
        title=f"Per-Run {selected_metric} Across Folds and Seeds",
    )
    fig_runs.update_traces(texttemplate="%{y:.2f}%", textposition="outside", cliponaxis=False)
    fig_runs.update_yaxes(range=[0, 108])
    st.plotly_chart(style_plotly(fig_runs, height=430), width="stretch")

    render_html('<div class="sb-section-title">Training Curve Explorer</div>')
    col_fold, col_seed = st.columns(2)
    fold_choice = col_fold.selectbox(
        "Select Fold",
        [1, 2, 3],
        format_func=lambda f: f"Fold {f} (Held-out Signer 0{f})",
    )
    seed_choice = col_seed.selectbox(
        "Select Seed",
        ["All seeds (42, 43, 44)", 42, 43, 44],
    )

    if seed_choice == "All seeds (42, 43, 44)":
        hist_frames = []
        for s in [42, 43, 44]:
            h = read_csv_data(ST_DIR / f"Fold_{fold_choice}" / f"seed{s}" / "history.csv").copy()
            h["val_acc_pct"] = h["val_acc"] * 100.0
            h["Seed"] = f"Seed {s}"
            hist_frames.append(h)
        hist_all = pd.concat(hist_frames, ignore_index=True)
        fig_hist = px.line(
            hist_all,
            x="epoch",
            y="val_acc_pct",
            color="Seed",
            color_discrete_map={"Seed 42": GOLD, "Seed 43": PURPLE, "Seed 44": GOLD_LIGHT},
            labels={"epoch": "Epoch", "val_acc_pct": "Validation Accuracy (%)"},
            title=f"Validation Accuracy Curves — Fold {fold_choice} (All Seeds)",
        )
        fig_hist.update_traces(line=dict(width=2.6))
        fig_hist.update_yaxes(range=[0, 102])
        st.plotly_chart(style_plotly(fig_hist, height=400), width="stretch")
    else:
        hist = read_csv_data(ST_DIR / f"Fold_{fold_choice}" / f"seed{seed_choice}" / "history.csv").copy()
        hist["val_acc_pct"] = hist["val_acc"] * 100.0
        peak_row = hist.loc[hist["val_acc_pct"].idxmax()]
        run_match = df[(df["fold"] == str(fold_choice)) & (df["seed"] == int(seed_choice))].iloc[0]

        render_html(
            f"""
            <div class="sb-grid">
                <div class="sb-card">
                    <div class="sb-card-label">Peak Validation Accuracy</div>
                    <div class="sb-card-value">{peak_row['val_acc_pct']:.2f}%</div>
                    <div class="sb-card-sub">Reached at epoch {int(peak_row['epoch'])} of {int(hist['epoch'].max())}</div>
                </div>
                <div class="sb-card">
                    <div class="sb-card-label">Final Epoch Validation</div>
                    <div class="sb-card-value">{hist['val_acc_pct'].iloc[-1]:.2f}%</div>
                    <div class="sb-card-sub">Epoch {int(hist['epoch'].iloc[-1])}</div>
                </div>
                <div class="sb-card">
                    <div class="sb-card-label">Held-Out Test Top-1</div>
                    <div class="sb-card-value">{run_match['unseen_top1']:.2f}%</div>
                    <div class="sb-card-sub">Unseen Signer {run_match['held_out_signer']} · Macro F1 {run_match['unseen_macro_f1']:.2f}%</div>
                </div>
            </div>
            """
        )

        fig_hist = px.line(
            hist,
            x="epoch",
            y="val_acc_pct",
            labels={"epoch": "Epoch", "val_acc_pct": "Validation Accuracy (%)"},
            title=f"Validation Accuracy Curve — Fold {fold_choice}, Seed {seed_choice}",
        )
        fig_hist.update_traces(line=dict(color=GOLD, width=3))
        fig_hist.update_yaxes(range=[0, 102])
        st.plotly_chart(style_plotly(fig_hist, height=400), width="stretch")

    render_html('<div class="sb-section-title">Unseen-Signer Run Metrics</div>')
    render_note(
        "Accuracy reporting note",
        "All metrics below are measured on the held-out unseen signer. Seen-signer fit scores from training logs are excluded because they measure training-set fit, not generalization accuracy.",
    )

    runs_table = df[
        [
            "fold",
            "held_out_signer",
            "seed",
            "unseen_top1",
            "unseen_top5",
            "unseen_macro_precision",
            "unseen_macro_recall",
            "unseen_macro_f1",
        ]
    ].rename(
        columns={
            "fold": "Fold",
            "held_out_signer": "Held-Out Signer",
            "seed": "Seed",
            "unseen_top1": "Top-1 (%)",
            "unseen_top5": "Top-5 (%)",
            "unseen_macro_precision": "Macro Precision (%)",
            "unseen_macro_recall": "Macro Recall (%)",
            "unseen_macro_f1": "Macro F1 (%)",
        }
    ).copy()
    for col in ["Top-1 (%)", "Top-5 (%)", "Macro Precision (%)", "Macro Recall (%)", "Macro F1 (%)"]:
        runs_table[col] = runs_table[col].map(lambda v: f"{v:.2f}")
    render_table(runs_table)


# ---------------------------------------------------------------------------
# Page 3: Dataset
# ---------------------------------------------------------------------------
def page_dataset() -> None:
    render_page_header(
        "Dataset (KArSL-502)",
        "Recording counts per signer group and exploratory keypoint statistics.",
    )

    counts = read_csv_data(EDA_DIR / "dataset_counts.csv")
    total_recs = int(counts["recordings"].sum())
    train_recs = int(counts.loc[counts["split"] == "train", "recordings"].sum())
    test_recs = int(counts.loc[counts["split"] == "test", "recordings"].sum())
    num_classes = int(counts["classes"].max())
    num_signers = int(counts["signer"].nunique())

    render_html(
        f"""
        <div class="sb-grid">
            <div class="sb-card">
                <div class="sb-card-label">Total Recordings</div>
                <div class="sb-card-value">{total_recs:,}</div>
                <div class="sb-card-sub">Across {num_signers} signer/part groups</div>
            </div>
            <div class="sb-card">
                <div class="sb-card-label">Training Split</div>
                <div class="sb-card-value">{train_recs:,}</div>
                <div class="sb-card-sub">{train_recs / total_recs * 100:.1f}% of dataset</div>
            </div>
            <div class="sb-card">
                <div class="sb-card-label">Test Split</div>
                <div class="sb-card-value">{test_recs:,}</div>
                <div class="sb-card-sub">{test_recs / total_recs * 100:.1f}% of dataset</div>
            </div>
            <div class="sb-card">
                <div class="sb-card-label">Word-Level Classes</div>
                <div class="sb-card-value">{num_classes}</div>
                <div class="sb-card-sub">Arabic Sign Language vocabulary</div>
            </div>
        </div>
        """
    )

    plot_counts = counts.copy()
    plot_counts["Signer"] = "Signer " + plot_counts["signer"].astype(str)
    plot_counts["Split"] = plot_counts["split"].str.title()
    fig_counts = px.bar(
        plot_counts,
        x="Signer",
        y="recordings",
        color="Split",
        barmode="group",
        color_discrete_map={"Train": PURPLE, "Test": GOLD},
        labels={"Signer": "Signer Group", "recordings": "Recordings", "Split": "Split"},
        title="Dataset Split Distribution by Signer",
    )
    fig_counts.update_traces(texttemplate="%{y:,}", textposition="outside", cliponaxis=False)
    fig_counts.update_yaxes(range=[0, plot_counts["recordings"].max() * 1.15])
    st.plotly_chart(style_plotly(fig_counts, height=390), width="stretch")

    display_counts = counts.rename(
        columns={
            "signer": "Signer",
            "split": "Split",
            "recordings": "Recordings",
            "classes": "Classes",
            "min per class": "Min / Class",
            "max per class": "Max / Class",
        }
    ).copy()
    display_counts["Recordings"] = display_counts["Recordings"].map(lambda v: f"{int(v):,}")
    render_table(display_counts)

    render_html('<div class="sb-section-title">Exploratory Data Analysis Figures</div>')
    render_note(
        "Sampled EDA note",
        "Recording counts above reflect the full dataset, whereas the EDA figures below were computed from a sample (every 10th class, up to 8 recordings per sampled class).",
    )

    title_map = {
        "fig1_recordings_per_signer": "Recordings per Signer",
        "fig2_sequence_length": "Sequence Length Distribution",
        "fig3_missing_parts": "Missing Landmark Parts",
        "fig4_hand_outliers": "Hand Landmark Outliers",
    }
    images = sorted(EDA_DIR.glob("*.png"))
    cols = st.columns(2)
    for idx, img_path in enumerate(images):
        label = title_map.get(img_path.stem, img_path.stem.replace("_", " ").title())
        b64 = load_image_b64(img_path)
        render_html(
            f"""
            <div class="sb-img-card" style="margin-bottom:18px;">
                <div class="sb-img-title">{label}</div>
                <img src="data:image/png;base64,{b64}" alt="{label}" />
            </div>
            """,
            target=cols[idx % 2],
        )


# ---------------------------------------------------------------------------
# Page 4: Baselines
# ---------------------------------------------------------------------------
def page_baselines() -> None:
    render_page_header(
        "Classical Baselines (LOSO)",
        "Four classical machine learning baselines evaluated under the 3-fold Leave-One-Signer-Out protocol, compared against ST-Transformer.",
    )

    render_note(
        "Feature pipeline note",
        "The LOSO classical baselines (Linear SVM, kNN, Random Forest) use hand landmarks only (8 sampled frames, x/y coordinates, 672 features per recording). The previous RBF-SVM (C=100, augmentation) experiment is included from improve_results.csv (Macro F1 unavailable). ST-Transformer uses 184 pose, face, and hand landmarks across 50 frames.",
    )

    df_loso = read_csv_data(BASELINES_DIR / "baselines_loso_results.csv")

    # Load previous RBF-SVM (C=100, n_aug=1) from improve_results.csv
    imp_df = read_csv_data(OTHER_BASELINES_DIR / "improve_results.csv")
    rbf_sub = imp_df[imp_df["n_aug"] == 1].copy()
    rbf_df = pd.DataFrame(
        {
            "model": "RBF-SVM (C=100, aug., previous exp.)",
            "fold": rbf_sub["held"].astype(int).astype(str).str.zfill(2),
            "top1": rbf_sub["top1"] * 100.0,
            "top5": rbf_sub["top5"] * 100.0,
            "f1": float("nan"),
        }
    )

    # Order models: Linear SVM, kNN, Random Forest, RBF-SVM
    df = pd.concat([df_loso, rbf_df], ignore_index=True)
    model_order = [
        "Linear SVM (alpha tuned per fold)",
        "kNN (k=5, cosine)",
        "Random Forest (100 trees)",
        "RBF-SVM (C=100, aug., previous exp.)",
    ]
    df["model"] = pd.Categorical(df["model"], categories=model_order, ordered=True)
    df = df.sort_values(["fold", "model"]).reset_index(drop=True)

    summary = (
        df.groupby("model", sort=False, observed=True)
        .agg(
            top1_mean=("top1", "mean"),
            top1_std=("top1", "std"),
            top5_mean=("top5", "mean"),
            top5_std=("top5", "std"),
            f1_mean=("f1", "mean"),
            f1_std=("f1", "std"),
        )
        .reset_index()
    )

    cards = []
    for row in summary.itertuples():
        f1_text = f"{row.f1_mean:.2f}%" if pd.notna(row.f1_mean) else "N/A"
        cards.append(
            f"""
            <div class="sb-card">
                <div class="sb-card-label">{row.model}</div>
                <div class="sb-card-value">{row.top1_mean:.2f}%</div>
                <div class="sb-bar-track"><div class="sb-bar-fill" style="width:{min(row.top1_mean, 100):.1f}%"></div></div>
                <div class="sb-card-sub">
                    Top-1 Std: ± {row.top1_std:.2f}%<br/>
                    Top-5: <strong style="color:{GOLD_LIGHT};">{row.top5_mean:.2f}%</strong> &nbsp;·&nbsp;
                    Macro F1: <strong style="color:{GOLD_LIGHT};">{f1_text}</strong>
                </div>
            </div>
            """
        )
    render_html(f'<div class="sb-grid">{"".join(cards)}</div>')

    metric_map = {
        "Top-1 Accuracy (%)": "top1",
        "Top-5 Accuracy (%)": "top5",
        "Macro F1 (%)": "f1",
    }
    selected_label = st.radio("Baseline Metric", list(metric_map.keys()), horizontal=True, label_visibility="collapsed")
    metric_col = metric_map[selected_label]

    plot_df = df.dropna(subset=[metric_col]).copy()
    plot_df["Signer"] = "Signer " + plot_df["fold"].astype(str)
    fig = px.bar(
        plot_df,
        x="Signer",
        y=metric_col,
        color="model",
        barmode="group",
        color_discrete_sequence=[PURPLE_SOFT, "#C084FC", PURPLE, GOLD],
        labels={"Signer": "Held-Out Signer", metric_col: selected_label, "model": "Model"},
        title=f"Classical Baselines — {selected_label} by Held-Out Signer",
    )
    fig.update_traces(texttemplate="%{y:.2f}%", textposition="outside", cliponaxis=False)
    fig.update_yaxes(range=[0, 105])
    st.plotly_chart(style_plotly(fig, height=430), width="stretch")

    render_html('<div class="sb-section-title">Mean ± Standard Deviation Across 3 Folds</div>')
    summary_table = pd.DataFrame(
        {
            "Model": summary["model"].astype(str),
            "Top-1 (%)": [f"{r.top1_mean:.2f} ± {r.top1_std:.2f}" for r in summary.itertuples()],
            "Top-5 (%)": [f"{r.top5_mean:.2f} ± {r.top5_std:.2f}" for r in summary.itertuples()],
            "Macro F1 (%)": [
                f"{r.f1_mean:.2f} ± {r.f1_std:.2f}" if pd.notna(r.f1_mean) else "N/A"
                for r in summary.itertuples()
            ],
        }
    )
    render_table(summary_table)

    render_html('<div class="sb-section-title">Per-Fold Baseline Results</div>')
    fold_table = df.rename(
        columns={
            "model": "Model",
            "fold": "Held-Out Signer",
            "top1": "Top-1 (%)",
            "top5": "Top-5 (%)",
            "f1": "Macro F1 (%)",
        }
    ).copy()
    fold_table["Model"] = fold_table["Model"].astype(str)
    for col in ["Top-1 (%)", "Top-5 (%)", "Macro F1 (%)"]:
        fold_table[col] = fold_table[col].map(lambda v: f"{v:.2f}" if pd.notna(v) else "N/A")
    render_table(fold_table)

    # Full unseen-signer comparison: Classical Baselines vs ST-Transformer (v1 & v2)
    v1_df = read_csv_data(ST_DIR / "Previous_Experiments" / "LOSO_final_summary.csv").set_index("Metric")
    ens_all = read_csv_data(ST_DIR / "Ensemble_Results" / "ensemble_results.csv")
    v2_single = ens_all[ens_all["mode"].str.contains("single", case=False, na=False)]
    v2_ens = ens_all[ens_all["mode"].str.contains("ensemble", case=False, na=False)]

    full_rows = []
    for r in summary.itertuples():
        full_rows.append(
            {
                "Model": str(r.model),
                "Top-1 (%)": f"{r.top1_mean:.2f} ± {r.top1_std:.2f}",
                "Top-5 (%)": f"{r.top5_mean:.2f} ± {r.top5_std:.2f}",
                "Macro F1 (%)": f"{r.f1_mean:.2f} ± {r.f1_std:.2f}" if pd.notna(r.f1_mean) else "N/A",
                "Top1_Mean": float(r.top1_mean),
            }
        )

    full_rows.extend(
        [
            {
                "Model": "ST-Transformer v1 (Initial setup)",
                "Top-1 (%)": f"{float(v1_df.loc['top1_accuracy', 'Mean (%)']):.2f} ± {float(v1_df.loc['top1_accuracy', 'Std (%)']):.2f}",
                "Top-5 (%)": f"{float(v1_df.loc['top5_accuracy', 'Mean (%)']):.2f} ± {float(v1_df.loc['top5_accuracy', 'Std (%)']):.2f}",
                "Macro F1 (%)": f"{float(v1_df.loc['macro_f1', 'Mean (%)']):.2f} ± {float(v1_df.loc['macro_f1', 'Std (%)']):.2f}",
                "Top1_Mean": float(v1_df.loc["top1_accuracy", "Mean (%)"]),
            },
            {
                "Model": "ST-Transformer v2 (Single model, final setup)",
                "Top-1 (%)": f"{v2_single['top1'].mean():.2f} ± {v2_single['top1'].std():.2f}",
                "Top-5 (%)": f"{v2_single['top5'].mean():.2f} ± {v2_single['top5'].std():.2f}",
                "Macro F1 (%)": f"{v2_single['f1'].mean():.2f} ± {v2_single['f1'].std():.2f}",
                "Top1_Mean": float(v2_single["top1"].mean()),
            },
            {
                "Model": "ST-Transformer v2 (3-Seed Ensemble)",
                "Top-1 (%)": f"{v2_ens['top1'].mean():.2f} ± {v2_ens['top1'].std():.2f}",
                "Top-5 (%)": f"{v2_ens['top5'].mean():.2f} ± {v2_ens['top5'].std():.2f}",
                "Macro F1 (%)": f"{v2_ens['f1'].mean():.2f} ± {v2_ens['f1'].std():.2f}",
                "Top1_Mean": float(v2_ens["top1"].mean()),
            },
        ]
    )
    full_comp_df = pd.DataFrame(full_rows)

    render_html('<div class="sb-section-title">All Unseen-Signer Models Comparison (Baselines vs. ST-Transformer)</div>')
    fig_all = px.bar(
        full_comp_df,
        x="Top1_Mean",
        y="Model",
        orientation="h",
        color="Top1_Mean",
        color_continuous_scale=[PURPLE_SOFT, PURPLE, GOLD],
        labels={"Top1_Mean": "Mean Top-1 Accuracy (%)", "Model": ""},
        title="Unseen-Signer (LOSO) Top-1 Accuracy Progression",
    )
    fig_all.update_traces(texttemplate="%{x:.2f}%", textposition="outside", cliponaxis=False)
    fig_all.update_layout(coloraxis_showscale=False, yaxis={"categoryorder": "total ascending"})
    fig_all.update_xaxes(range=[0, 95])
    st.plotly_chart(style_plotly(fig_all, height=400), width="stretch")

    render_table(full_comp_df[["Model", "Top-1 (%)", "Top-5 (%)", "Macro F1 (%)"]])


# ---------------------------------------------------------------------------
# Page 5: Error Analysis
# ---------------------------------------------------------------------------
def page_error_analysis() -> None:
    render_page_header(
        "Error Analysis",
        "Most frequent sign confusions and weakest-performing classes in Arabic Sign Language.",
    )

    render_note(
        "Model version note",
        "These summaries come from the collected final-fold error analysis report files; the exact model version that produced them is unconfirmed.",
    )

    conf = read_csv_data(ST_DIR / "Error_Analysis" / "report_top_confusions.csv")
    worst = read_csv_data(ST_DIR / "Error_Analysis" / "report_worst_classes.csv")

    max_conf = conf.iloc[0]
    zero_acc_count = int((worst["mean"] == 0).sum())

    render_html(
        f"""
        <div class="sb-grid">
            <div class="sb-card">
                <div class="sb-card-label">Top Confusion Pairs Listed</div>
                <div class="sb-card-value">{len(conf)}</div>
                <div class="sb-card-sub">Highest count: {int(max_conf['count'])} errors</div>
            </div>
            <div class="sb-card">
                <div class="sb-card-label">Most Frequent Confusion</div>
                <div class="sb-card-value" style="font-size:1.35rem; line-height:1.5;">
                    True: <span class="sb-ar" dir="rtl">{html.escape(str(max_conf['true_label']))}</span><br/>
                    Pred: <span class="sb-ar" dir="rtl">{html.escape(str(max_conf['pred_label']))}</span>
                </div>
                <div class="sb-card-sub">True ID {max_conf['true']} predicted as ID {max_conf['pred']} ({int(max_conf['count'])} times)</div>
            </div>
            <div class="sb-card">
                <div class="sb-card-label">Weakest Classes Listed</div>
                <div class="sb-card-value">{len(worst)}</div>
                <div class="sb-card-sub">{zero_acc_count} class with 0.0% mean recall across folds</div>
            </div>
        </div>
        """
    )

    col_left, col_right = st.columns([1.05, 1.0], gap="large")

    with col_left:
        render_html('<div class="sb-section-title">Top Confused Sign Pairs</div>')
        top_n = st.slider("Pairs to chart", min_value=5, max_value=len(conf), value=min(15, len(conf)), key="conf_n")
        conf_plot = conf.head(top_n).copy()
        conf_plot["pair"] = conf_plot.apply(
            lambda r: f"#{r['true']}→#{r['pred']} · {r['true_label']} | {r['pred_label']}",
            axis=1,
        )
        conf_plot = conf_plot.iloc[::-1]
        fig_conf = px.bar(
            conf_plot,
            x="count",
            y="pair",
            orientation="h",
            color="count",
            color_continuous_scale=[PURPLE, GOLD, GOLD_LIGHT],
            labels={"count": "Misclassification Count", "pair": ""},
            title=f"Top {top_n} Confusion Pairs",
        )
        fig_conf.update_layout(coloraxis_showscale=False)
        fig_conf.update_traces(texttemplate="%{x}", textposition="outside")
        fig_conf.update_xaxes(range=[0, conf_plot["count"].max() * 1.18])
        st.plotly_chart(style_plotly(fig_conf, height=max(420, top_n * 28)), width="stretch")

        conf_table = conf.rename(
            columns={
                "true": "True ID",
                "true_label": "True Sign (Arabic)",
                "pred": "Pred ID",
                "pred_label": "Predicted Sign (Arabic)",
                "count": "Count",
            }
        )
        render_table(conf_table, arabic_cols={"True Sign (Arabic)", "Predicted Sign (Arabic)"})

    with col_right:
        render_html('<div class="sb-section-title">Weakest Classes</div>')
        worst_n = st.slider("Classes to chart", min_value=5, max_value=len(worst), value=min(15, len(worst)), key="worst_n")
        worst_plot = worst.head(worst_n).copy()
        worst_plot["mean_pct"] = worst_plot["mean"] * 100.0
        worst_plot["class_label"] = worst_plot.apply(lambda r: f"{r['label']}  (#{r['class']})", axis=1)
        worst_plot = worst_plot.iloc[::-1]
        fig_worst = px.bar(
            worst_plot,
            x="mean_pct",
            y="class_label",
            orientation="h",
            color="mean_pct",
            color_continuous_scale=[PURPLE, GOLD],
            labels={"mean_pct": "Mean Score (%)", "class_label": ""},
            title=f"{worst_n} Weakest Sign Classes",
        )
        fig_worst.update_layout(coloraxis_showscale=False)
        fig_worst.update_traces(texttemplate="%{x:.1f}%", textposition="outside")
        fig_worst.update_xaxes(range=[0, max(45, worst_plot["mean_pct"].max() * 1.25)])
        st.plotly_chart(style_plotly(fig_worst, height=max(420, worst_n * 28)), width="stretch")

        worst_table = worst.copy()
        for c in ["mean", "f01", "f02", "f03"]:
            worst_table[c] = worst_table[c].map(lambda v: f"{v * 100:.0f}%")
        worst_table = worst_table.rename(
            columns={
                "class": "Class ID",
                "label": "Sign (Arabic)",
                "mean": "Mean",
                "f01": "Fold 01",
                "f02": "Fold 02",
                "f03": "Fold 03",
            }
        )
        render_table(worst_table, arabic_cols={"Sign (Arabic)"})


# ---------------------------------------------------------------------------
# Page 6: Previous v1
# ---------------------------------------------------------------------------
def page_previous_v1() -> None:
    render_page_header(
        "Previous Experiment (ST-Transformer v1)",
        "Archived 3-fold LOSO summary from the initial ST-Transformer training recipe.",
    )

    render_note(
        "Archive notice",
        "v1 results come from an earlier single-seed experiment (no augmentation, 30 epochs max) and are not final. Refer to Overview for final v2 results.",
    )

    v1 = read_csv_data(ST_DIR / "Previous_Experiments" / "LOSO_final_summary.csv")
    v1_idx = v1.set_index("Metric")

    label_map = {
        "top1_accuracy": "Top-1 Accuracy",
        "top5_accuracy": "Top-5 Accuracy",
        "macro_precision": "Macro Precision",
        "macro_recall": "Macro Recall",
        "macro_f1": "Macro F1",
    }

    cards = []
    for _, row in v1.iterrows():
        metric_key = str(row["Metric"])
        pretty = label_map.get(metric_key, metric_key)
        mean_val = float(row["Mean (%)"])
        std_val = float(row["Std (%)"])
        cards.append(
            f"""
            <div class="sb-card">
                <div class="sb-card-label">v1 · {pretty}</div>
                <div class="sb-card-value">{mean_val:.2f}%</div>
                <div class="sb-bar-track"><div class="sb-bar-fill" style="width:{min(mean_val, 100):.1f}%"></div></div>
                <div class="sb-card-sub">Std across 3 folds: ± {std_val:.2f}%</div>
            </div>
            """
        )
    render_html(f'<div class="sb-grid">{"".join(cards)}</div>')

    # Dynamic comparison with v2 from ensemble_results.csv (no hardcoded values)
    ens_all = read_csv_data(ST_DIR / "Ensemble_Results" / "ensemble_results.csv")
    v2_single = ens_all[ens_all["mode"].str.contains("single", case=False, na=False)]
    v2_ens = ens_all[ens_all["mode"].str.contains("ensemble", case=False, na=False)]

    comp_rows = [
        {"Metric": "Top-1 Accuracy", "Version": "Previous v1", "Score": float(v1_idx.loc["top1_accuracy", "Mean (%)"])},
        {"Metric": "Top-1 Accuracy", "Version": "Final v2 (Single Mean)", "Score": float(v2_single["top1"].mean())},
        {"Metric": "Top-1 Accuracy", "Version": "Final v2 (Ensemble)", "Score": float(v2_ens["top1"].mean())},
        {"Metric": "Top-5 Accuracy", "Version": "Previous v1", "Score": float(v1_idx.loc["top5_accuracy", "Mean (%)"])},
        {"Metric": "Top-5 Accuracy", "Version": "Final v2 (Single Mean)", "Score": float(v2_single["top5"].mean())},
        {"Metric": "Top-5 Accuracy", "Version": "Final v2 (Ensemble)", "Score": float(v2_ens["top5"].mean())},
        {"Metric": "Macro F1", "Version": "Previous v1", "Score": float(v1_idx.loc["macro_f1", "Mean (%)"])},
        {"Metric": "Macro F1", "Version": "Final v2 (Single Mean)", "Score": float(v2_single["f1"].mean())},
        {"Metric": "Macro F1", "Version": "Final v2 (Ensemble)", "Score": float(v2_ens["f1"].mean())},
    ]
    comp_df = pd.DataFrame(comp_rows)

    render_html('<div class="sb-section-title">v1 Archive vs. Final v2 Progression</div>')
    fig_comp = px.bar(
        comp_df,
        x="Metric",
        y="Score",
        color="Version",
        barmode="group",
        color_discrete_map={
            "Previous v1": PURPLE_SOFT,
            "Final v2 (Single Mean)": PURPLE,
            "Final v2 (Ensemble)": GOLD,
        },
        labels={"Score": "Mean Across 3 Folds (%)", "Metric": ""},
        title="ST-Transformer Evolution: Previous v1 vs. Final v2",
    )
    fig_comp.update_traces(texttemplate="%{y:.2f}%", textposition="outside", cliponaxis=False)
    fig_comp.update_yaxes(range=[0, 108])
    st.plotly_chart(style_plotly(fig_comp, height=430), width="stretch")

    v1_display = v1.copy()
    v1_display["Metric"] = v1_display["Metric"].map(lambda m: label_map.get(m, m))
    v1_display["Mean (%)"] = v1_display["Mean (%)"].map(lambda v: f"{v:.2f}")
    v1_display["Std (%)"] = v1_display["Std (%)"].map(lambda v: f"{v:.2f}")
    render_table(v1_display)


# ---------------------------------------------------------------------------
# App Entry & Top Navigation
# ---------------------------------------------------------------------------
st.html(THEME_CSS)

pages = [
    st.Page(page_overview, title="Overview", url_path="overview", default=True),
    st.Page(page_folds_and_seeds, title="Folds and seeds", url_path="folds-and-seeds"),
    st.Page(page_dataset, title="Dataset", url_path="dataset"),
    st.Page(page_baselines, title="Baselines", url_path="baselines"),
    st.Page(page_error_analysis, title="Error analysis", url_path="error-analysis"),
    st.Page(page_previous_v1, title="Previous v1", url_path="previous-v1"),
]

st.navigation(pages, position="top").run()

"""
utils/styles.py - Custom Styling & Visual Identity for WasteWise AI
Provides consistent branding, color schemes, badges, cards, and custom CSS for Streamlit.
"""

# Brand Color Palette
COLORS = {
    "primary_dark": "#0D2818",     # Deep Forest Green
    "primary": "#166534",          # Emerald / Pine Green
    "primary_light": "#22C55E",    # Vibrant Plant Green
    "accent_teal": "#0D9488",      # Soft Teal
    "accent_lime": "#65A30D",      # Muted Lime
    "bg_light": "#F8FAF8",         # Crisp Eco Off-White
    "card_bg": "#FFFFFF",          # Pure Card White
    "border_subtle": "#E2E8F0",    # Light Grey Border
    "text_dark": "#0F172A",        # Slate Dark
    "text_muted": "#475569",       # Slate Muted
    "danger": "#EF4444",           # Critical Red
    "warning": "#F59E0B",          # Warning Amber
    "info": "#3B82F6",             # Info Blue
    "success": "#10B981"           # Success Green
}

# Category Color Mapping
CATEGORY_COLORS = {
    "Wet Waste": {"bg": "#E6F4EA", "text": "#137333", "border": "#A8DAB5", "icon": "🍃"},
    "Dry Waste": {"bg": "#E8F0FE", "text": "#1A73E8", "border": "#AECBFA", "icon": "📦"},
    "Sanitary Waste": {"bg": "#FCE8E6", "text": "#C5221F", "border": "#F6AEA9", "icon": "🛡️"},
    "Special Care Waste": {"bg": "#FEF7E0", "text": "#B06000", "border": "#FEEFC3", "icon": "⚠️"}
}

# Priority Badge Mapping
PRIORITY_COLORS = {
    "Low": {"bg": "#F1F5F9", "text": "#475569"},
    "Medium": {"bg": "#FEF3C7", "text": "#92400E"},
    "High": {"bg": "#FFEDD5", "text": "#9A3412"},
    "Critical": {"bg": "#FEE2E2", "text": "#991B1B"},
    "Urgent": {"bg": "#FEE2E2", "text": "#991B1B"}
}

# Task Status Mapping
STATUS_COLORS = {
    "Pending": {"bg": "#FEF3C7", "text": "#92400E", "dot": "#F59E0B"},
    "Approved": {"bg": "#E0E7FF", "text": "#3730A3", "dot": "#6366F1"},
    "In Progress": {"bg": "#DBEAFE", "text": "#1E40AF", "dot": "#3B82F6"},
    "Completed": {"bg": "#DCFCE7", "text": "#166534", "dot": "#10B981"},
    "Submitted": {"bg": "#F3F4F6", "text": "#374151", "dot": "#9CA3AF"},
    "Action Planned": {"bg": "#E0E7FF", "text": "#3730A3", "dot": "#6366F1"},
    "Under Agent Review": {"bg": "#FEF3C7", "text": "#92400E", "dot": "#F59E0B"},
    "Resolved": {"bg": "#DCFCE7", "text": "#166534", "dot": "#10B981"}
}


def get_custom_css() -> str:
    """Returns CSS styles to be injected into Streamlit."""
    return f"""
    <style>
        /* Base typography and background */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
        
        html, body, [class*="css"] {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            color: #1E293B;
        }}

        .stApp {{
            background-color: #F8FAF8;
        }}

        /* Clean modern header styling */
        h1, h2, h3, h4 {{
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-weight: 700 !important;
            color: #0F291E !important;
            letter-spacing: -0.02em;
        }}

        /* Card container */
        .ww-card {{
            background-color: #FFFFFF;
            border-radius: 14px;
            padding: 1.25rem 1.5rem;
            border: 1px solid #E2E8F0;
            box-shadow: 0 2px 6px rgba(15, 41, 30, 0.04);
            margin-bottom: 1.25rem;
            transition: all 0.2s ease-in-out;
        }}

        .ww-card:hover {{
            box-shadow: 0 6px 16px rgba(15, 41, 30, 0.08);
            border-color: #CBD5E1;
        }}

        /* Hero banner */
        .ww-hero {{
            background: linear-gradient(135deg, #0F291E 0%, #166534 60%, #1E824C 100%);
            border-radius: 16px;
            padding: 2.2rem 2.5rem;
            color: #FFFFFF;
            margin-bottom: 2rem;
            box-shadow: 0 10px 25px -5px rgba(15, 41, 30, 0.25);
        }}

        .ww-hero h1 {{
            color: #FFFFFF !important;
            font-size: 2.2rem;
            margin-bottom: 0.5rem;
            font-weight: 800 !important;
        }}

        .ww-hero p {{
            color: #E2F1E8;
            font-size: 1.05rem;
            margin: 0;
            max-width: 780px;
            line-height: 1.5;
        }}

        .ww-tagline {{
            display: inline-block;
            background: rgba(255, 255, 255, 0.15);
            backdrop-filter: blur(4px);
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            color: #BBF7D0;
            margin-bottom: 0.8rem;
        }}

        /* Metric cards */
        .ww-metric-card {{
            background: #FFFFFF;
            border-radius: 12px;
            padding: 1.2rem;
            border: 1px solid #E2E8F0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.02);
            text-align: left;
            position: relative;
            overflow: hidden;
        }}

        .ww-metric-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: #166534;
        }}

        .ww-metric-card.accent-teal::before {{ background: #0D9488; }}
        .ww-metric-card.accent-amber::before {{ background: #D97706; }}
        .ww-metric-card.accent-blue::before {{ background: #2563EB; }}

        .ww-metric-label {{
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            margin-bottom: 0.4rem;
        }}

        .ww-metric-val {{
            font-size: 2rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.1;
        }}

        .ww-metric-sub {{
            font-size: 0.8rem;
            color: #059669;
            margin-top: 0.4rem;
            font-weight: 500;
        }}

        /* Badges */
        .ww-badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.02em;
        }}

        /* Agent Stepper visual */
        .ww-step-box {{
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 1rem;
            text-align: center;
            height: 100%;
        }}

        .ww-step-number {{
            width: 32px;
            height: 32px;
            border-radius: 50%;
            background: #166534;
            color: white;
            font-weight: 700;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 0.6rem auto;
            font-size: 0.9rem;
        }}

        .ww-step-title {{
            font-size: 0.95rem;
            font-weight: 700;
            color: #0F291E;
            margin-bottom: 0.3rem;
        }}

        .ww-step-desc {{
            font-size: 0.8rem;
            color: #475569;
            line-height: 1.35;
        }}

        /* Alert Callout */
        .ww-alert-box {{
            border-left: 4px solid #166534;
            background: #F0FDF4;
            padding: 1rem 1.2rem;
            border-radius: 0 10px 10px 0;
            margin-bottom: 1rem;
        }}

        .ww-alert-warning {{
            border-left-color: #D97706;
            background: #FFFBEB;
        }}

        .ww-alert-danger {{
            border-left-color: #DC2626;
            background: #FEF2F2;
        }}

        /* Buttons custom touch */
        div.stButton > button:first-child {{
            background-color: #166534;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.55rem 1.25rem;
            font-weight: 600;
            transition: all 0.2s ease;
        }}

        div.stButton > button:first-child:hover {{
            background-color: #14532D;
            box-shadow: 0 4px 12px rgba(22, 101, 52, 0.25);
            transform: translateY(-1px);
        }}

        /* Secondary actions */
        div.stButton > button[kind="secondary"] {{
            background-color: #F1F5F9;
            color: #334155;
            border: 1px solid #CBD5E1;
        }}

        /* Sidebar beautification */
        section[data-testid="stSidebar"] {{
            background-color: #0B2519 !important;
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }}

        section[data-testid="stSidebar"] * {{
            color: #E2E8F0 !important;
        }}

        section[data-testid="stSidebar"] .stRadio label {{
            background: transparent;
            padding: 8px 12px;
            border-radius: 8px;
            transition: all 0.15s ease;
        }}

        section[data-testid="stSidebar"] .stRadio label:hover {{
            background: rgba(255, 255, 255, 0.06);
        }}

        /* Clean table look */
        [data-testid="stTable"] {{
            background-color: #FFFFFF;
            border-radius: 10px;
            overflow: hidden;
            border: 1px solid #E2E8F0;
        }}
    </style>
    """


def render_hero(title: str, subtitle: str, tagline: str = "Turning Waste Into Intelligent Action.") -> str:
    """Renders a visually striking hero banner."""
    return f"""
    <div class="ww-hero">
        <div class="ww-tagline">{tagline}</div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """


def render_metric_card(label: str, value: str, subtext: str = "", accent: str = "green") -> str:
    """Generates an HTML snippet for a modern KPI card."""
    accent_class = ""
    if accent == "teal":
        accent_class = "accent-teal"
    elif accent == "amber":
        accent_class = "accent-amber"
    elif accent == "blue":
        accent_class = "accent-blue"

    return f"""
    <div class="ww-metric-card {accent_class}">
        <div class="ww-metric-label">{label}</div>
        <div class="ww-metric-val">{value}</div>
        {f'<div class="ww-metric-sub">{subtext}</div>' if subtext else ''}
    </div>
    """


def render_category_badge(category: str) -> str:
    """Generates a color-coded category badge."""
    c = CATEGORY_COLORS.get(category, {"bg": "#F3F4F6", "text": "#374151", "border": "#E5E7EB", "icon": "🗑️"})
    return f"""<span class="ww-badge" style="background:{c['bg']}; color:{c['text']}; border:1px solid {c['border']};">{c['icon']} {category}</span>"""


def render_priority_badge(priority: str) -> str:
    """Generates a color-coded priority badge."""
    p = PRIORITY_COLORS.get(priority, {"bg": "#F1F5F9", "text": "#475569"})
    return f"""<span class="ww-badge" style="background:{p['bg']}; color:{p['text']};">{priority}</span>"""


def render_status_badge(status: str) -> str:
    """Generates a status badge with a live colored dot."""
    s = STATUS_COLORS.get(status, {"bg": "#F3F4F6", "text": "#374151", "dot": "#9CA3AF"})
    return f"""<span class="ww-badge" style="background:{s['bg']}; color:{s['text']}; display:inline-flex; align-items:center; gap:6px;">
        <span style="width:7px; height:7px; border-radius:50%; background:{s['dot']};"></span>
        {status}
    </span>"""

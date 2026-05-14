import gradio as gr

# ---------------------------------------------------------------------------
# Custom dark-academic Gradio theme
# ---------------------------------------------------------------------------

custom_theme = gr.themes.Base(
    primary_hue=gr.themes.colors.indigo,
    secondary_hue=gr.themes.colors.purple,
    neutral_hue=gr.themes.colors.slate,
    font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "sans-serif"],
    font_mono=[gr.themes.GoogleFont("JetBrains Mono"), "ui-monospace", "monospace"],
    radius_size=gr.themes.sizes.radius_md,
    spacing_size=gr.themes.sizes.spacing_md,
).set(
    # Backgrounds
    body_background_fill="#0f1117",
    body_background_fill_dark="#0f1117",
    block_background_fill="#1a1d2e",
    block_background_fill_dark="#1a1d2e",
    block_border_width="1px",
    block_border_color="#2d3561",
    block_border_color_dark="#2d3561",

    # Inputs
    input_background_fill="#252840",
    input_background_fill_dark="#252840",
    input_border_color="#3d4275",
    input_border_color_dark="#3d4275",
    input_border_color_focus="#667eea",
    input_border_color_focus_dark="#667eea",
    input_placeholder_color="#6b7280",
    input_placeholder_color_dark="#6b7280",

    # Text
    body_text_color="#e2e8f0",
    body_text_color_dark="#e2e8f0",
    body_text_color_subdued="#94a3b8",
    body_text_color_subdued_dark="#94a3b8",
    block_label_text_color="#a5b4fc",
    block_label_text_color_dark="#a5b4fc",
    block_title_text_color="#c7d2fe",
    block_title_text_color_dark="#c7d2fe",

    # Primary button
    button_primary_background_fill="linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
    button_primary_background_fill_dark="linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
    button_primary_background_fill_hover="linear-gradient(135deg, #7c8ff8 0%, #8a5fc0 100%)",
    button_primary_background_fill_hover_dark="linear-gradient(135deg, #7c8ff8 0%, #8a5fc0 100%)",
    button_primary_text_color="white",
    button_primary_text_color_dark="white",
    button_primary_border_color="transparent",
    button_primary_border_color_dark="transparent",

    # Secondary button
    button_secondary_background_fill="#252840",
    button_secondary_background_fill_dark="#252840",
    button_secondary_background_fill_hover="#2d3561",
    button_secondary_background_fill_hover_dark="#2d3561",
    button_secondary_text_color="#a5b4fc",
    button_secondary_text_color_dark="#a5b4fc",
    button_secondary_border_color="#3d4275",
    button_secondary_border_color_dark="#3d4275",

    # Slider
    slider_color="#667eea",
    slider_color_dark="#667eea",

    # Checkbox / Radio
    checkbox_background_color="#252840",
    checkbox_background_color_dark="#252840",
    checkbox_border_color="#3d4275",
    checkbox_border_color_dark="#3d4275",
    checkbox_border_color_focus="#667eea",
    checkbox_border_color_focus_dark="#667eea",
    checkbox_background_color_selected="#667eea",
    checkbox_background_color_selected_dark="#667eea",

    # Table
    table_even_background_fill="#1a1d2e",
    table_even_background_fill_dark="#1a1d2e",
    table_odd_background_fill="#1f2235",
    table_odd_background_fill_dark="#1f2235",
    table_border_color="#2d3561",
    table_border_color_dark="#2d3561",

    # Accordion / Panel
    panel_background_fill="#1a1d2e",
    panel_background_fill_dark="#1a1d2e",
    panel_border_color="#2d3561",
    panel_border_color_dark="#2d3561",

    # Shadow
    block_shadow="0 4px 24px 0 rgba(0,0,0,0.4)",
    block_shadow_dark="0 4px 24px 0 rgba(0,0,0,0.4)",
)

# ---------------------------------------------------------------------------
# Custom CSS injected into the Gradio app
# ---------------------------------------------------------------------------

CUSTOM_CSS = """
/* ===== ROOT VARIABLES ===== */
:root {
    --grad-primary: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    --grad-secondary: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    --grad-success: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    --grad-warn: linear-gradient(135deg, #fee140 0%, #fa709a 100%);
    --color-surface: #1a1d2e;
    --color-surface-2: #252840;
    --color-border: #2d3561;
    --color-primary: #667eea;
    --color-text: #e2e8f0;
    --color-text-muted: #94a3b8;
    --radius: 12px;
    --transition: all 0.2s ease;
}

/* ===== GLOBAL RESETS ===== */
body { background: #0f1117 !important; }
.gradio-container { background: #0f1117 !important; max-width: 100% !important; }
footer { display: none !important; }
.svelte-1gfkn6j { display: none !important; }

/* ===== ANIMATED HEADER BANNER ===== */
.app-header {
    background: linear-gradient(135deg, #0f1117 0%, #1a1d2e 30%, #2d1b69 60%, #1a1d2e 100%);
    background-size: 400% 400%;
    animation: gradientShift 8s ease infinite;
    border-bottom: 1px solid #2d3561;
    padding: 16px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky;
    top: 0;
    z-index: 100;
    backdrop-filter: blur(10px);
}

@keyframes gradientShift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.app-logo {
    font-size: 22px;
    font-weight: 800;
    background: var(--grad-primary);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
}

.app-subtitle-text {
    font-size: 12px;
    color: var(--color-text-muted);
    margin-top: 2px;
}

/* ===== USER AVATAR ===== */
.user-avatar {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 15px;
    color: white;
    flex-shrink: 0;
    box-shadow: 0 2px 12px rgba(0,0,0,0.3);
    cursor: default;
    user-select: none;
}

.user-avatar-large {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 22px;
    color: white;
    flex-shrink: 0;
    box-shadow: 0 4px 16px rgba(0,0,0,0.4);
    margin: 0 auto 12px auto;
}

/* ===== SIDEBAR ===== */
.sidebar-panel {
    background: var(--color-surface) !important;
    border-right: 1px solid var(--color-border) !important;
    border-radius: 0 !important;
    min-height: 100vh;
    padding: 20px 16px;
}

.sidebar-user-info {
    text-align: center;
    padding: 20px 12px;
    border-bottom: 1px solid var(--color-border);
    margin-bottom: 16px;
}

.sidebar-name {
    font-size: 15px;
    font-weight: 700;
    color: var(--color-text);
    margin: 8px 0 4px 0;
}

.sidebar-role {
    font-size: 12px;
    color: var(--color-primary);
    font-weight: 600;
    background: rgba(102,126,234,0.15);
    padding: 2px 10px;
    border-radius: 20px;
    display: inline-block;
    margin-bottom: 4px;
}

.sidebar-dept {
    font-size: 11px;
    color: var(--color-text-muted);
}

/* ===== NAV BUTTONS ===== */
.nav-btn {
    width: 100%;
    text-align: left !important;
    padding: 10px 14px !important;
    border-radius: 8px !important;
    border: none !important;
    background: transparent !important;
    color: var(--color-text-muted) !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    cursor: pointer;
    transition: var(--transition);
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.nav-btn:hover {
    background: rgba(102,126,234,0.15) !important;
    color: var(--color-primary) !important;
}

.nav-btn.active {
    background: rgba(102,126,234,0.2) !important;
    color: #a5b4fc !important;
    border-left: 3px solid var(--color-primary) !important;
}

/* ===== STATS CARDS ===== */
.stat-card {
    background: var(--color-surface-2);
    border-radius: var(--radius);
    padding: 20px;
    border: 1px solid var(--color-border);
    position: relative;
    overflow: hidden;
    transition: var(--transition);
}

.stat-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0,0,0,0.3);
}

.stat-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 4px;
    border-radius: 4px 0 0 4px;
}

.stat-card.blue::before  { background: var(--grad-primary); }
.stat-card.purple::before { background: var(--grad-secondary); }
.stat-card.green::before  { background: var(--grad-success); }
.stat-card.gold::before   { background: var(--grad-warn); }

.stat-value {
    font-size: 32px;
    font-weight: 800;
    color: var(--color-text);
    line-height: 1;
    margin-bottom: 6px;
}

.stat-label {
    font-size: 13px;
    color: var(--color-text-muted);
    font-weight: 500;
}

.stat-icon {
    font-size: 28px;
    position: absolute;
    right: 20px;
    top: 18px;
    opacity: 0.4;
}

/* ===== FILE UPLOAD ZONE ===== */
.upload-zone {
    border: 2px dashed var(--color-border) !important;
    border-radius: var(--radius) !important;
    background: var(--color-surface-2) !important;
    padding: 40px !important;
    text-align: center;
    transition: var(--transition);
    cursor: pointer;
}

.upload-zone:hover {
    border-color: var(--color-primary) !important;
    background: rgba(102,126,234,0.05) !important;
}

/* ===== TOKEN PROGRESS BAR ===== */
.token-progress-container {
    margin-top: 16px;
    padding: 12px;
    background: var(--color-surface-2);
    border-radius: 8px;
    border: 1px solid var(--color-border);
}

.token-label {
    font-size: 11px;
    color: var(--color-text-muted);
    display: flex;
    justify-content: space-between;
    margin-bottom: 6px;
}

.token-bar-bg {
    background: #2d3561;
    border-radius: 100px;
    height: 8px;
    overflow: hidden;
}

.token-bar-fill {
    height: 100%;
    border-radius: 100px;
    background: var(--grad-primary);
    transition: width 0.4s ease;
}

/* ===== PAPER CARD (My Papers grid) ===== */
.paper-card {
    background: var(--color-surface-2);
    border: 1px solid var(--color-border);
    border-radius: var(--radius);
    padding: 18px;
    transition: var(--transition);
    cursor: pointer;
}

.paper-card:hover {
    border-color: var(--color-primary);
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(102,126,234,0.15);
}

.paper-card-title {
    font-size: 14px;
    font-weight: 700;
    color: var(--color-text);
    margin-bottom: 6px;
    line-height: 1.4;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.paper-card-meta {
    font-size: 11px;
    color: var(--color-text-muted);
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
}

.paper-card-type {
    font-size: 10px;
    background: rgba(102,126,234,0.2);
    color: #a5b4fc;
    padding: 2px 8px;
    border-radius: 20px;
    font-weight: 600;
    width: fit-content;
    margin-bottom: 8px;
}

/* ===== GENERATE BUTTON ===== */
.generate-btn {
    background: var(--grad-primary) !important;
    color: white !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    padding: 16px !important;
    border-radius: 12px !important;
    border: none !important;
    cursor: pointer;
    transition: var(--transition);
    box-shadow: 0 4px 16px rgba(102,126,234,0.4);
    width: 100%;
    letter-spacing: 0.3px;
}

.generate-btn:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(102,126,234,0.5) !important;
}

.generate-btn:active {
    transform: translateY(0) !important;
}

/* ===== OUTPUT TOOLBAR ===== */
.output-toolbar {
    display: flex;
    gap: 8px;
    padding: 10px 0;
    flex-wrap: wrap;
}

.toolbar-btn {
    background: var(--color-surface-2) !important;
    border: 1px solid var(--color-border) !important;
    color: var(--color-text-muted) !important;
    border-radius: 8px !important;
    padding: 6px 14px !important;
    font-size: 13px !important;
    transition: var(--transition);
}

.toolbar-btn:hover {
    border-color: var(--color-primary) !important;
    color: var(--color-primary) !important;
}

/* ===== SECTION NAVIGATOR ===== */
.section-nav {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    padding: 10px 0;
}

.section-nav-item {
    background: var(--color-surface-2);
    border: 1px solid var(--color-border);
    color: var(--color-text-muted);
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    cursor: pointer;
    transition: var(--transition);
}

.section-nav-item:hover {
    border-color: var(--color-primary);
    color: var(--color-primary);
}

/* ===== ACTIVITY LOG ===== */
.activity-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 0;
    border-bottom: 1px solid var(--color-border);
}

.activity-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    flex-shrink: 0;
}

.activity-icon.gen { background: rgba(102,126,234,0.2); }
.activity-icon.upload { background: rgba(67,233,123,0.2); }

/* ===== LOGIN PAGE ===== */
.login-container {
    display: flex;
    min-height: 100vh;
    background: #0f1117;
}

.login-branding {
    flex: 1;
    background: linear-gradient(135deg, #1a1d2e 0%, #2d1b69 50%, #1a1d2e 100%);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px;
    position: relative;
    overflow: hidden;
}

.login-branding::before {
    content: '';
    position: absolute;
    width: 400px; height: 400px;
    background: radial-gradient(circle, rgba(102,126,234,0.15) 0%, transparent 70%);
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    animation: pulse 4s ease-in-out infinite;
}

@keyframes pulse {
    0%, 100% { transform: translate(-50%, -50%) scale(1); opacity: 0.6; }
    50% { transform: translate(-50%, -50%) scale(1.2); opacity: 1; }
}

.login-form-panel {
    width: 480px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 60px 48px;
    background: var(--color-surface);
    border-left: 1px solid var(--color-border);
}

/* ===== WORD COUNT BADGE ===== */
.word-count-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(102,126,234,0.15);
    color: #a5b4fc;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
}

/* ===== TABS ===== */
.tab-nav button {
    color: var(--color-text-muted) !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    transition: var(--transition);
}

.tab-nav button.selected {
    color: var(--color-primary) !important;
    border-bottom-color: var(--color-primary) !important;
}

/* ===== GRADIO OVERRIDES ===== */
.gr-button-primary {
    background: var(--grad-primary) !important;
}

label.svelte-1b6s6s > span {
    color: #a5b4fc !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

.block.svelte-90oupt {
    border: 1px solid var(--color-border) !important;
    border-radius: var(--radius) !important;
}

/* Markdown output styling */
.prose h1, .prose h2, .prose h3 { color: #c7d2fe !important; }
.prose h2 { border-bottom: 1px solid var(--color-border); padding-bottom: 8px; margin-top: 32px; }
.prose p { color: var(--color-text); line-height: 1.8; }
.prose strong { color: #e0e7ff; }
.prose blockquote { border-left: 3px solid var(--color-primary); padding-left: 16px; color: var(--color-text-muted); }
.prose code { background: var(--color-surface-2); padding: 2px 6px; border-radius: 4px; font-size: 13px; }

/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0f1117; }
::-webkit-scrollbar-thumb { background: #2d3561; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #3d4275; }

/* Responsive */
@media (max-width: 768px) {
    .login-branding { display: none; }
    .login-form-panel { width: 100%; padding: 40px 24px; }
}
"""

"""
app.py — Main entry point for AcademicAI Writer
Gradio 6.x Blocks app using @gr.render for conditional login/dashboard rendering.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gradio as gr

from config import APP_TITLE, UNIVERSITY, SERVER_PORT
from ui.theme import custom_theme, CUSTOM_CSS
from ui.login_page import build_and_wire_login_page
from ui.dashboard import build_and_wire_dashboard
from core.gemini_client import get_provider_display_name


with gr.Blocks() as demo:
    # Shared session state — changing this value triggers @gr.render re-run
    session_state = gr.State(None)

    # ── Always-visible app banner ────────────────────────────────────────
    gr.HTML(f"""
    <div style="
        background: linear-gradient(90deg, #0f1117 0%, #1a1d2e 50%, #0f1117 100%);
        border-bottom: 1px solid #2d3561;
        padding: 0 28px;
        display: flex; align-items: center; justify-content: space-between;
        height: 60px;
    ">
        <div style="display:flex; align-items:center; gap:10px;">
            <span style="font-size:24px;">🎓</span>
            <div>
                <span style="
                    font-size:18px; font-weight:900;
                    background: linear-gradient(135deg, #667eea 0%, #f093fb 100%);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    background-clip: text;
                ">{APP_TITLE}</span>
                <span style="font-size:12px; color:#4b5563; margin-left:10px;">
                    {UNIVERSITY}
                </span>
            </div>
        </div>
        <div style="font-size:12px; color:#4b5563;">
            Powered by {get_provider_display_name()} &nbsp;|&nbsp; v1.0.0
        </div>
    </div>
    """)

    # ── Conditional render: login OR dashboard based on session ──────────
    @gr.render(inputs=[session_state])
    def render_main(session):
        if not session:
            build_and_wire_login_page(session_state)
        else:
            build_and_wire_dashboard(session, session_state)


if __name__ == "__main__":
    demo.queue(max_size=10).launch(
        server_name="127.0.0.1",
        server_port=8888,
        share=True,
        show_error=True,
        theme=custom_theme,
        css=CUSTOM_CSS,
    )

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr
from auth import authenticate
from config import APP_TITLE, APP_SUBTITLE, UNIVERSITY
from core.gemini_client import get_provider_display_name


def build_and_wire_login_page(session_state: gr.State) -> None:
    """
    Create the login UI components and wire up login event handlers.
    Must be called inside a @gr.render block.
    """

    branding_html = f"""
    <div style="
        background: linear-gradient(135deg, #0f1117 0%, #1a1d2e 30%, #2d1b69 60%, #1a1d2e 100%);
        min-height: 70vh;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 16px;
        padding: 60px;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
    ">
        <div style="
            position: absolute; width: 500px; height: 500px;
            background: radial-gradient(circle, rgba(102,126,234,0.12) 0%, transparent 70%);
            top: 50%; left: 50%; transform: translate(-50%, -50%);
        "></div>
        <div style="text-align: center; position: relative; z-index: 1;">
            <div style="font-size: 72px; margin-bottom: 16px;">🎓</div>
            <div style="
                font-size: 32px; font-weight: 900;
                background: linear-gradient(135deg, #667eea 0%, #f093fb 100%);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                background-clip: text; margin-bottom: 8px; letter-spacing: -1px;">
                {APP_TITLE}
            </div>
            <div style="font-size: 15px; color: #94a3b8; margin-bottom: 32px;">
                {APP_SUBTITLE}
            </div>
            <div style="
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(102,126,234,0.2);
                border-radius: 16px; padding: 24px; text-align: left;
                max-width: 340px; margin: 0 auto;">
                <div style="color: #a5b4fc; font-size: 13px; font-weight: 700; margin-bottom: 12px;">
                    ✨ Key Features
                </div>
                <div style="color: #94a3b8; font-size: 13px; line-height: 2;">
                    📝 AI-powered paper generation<br>
                    🌐 Formal academic English writing<br>
                    📁 PDF / DOCX / XLSX file analysis<br>
                    📊 Usage tracking &amp; analytics<br>
                    🏛️ Tailored for {UNIVERSITY}
                </div>
            </div>
            <div style="margin-top: 32px; color: #4b5563; font-size: 12px;">
                Powered by {get_provider_display_name()}
            </div>
        </div>
    </div>
    """

    demo_accounts_html = """
    <div style="
        background: rgba(102,126,234,0.08);
        border: 1px solid rgba(102,126,234,0.2);
        border-radius: 10px; padding: 14px; margin-top: 8px;">
        <div style="color: #a5b4fc; font-size: 12px; font-weight: 700; margin-bottom: 8px;">
            🔑 Demo Accounts
        </div>
        <div style="color: #94a3b8; font-size: 12px; font-family: monospace; line-height: 2;">
            admin / admin123<br>
            researcher1 / pass123<br>
            lecturer1 / pass123
        </div>
    </div>
    """

    gr.HTML(branding_html)

    with gr.Column(elem_id="login_form_area"):
        gr.HTML("""
        <div style="margin-bottom: 24px;">
            <div style="font-size: 26px; font-weight: 800; color: #e2e8f0; margin-bottom: 6px;">
                Welcome back 👋
            </div>
            <div style="color: #94a3b8; font-size: 14px;">
                Sign in to your AcademicAI Writer account
            </div>
        </div>
        """)

        username_input = gr.Textbox(
            label="Username",
            placeholder="Enter your username",
            elem_id="login_username",
        )
        password_input = gr.Textbox(
            label="Password",
            placeholder="Enter your password",
            type="password",
            elem_id="login_password",
        )
        login_btn = gr.Button(
            "Sign In →",
            variant="primary",
            size="lg",
            elem_id="login_btn",
        )
        login_error = gr.HTML("", elem_id="login_error")
        gr.HTML(demo_accounts_html)

    # ── Event wiring ────────────────────────────────────────────────────
    def _do_login(username: str, password: str):
        if not username or not password:
            return _err("Please enter both username and password."), None
        user = authenticate(username.strip(), password)
        if user is None:
            return _err("Invalid username or password. Please try again."), None
        return "", user

    login_btn.click(
        fn=_do_login,
        inputs=[username_input, password_input],
        outputs=[login_error, session_state],
    )
    password_input.submit(
        fn=_do_login,
        inputs=[username_input, password_input],
        outputs=[login_error, session_state],
    )


def _err(message: str) -> str:
    return f"""
    <div style="
        background: rgba(239,68,68,0.12); border: 1px solid rgba(239,68,68,0.3);
        color: #fca5a5; padding: 12px 16px; border-radius: 10px;
        font-size: 13px; display: flex; align-items: center; gap: 8px; margin-top: 4px;">
        ⚠️ {message}
    </div>
    """


# ── Keep old helpers for backward compat ────────────────────────────────────
def build_login_page():
    """Legacy stub - use build_and_wire_login_page() instead."""
    raise NotImplementedError("Use build_and_wire_login_page() with @gr.render")


def handle_login(username: str, password: str):
    """Legacy stub."""
    raise NotImplementedError("Use build_and_wire_login_page() with @gr.render")

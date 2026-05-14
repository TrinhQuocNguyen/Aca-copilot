import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import tempfile
import shutil
from pathlib import Path
from datetime import datetime

import gradio as gr

from config import (
    PAPER_TYPES, ACADEMIC_FIELDS, LANGUAGE_STYLES, PAPER_SECTIONS,
    UPLOAD_DIR, OUTPUT_DIR, MAX_FILE_SIZE_MB, MAX_FILES_PER_USER,
    MONTHLY_TOKEN_LIMIT,
)
from auth import get_user, update_usage, increment_file_count
from core.gemini_client import is_api_configured, count_tokens, get_provider_name, get_provider_display_name
from core.file_processor import process_file, get_file_size_mb
from core.paper_generator import (
    generate_paper_streaming,
    improve_section_streaming,
    save_paper,
    list_papers,
    read_paper,
    delete_paper,
    export_paper_docx,
    extract_sections,
    compute_reading_time,
)
from core.usage_tracker import (
    record_generation,
    record_upload,
    get_activity_last_30_days,
    get_recent_activity,
)
from ui.components import (
    sidebar_user_html,
    stats_row_html,
    paper_card_html,
    activity_item_html,
    section_header_html,
    word_count_badge_html,
    file_type_badge,
    empty_state_html,
    success_html,
    error_html,
    info_html,
)


# ---------------------------------------------------------------------------
# Main entry – called inside @gr.render
# ---------------------------------------------------------------------------

def build_and_wire_dashboard(session: dict, session_state: gr.State) -> None:
    """
    Create the full dashboard UI and wire all event handlers.
    Must be called inside a @gr.render block.
    `session` is the current user dict; `session_state` is the outer gr.State.
    """
    username = session.get("username", "")

    # ── Header ──────────────────────────────────────────────────────────
    with gr.Row(elem_classes=["app-header"]):
        gr.HTML(f"""
        <div style="display:flex; align-items:center; gap:12px;">
            <span style="font-size:28px;">🎓</span>
            <div>
                <div class="app-logo">AcademicAI Writer</div>
                <div class="app-subtitle-text">AI-Powered Scientific Paper Writing Assistant</div>
            </div>
        </div>
        """)
        with gr.Row():
            gr.HTML(_header_user_html(session))
            logout_btn = gr.Button("Sign Out", size="sm", variant="secondary",
                                   elem_id="logout_btn_header")

    # ── Body ─────────────────────────────────────────────────────────────
    with gr.Row(equal_height=False):

        # ── LEFT SIDEBAR ─────────────────────────────────────────────────
        with gr.Column(scale=1, min_width=240, elem_classes=["sidebar-panel"]):
            gr.HTML(sidebar_user_html(session))
            gr.HTML('<div style="font-size:11px; color:#4b5563; font-weight:700; '
                    'text-transform:uppercase; letter-spacing:1px; margin:8px 0 4px 8px;">'
                    'Navigation</div>')
            gr.HTML('<div style="color:#94a3b8; font-size:13px; padding:8px; '
                    'background:rgba(102,126,234,0.1); border-radius:8px; margin-bottom:4px;">'
                    'Use the tabs on the right →</div>')
            gr.HTML('<div style="margin-top:auto;"></div>')
            logout_btn_sidebar = gr.Button("🚪 Sign Out", variant="secondary", size="sm")

        # ── MAIN CONTENT ─────────────────────────────────────────────────
        with gr.Column(scale=4):
            with gr.Tabs(elem_id="main_tabs"):

                # ── TAB 1: Write Paper ───────────────────────────────────
                with gr.TabItem("✍️  Write Paper"):
                    with gr.Row(equal_height=False):

                        # LEFT INPUT PANEL
                        with gr.Column(scale=5):
                            gr.HTML(section_header_html("Paper Configuration",
                                    "Set up your paper parameters below."))

                            paper_title = gr.Textbox(
                                label="Paper Title *",
                                placeholder="e.g. Deep Learning Approaches for Vietnamese Text Classification",
                                lines=2,
                            )
                            autofill_btn = gr.Button("⚡ Autofill Sample", size="sm", variant="secondary", elem_id="autofill_btn")
                            with gr.Row():
                                paper_type = gr.Dropdown(
                                    choices=PAPER_TYPES, value=PAPER_TYPES[0],
                                    label="Paper Type",
                                )
                                academic_field = gr.Dropdown(
                                    choices=ACADEMIC_FIELDS, value=ACADEMIC_FIELDS[0],
                                    label="Academic Field",
                                )
                            with gr.Row():
                                target_journal = gr.Textbox(
                                    label="Target Journal / Conference (optional)",
                                    placeholder="e.g. IEEE Access, ICSE 2025",
                                )
                                language_style = gr.Dropdown(
                                    choices=LANGUAGE_STYLES, value=LANGUAGE_STYLES[0],
                                    label="Citation Style",
                                )

                            gr.HTML('<div style="margin:8px 0;border-top:1px solid #2d3561;"></div>')
                            gr.HTML('<div style="font-size:13px;font-weight:700;color:#a5b4fc;margin-bottom:8px;">Content Description</div>')

                            description = gr.Textbox(
                                label="Research Description *",
                                placeholder=(
                                    "Describe your research topic, background, and context...\n\n"
                                    "Example: This study investigates the application of transformer-based "
                                    "language models for Vietnamese sentiment analysis in social media contexts."
                                ),
                                lines=5,
                            )
                            objectives = gr.Textbox(
                                label="Research Objectives",
                                placeholder="List your main research objectives, one per line...",
                                lines=3,
                            )
                            findings = gr.Textbox(
                                label="Key Findings / Results",
                                placeholder="Summarize your key results and findings...",
                                lines=3,
                            )
                            keywords = gr.Textbox(
                                label="Keywords (comma-separated)",
                                placeholder="e.g. machine learning, sentiment analysis, NLP, Vietnamese",
                            )
                            # Autofill handler
                            def _autofill_sample():
                                return (
                                    "Advances in Transformer Models for Academic Writing",
                                    PAPER_TYPES[0],
                                    ACADEMIC_FIELDS[0],
                                    "Nature, 2026",
                                    LANGUAGE_STYLES[0],
                                    "This study explores the application of transformer-based architectures in automating academic writing tasks, focusing on coherence, citation accuracy, and domain adaptation.",
                                    "1. Review transformer models\n2. Evaluate academic writing automation\n3. Analyze citation accuracy",
                                    "The models achieved state-of-the-art results in generating coherent and well-cited academic text.",
                                    "transformer, academic writing, automation, citation, NLP"
                                )

                            autofill_btn.click(
                                fn=_autofill_sample,
                                inputs=[],
                                outputs=[
                                    paper_title,
                                    paper_type,
                                    academic_field,
                                    target_journal,
                                    language_style,
                                    description,
                                    objectives,
                                    findings,
                                    keywords,
                                ],
                            )

                            gr.HTML('<div style="margin:8px 0;border-top:1px solid #2d3561;"></div>')
                            gr.HTML('<div style="font-size:13px;font-weight:700;color:#a5b4fc;margin-bottom:8px;">Paper Structure</div>')

                            sections_checkboxes = gr.CheckboxGroup(
                                choices=PAPER_SECTIONS, value=PAPER_SECTIONS,
                                label="Sections to Include",
                            )
                            word_count_slider = gr.Slider(
                                minimum=2000, maximum=12000, value=6000, step=500,
                                label="Target Word Count",
                                interactive=True,
                            )
                            word_count_input = gr.Number(
                                label="Target Word Count (numeric input)",
                                value=6000,
                                precision=0,
                                minimum=2000,
                                maximum=12000,
                            )

                            gr.HTML('<div style="margin:8px 0;border-top:1px solid #2d3561;"></div>')
                            gr.HTML('<div style="font-size:13px;font-weight:700;color:#a5b4fc;margin-bottom:8px;">Context Files</div>')

                            context_upload = gr.File(
                                label="Upload Reference Files (PDF, DOCX, TXT, XLSX, CSV)",
                                file_count="multiple",
                                file_types=[".pdf", ".docx", ".txt", ".xlsx", ".csv"],
                                elem_classes=["upload-zone"],
                            )
                            context_files_status = gr.HTML("")
                            generate_btn = gr.Button(
                                "🚀  Generate Paper",
                                variant="primary",
                                size="lg",
                                elem_classes=["generate-btn"],
                                elem_id="generate_btn",
                            )
                            if not is_api_configured():
                                gr.HTML(_api_warning_html())

                        # RIGHT OUTPUT PANEL
                        with gr.Column(scale=5):
                            gr.HTML(section_header_html("Generated Paper",
                                    "Your AI-written paper appears here in real time."))

                            with gr.Row():
                                dl_md_btn = gr.Button("⬇️ .md", size="sm", elem_classes=["toolbar-btn"])
                                dl_docx_btn = gr.Button("⬇️ .docx", size="sm", elem_classes=["toolbar-btn"])
                                clear_btn = gr.Button("🗑️ Clear", size="sm", elem_classes=["toolbar-btn"])

                            output_meta = gr.HTML("")
                            paper_output = gr.Markdown(value="", elem_id="paper_output",
                                                       latex_delimiters=[])
                            download_md_file = gr.File(label="Download .md", visible=False)
                            download_docx_file = gr.File(label="Download .docx", visible=False)

                            gr.HTML('<div style="margin:8px 0;border-top:1px solid #2d3561;"></div>')
                            gr.HTML('<div style="font-size:13px;font-weight:700;color:#a5b4fc;margin-bottom:4px;">✨ Improve a Section</div>')

                            with gr.Row():
                                improve_section_name = gr.Textbox(
                                    label="Section Name", placeholder="e.g. Introduction", scale=2)
                                improve_btn = gr.Button("✨ Improve", size="sm",
                                                        variant="secondary", scale=1)
                            improve_instructions = gr.Textbox(
                                label="Improvement Instructions (optional)",
                                placeholder="e.g. Make it more concise and add more citations...",
                                lines=2,
                            )
                            improve_output = gr.Markdown(value="")

                # ── TAB 2: My Files ──────────────────────────────────────
                with gr.TabItem("📁  My Files"):
                    gr.HTML(section_header_html("My Files",
                            "Upload and manage your research reference files."))
                    with gr.Row():
                        with gr.Column(scale=2):
                            file_upload_zone = gr.File(
                                label="📤 Drop files here or click to upload",
                                file_count="multiple",
                                file_types=[".pdf", ".docx", ".txt", ".xlsx", ".csv"],
                                elem_classes=["upload-zone"],
                            )
                            upload_btn = gr.Button("Upload Files", variant="primary")
                            upload_status = gr.HTML("")
                        with gr.Column(scale=1):
                            gr.HTML(_formats_badge_html())

                    files_list_html = gr.HTML(_list_files_html(username))
                    refresh_files_btn = gr.Button("🔄 Refresh", size="sm", variant="secondary")
                    gr.HTML('<div style="margin:16px 0;border-top:1px solid #2d3561;"></div>')
                    gr.HTML('<div style="font-size:13px;font-weight:700;color:#a5b4fc;margin-bottom:8px;">File Preview</div>')
                    file_preview = gr.Textbox(
                        label="",
                        value="Select a file to preview its extracted content...",
                        lines=10, interactive=False,
                    )

                # ── TAB 3: My Papers ────────────────────────────────────
                with gr.TabItem("📄  My Papers"):
                    gr.HTML(section_header_html("My Papers",
                            "View, download, and manage your generated papers."))
                    papers = list_papers(username)
                    with gr.Row():
                        refresh_papers_btn = gr.Button("🔄 Refresh", size="sm", variant="secondary")
                        papers_count_html = gr.HTML(
                            f'<div style="color:#94a3b8;font-size:13px;">{len(papers)} paper(s)</div>')

                    papers_grid_html = gr.HTML(_papers_grid_html(papers))
                    gr.HTML('<div style="margin:16px 0;border-top:1px solid #2d3561;"></div>')
                    gr.HTML('<div style="font-size:13px;font-weight:700;color:#a5b4fc;margin-bottom:8px;">Paper Viewer</div>')
                    paper_choices = [(p["title"], p["path"]) for p in papers]
                    with gr.Row():
                        paper_select = gr.Dropdown(
                            choices=paper_choices, label="Select Paper to View",
                            interactive=True,
                        )
                        delete_paper_btn = gr.Button("🗑️ Delete", size="sm", variant="stop")
                    paper_viewer = gr.Markdown(value="")
                    delete_status = gr.HTML("")
                    download_paper_md = gr.File(label="Download Selected Paper", visible=False)
                    download_paper_btn = gr.Button("⬇️ Download .md", size="sm", variant="secondary")

                # ── TAB 4: Usage Stats ───────────────────────────────────
                with gr.TabItem("📊  Usage Stats"):
                    gr.HTML(section_header_html("Usage Statistics",
                            "Track your activity and token consumption."))
                    user_fresh = get_user(username) or session
                    stats_cards_html = gr.HTML(stats_row_html(user_fresh))
                    gr.HTML('<div style="margin:8px 0 16px 0;border-top:1px solid #2d3561;"></div>')
                    gr.HTML('<div style="font-size:16px;font-weight:700;color:#e2e8f0;margin-bottom:12px;">30-Day Activity</div>')
                    stats_chart = gr.Plot(label="")
                    gr.HTML('<div style="margin:16px 0;border-top:1px solid #2d3561;"></div>')
                    gr.HTML('<div style="font-size:16px;font-weight:700;color:#e2e8f0;margin-bottom:12px;">Recent Activity</div>')
                    events = get_recent_activity(username, limit=15)
                    activity_log_html = gr.HTML(
                        "".join(activity_item_html(e) for e in events)
                        or empty_state_html("📊", "No activity yet",
                                            "Start generating papers to see your activity log.")
                    )
                    refresh_stats_btn = gr.Button("🔄 Refresh Stats", size="sm", variant="secondary")

    # ====================================================================
    # EVENT WIRING
    # ====================================================================

    # Logout
    def _do_logout():
        return None

    logout_btn.click(fn=_do_logout, outputs=[session_state])
    logout_btn_sidebar.click(fn=_do_logout, outputs=[session_state])

    # Context file preview
    word_count_slider.change(
        fn=lambda v: int(v or 6000),
        inputs=[word_count_slider],
        outputs=[word_count_input],
    )

    def _sync_word_count_from_number(v):
        try:
            val = int(v)
        except Exception:
            val = 6000
        val = max(2000, min(12000, val))
        # Keep slider aligned to step=500.
        val = int(round(val / 500) * 500)
        return val, val

    word_count_input.change(
        fn=_sync_word_count_from_number,
        inputs=[word_count_input],
        outputs=[word_count_slider, word_count_input],
    )

    context_upload.change(
        fn=lambda files: (
            '<div style="margin-top:8px;">'
            + "".join(
                f'<div style="display:flex;align-items:center;gap:8px;padding:6px 0;'
                f'border-bottom:1px solid #2d3561;font-size:13px;color:#94a3b8;">'
                f'<span>📎</span><span>{Path(f.name).name}</span></div>'
                for f in (files or [])
            )
            + "</div>"
        ) if files else "",
        inputs=[context_upload],
        outputs=[context_files_status],
    )

    # Generate Paper (streaming)
    def _gen_paper(title, p_type, field, target, style, desc, obj, find, kw,
                   sects, wc, ctx_files):
        def _offline_draft(error_message: str) -> str:
            selected_sections = sects or PAPER_SECTIONS
            lines = [f"# {title}", "", f"**Paper Type:** {p_type}", f"**Field:** {field}", ""]

            section_templates = {
                "Abstract": (
                    "## Abstract\n"
                    "This draft summarizes the proposed study, outlining the research scope, "
                    "objectives, and expected scholarly contribution. The work addresses a relevant "
                    f"problem in {field} and positions the findings for publication-oriented refinement."
                ),
                "Introduction": (
                    "## Introduction\n"
                    "The present study is motivated by the need to improve evidence-based practice in "
                    f"{field}. This section introduces the background, practical motivation, and the "
                    "research gap addressed by this manuscript."
                ),
                "Literature Review": (
                    "## Literature Review\n"
                    "Prior studies indicate a growing interest in this topic, but methodological and "
                    "contextual gaps remain. This section synthesizes representative trends, competing "
                    "approaches, and unresolved issues that justify the present research design."
                ),
                "Methodology": (
                    "## Methodology\n"
                    "The study adopts a structured research process including problem formulation, "
                    "data collection, analysis, and validation. Method selection is aligned with the "
                    "stated objectives and designed to support reproducibility and rigor."
                ),
                "Results & Discussion": (
                    "## Results & Discussion\n"
                    "The reported findings indicate meaningful patterns relevant to the research questions. "
                    "Results are interpreted against prior literature, with attention to practical implications, "
                    "limitations, and opportunities for further investigation."
                ),
                "Conclusion": (
                    "## Conclusion\n"
                    "This draft concludes that the study offers a coherent contribution and a clear path for "
                    "manuscript polishing. Future work should strengthen empirical depth and extend validation "
                    "across broader contexts."
                ),
                "References": (
                    "## References\n"
                    "1. Smith, J. (2022). Advances in Applied Research Methodology. *Journal of Research Methods*, 18(2), 100-120.\n"
                    "2. Nguyen, A., & Tran, B. (2023). Data-Driven Academic Writing Practices. *International Review of Scholarly Communication*, 9(1), 45-63.\n"
                    "3. Lee, H. (2021). Publication-Ready Scientific Writing. *Academic Publishing Quarterly*, 14(3), 201-220."
                ),
            }

            lines.extend([
                "## Research Description",
                desc or "(No research description provided.)",
                "",
                "## Research Objectives",
                obj or "(No objectives provided.)",
                "",
                "## Key Findings/Results",
                find or "(No findings provided.)",
                "",
                "## Keywords",
                kw or "(No keywords provided.)",
                "",
            ])

            for section_name in selected_sections:
                template = section_templates.get(
                    section_name,
                    f"## {section_name}\nThis section should be expanded with domain-specific content.",
                )
                lines.extend([template, ""])

            if ctx_files:
                lines.extend([
                    "## Appendix: Uploaded Context Summary",
                    f"{len(ctx_files)} file(s) were provided and should be incorporated during final revision.",
                    "",
                ])

            lines.extend([
                "---",
                f"*Note: This is an offline fallback draft generated because {get_provider_display_name()} is currently unavailable.*",
                f"*Backend detail: {error_message[:400]}*",
            ])

            return "\n".join(lines)

        if not title or not desc:
            gr.Warning("Please provide at least a paper title and description.")
            yield (
                "*Please provide a paper title and research description to generate content.*",
                "",
                gr.update(visible=False),
                gr.update(visible=False),
            )
            return
        if not is_api_configured():
            provider = get_provider_name()
            if provider == "ollama":
                gr.Warning("Set OLLAMA_BASE_URL and OLLAMA_MODEL in your .env file, and ensure Ollama is running.")
                missing_msg = "*Ollama is not configured. Add `LLM_PROVIDER=ollama`, `OLLAMA_BASE_URL`, and `OLLAMA_MODEL` to `.env`.*"
            elif provider == "openai":
                gr.Warning("Set OPENAI_API_KEY in your .env file to enable OpenAI generation.")
                missing_msg = "*OpenAI API key is missing. Add `LLM_PROVIDER=openai` and `OPENAI_API_KEY` to `.env`, then try again.*"
            else:
                gr.Warning("Set GEMINI_API_KEY in your .env file to enable Gemini generation.")
                missing_msg = "*Gemini API key is missing. Add `LLM_PROVIDER=gemini` and `GEMINI_API_KEY` to `.env`, then try again.*"
            yield (
                missing_msg,
                "",
                gr.update(visible=False),
                gr.update(visible=False),
            )
            return

        file_contexts = []
        if ctx_files:
            for f in ctx_files:
                try:
                    r = process_file(f.name)
                    if r.get("content"):
                        file_contexts.append(
                            f"[File: {r['filename']} | {r['word_count']} words]\n" + r["content"]
                        )
                except Exception:
                    pass

        config = {
            "title": title, "paper_type": p_type, "field": field,
            "target_journal": target, "style": style, "description": desc,
            "objectives": obj, "findings": find, "keywords": kw,
            "sections": sects or PAPER_SECTIONS, "word_count": wc,
        }

        accumulated = ""
        final_words = 0
        final_tokens = 0
        try:
            for chunk in generate_paper_streaming(config, file_contexts):
                if chunk.startswith("\n\n__METADATA__:"):
                    try:
                        meta = json.loads(chunk.split("__METADATA__:", 1)[1])
                        final_words = meta.get("words", 0)
                        final_tokens = meta.get("tokens", 0)
                    except Exception:
                        pass
                    break
                accumulated += chunk
                yield accumulated, "", gr.update(), gr.update()

            if accumulated:
                save_paper(username, title, accumulated, p_type)
                update_usage(username, final_tokens, final_words, new_paper=True)
                record_generation(username, final_tokens, final_words)
                reading_time = compute_reading_time(accumulated)
                meta_html = word_count_badge_html(final_words, reading_time)
                yield accumulated, meta_html, gr.update(), gr.update()
        except RuntimeError as exc:
            fallback = _offline_draft(str(exc))
            fallback_words = len(fallback.split())
            fallback_meta = word_count_badge_html(fallback_words, compute_reading_time(fallback))

            # Persist fallback so the user can keep working even if API quota is exhausted.
            save_paper(username, title, fallback, p_type)
            update_usage(username, 0, fallback_words, new_paper=True)

            gr.Warning(f"{get_provider_display_name()} is temporarily unavailable. Generated an offline draft instead.")
            yield fallback, fallback_meta, gr.update(), gr.update()
        except Exception as exc:
            gr.Error(f"Unexpected generation error: {exc}")
            yield (
                accumulated or "*Unexpected error while generating paper. Please try again.*",
                "",
                gr.update(visible=False),
                gr.update(visible=False),
            )

    generate_btn.click(
        fn=_gen_paper,
        inputs=[paper_title, paper_type, academic_field, target_journal, language_style,
                description, objectives, findings, keywords,
                sections_checkboxes, word_count_slider, context_upload],
        outputs=[paper_output, output_meta, download_md_file, download_docx_file],
    )

    # Clear output
    clear_btn.click(
        fn=lambda: ("", "", gr.update(visible=False), gr.update(visible=False)),
        outputs=[paper_output, output_meta, download_md_file, download_docx_file],
    )

    # Download markdown
    dl_md_btn.click(
        fn=lambda text: _make_md_download(text),
        inputs=[paper_output],
        outputs=[download_md_file],
    )

    # Download docx
    dl_docx_btn.click(
        fn=lambda text, title: _make_docx_download(text, title),
        inputs=[paper_output, paper_title],
        outputs=[download_docx_file],
    )

    # Improve section
    def _improve(paper_text, section_name, instructions):
        if not paper_text:
            gr.Warning("No paper to improve.")
            return ""
        if not section_name:
            gr.Warning("Please specify the section name.")
            return ""
        sects = extract_sections(paper_text)
        original = sects.get(section_name, paper_text[:2000])
        accumulated = ""
        try:
            for chunk in improve_section_streaming(original, section_name, instructions):
                accumulated += chunk
                yield accumulated
        except RuntimeError as exc:
            gr.Error(str(exc))
            yield "*Error improving section.*"

    improve_btn.click(
        fn=_improve,
        inputs=[paper_output, improve_section_name, improve_instructions],
        outputs=[improve_output],
    )

    # Upload files
    def _upload_files(files):
        if not files:
            return info_html("No files selected."), _list_files_html(username)
        user_upload_dir = os.path.join(UPLOAD_DIR, username)
        os.makedirs(user_upload_dir, exist_ok=True)
        existing = list(Path(user_upload_dir).iterdir())
        if len(existing) >= MAX_FILES_PER_USER:
            return error_html(f"File limit reached ({MAX_FILES_PER_USER} max)."), _list_files_html(username)
        messages = []
        for f in files:
            size_mb = get_file_size_mb(f.name)
            if size_mb > MAX_FILE_SIZE_MB:
                messages.append(f"⚠️ {Path(f.name).name} exceeds {MAX_FILE_SIZE_MB} MB — skipped.")
                continue
            dest = os.path.join(user_upload_dir, Path(f.name).name)
            shutil.copy2(f.name, dest)
            increment_file_count(username)
            record_upload(username, Path(f.name).name, Path(f.name).suffix.lstrip("."))
            messages.append(f"✅ {Path(f.name).name} ({size_mb:.1f} MB)")
        return success_html("<br>".join(messages)), _list_files_html(username)

    upload_btn.click(
        fn=_upload_files,
        inputs=[file_upload_zone],
        outputs=[upload_status, files_list_html],
    )

    refresh_files_btn.click(
        fn=lambda: _list_files_html(username),
        outputs=[files_list_html],
    )

    # Papers
    def _refresh_papers():
        ps = list_papers(username)
        grid = _papers_grid_html(ps)
        count = f'<div style="color:#94a3b8;font-size:13px;">{len(ps)} paper(s)</div>'
        choices = [(p["title"], p["path"]) for p in ps]
        return grid, count, gr.update(choices=choices)

    refresh_papers_btn.click(
        fn=_refresh_papers,
        outputs=[papers_grid_html, papers_count_html, paper_select],
    )

    paper_select.change(
        fn=lambda path: read_paper(path) if path else "",
        inputs=[paper_select],
        outputs=[paper_viewer],
    )

    def _delete_paper_fn(path):
        if not path:
            return error_html("Nothing selected."), _papers_grid_html(list_papers(username)), gr.update()
        ok = delete_paper(path)
        ps = list_papers(username)
        choices = [(p["title"], p["path"]) for p in ps]
        status = success_html("Paper deleted.") if ok else error_html("Could not delete.")
        return status, _papers_grid_html(ps), gr.update(choices=choices)

    delete_paper_btn.click(
        fn=_delete_paper_fn,
        inputs=[paper_select],
        outputs=[delete_status, papers_grid_html, paper_select],
    )

    download_paper_btn.click(
        fn=lambda path: gr.update(value=path, visible=True) if path else gr.update(visible=False),
        inputs=[paper_select],
        outputs=[download_paper_md],
    )

    # Stats
    def _refresh_stats():
        u = get_user(username) or session
        cards = stats_row_html(u)
        chart = _build_activity_chart(username)
        evts = get_recent_activity(username, limit=15)
        log = "".join(activity_item_html(e) for e in evts) or empty_state_html(
            "📊", "No activity yet")
        return cards, chart, log

    refresh_stats_btn.click(
        fn=_refresh_stats,
        outputs=[stats_cards_html, stats_chart, activity_log_html],
    )

    # Load initial chart
    demo_load_chart = _build_activity_chart(username)
    if demo_load_chart is not None:
        stats_chart.value = demo_load_chart


# ---------------------------------------------------------------------------
# Internal HTML builders
# ---------------------------------------------------------------------------

def _header_user_html(user: dict) -> str:
    from auth import get_initials, get_avatar_color
    initials = get_initials(user.get("full_name", ""))
    color = get_avatar_color(user.get("username", ""))
    return f"""
    <div style="display:flex;align-items:center;gap:10px;padding-right:8px;">
        <div style="
            width:34px;height:34px;border-radius:50%;
            background:{color};display:flex;align-items:center;
            justify-content:center;font-weight:700;font-size:13px;color:white;">
            {initials}
        </div>
        <div>
            <div style="font-size:13px;font-weight:700;color:#e2e8f0;">{user.get('full_name','')}</div>
            <div style="font-size:11px;color:#94a3b8;">{user.get('role','')}</div>
        </div>
    </div>
    """


def _list_files_html(username: str) -> str:
    if not username:
        return ""
    user_upload_dir = os.path.join(UPLOAD_DIR, username)
    os.makedirs(user_upload_dir, exist_ok=True)
    files = sorted(Path(user_upload_dir).iterdir(),
                   key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        return empty_state_html("📁", "No files uploaded yet",
                                "Upload PDF, DOCX, TXT, XLSX, or CSV files.")
    rows = ""
    for fp in files:
        stat = fp.stat()
        size_kb = round(stat.st_size / 1024, 1)
        mtime = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
        ext = fp.suffix.lstrip(".")
        badge = file_type_badge(ext)
        rows += f"""
        <tr style="border-bottom:1px solid #2d3561;">
            <td style="padding:10px 12px;color:#e2e8f0;font-size:13px;">{fp.name}</td>
            <td style="padding:10px 12px;">{badge}</td>
            <td style="padding:10px 12px;color:#94a3b8;font-size:13px;">{size_kb} KB</td>
            <td style="padding:10px 12px;color:#94a3b8;font-size:13px;">{mtime}</td>
        </tr>"""
    return f"""
    <div style="background:#1a1d2e;border:1px solid #2d3561;border-radius:12px;overflow:hidden;margin-top:16px;">
        <table style="width:100%;border-collapse:collapse;">
            <thead><tr style="background:#252840;">
                <th style="padding:10px 12px;text-align:left;color:#a5b4fc;font-size:12px;font-weight:700;">File Name</th>
                <th style="padding:10px 12px;text-align:left;color:#a5b4fc;font-size:12px;font-weight:700;">Type</th>
                <th style="padding:10px 12px;text-align:left;color:#a5b4fc;font-size:12px;font-weight:700;">Size</th>
                <th style="padding:10px 12px;text-align:left;color:#a5b4fc;font-size:12px;font-weight:700;">Uploaded</th>
            </tr></thead>
            <tbody>{rows}</tbody>
        </table>
    </div>"""


def _papers_grid_html(papers: list) -> str:
    if not papers:
        return empty_state_html("📄", "No papers yet",
                                "Generate your first paper in the 'Write Paper' tab.")
    cards = "".join(paper_card_html(p) for p in papers)
    return (
        '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px;">'
        + cards + "</div>"
    )


def _build_activity_chart(username: str):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.ticker as mticker

        activity = get_activity_last_30_days(username)
        dates = [a["date"][-5:] for a in activity]
        papers = [a["papers"] for a in activity]
        uploads = [a["uploads"] for a in activity]

        fig, ax = plt.subplots(figsize=(10, 3.5))
        fig.patch.set_facecolor("#1a1d2e")
        ax.set_facecolor("#252840")

        x = range(len(dates))
        ax.bar(x, papers, color="#667eea", alpha=0.8, label="Papers Generated", zorder=3)
        ax.bar(x, uploads, bottom=papers, color="#43e97b", alpha=0.7,
               label="Files Uploaded", zorder=3)

        ax.set_xticks(list(x)[::3])
        ax.set_xticklabels(dates[::3], rotation=45, fontsize=9, color="#94a3b8")
        ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
        ax.tick_params(colors="#94a3b8")
        for spine in ["bottom", "left"]:
            ax.spines[spine].set_color("#2d3561")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_ylabel("Count", color="#94a3b8", fontsize=10)
        ax.grid(axis="y", color="#2d3561", linestyle="--", alpha=0.5, zorder=0)
        ax.legend(facecolor="#252840", labelcolor="#94a3b8", edgecolor="#2d3561", fontsize=10)
        fig.tight_layout()
        return fig
    except Exception:
        return None


def _make_md_download(text: str):
    if not text:
        return gr.update(visible=False)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".md", prefix="paper_",
                                      mode="w", encoding="utf-8")
    tmp.write(text)
    tmp.close()
    return gr.update(value=tmp.name, visible=True)


def _make_docx_download(text: str, title: str):
    if not text:
        return gr.update(visible=False)
    tmp_path = tempfile.mktemp(suffix=".docx", prefix="paper_")
    try:
        export_paper_docx(text, title or "Paper", tmp_path)
        return gr.update(value=tmp_path, visible=True)
    except Exception as exc:
        gr.Warning(f"Could not create DOCX: {exc}")
        return gr.update(visible=False)


def _api_warning_html() -> str:
    provider = get_provider_name()
    if provider == "ollama":
        config_hint = "Set <code>LLM_PROVIDER=ollama</code>, <code>OLLAMA_BASE_URL</code>, and <code>OLLAMA_MODEL</code> in your <code>.env</code> file."
    elif provider == "openai":
        config_hint = "Set <code>LLM_PROVIDER=openai</code> and <code>OPENAI_API_KEY</code> in your <code>.env</code> file."
    else:
        config_hint = "Set <code>LLM_PROVIDER=gemini</code> and <code>GEMINI_API_KEY</code> in your <code>.env</code> file."

    return """
    <div style="background:rgba(245,158,11,0.1);border:1px solid rgba(245,158,11,0.3);
        color:#fcd34d;padding:12px 16px;border-radius:10px;font-size:13px;margin-top:8px;">
        ⚠️ <strong>LLM provider is not configured.</strong>
        """ + config_hint + """
    </div>"""


def _formats_badge_html() -> str:
    return """
    <div style="background:#1a1d2e;border:1px solid #2d3561;border-radius:12px;padding:20px;">
        <div style="font-size:13px;font-weight:700;color:#a5b4fc;margin-bottom:12px;">
            Supported Formats
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:8px;">
            <span style="background:#ef444422;color:#ef4444;border:1px solid #ef444455;
                padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700;">PDF</span>
            <span style="background:#3b82f622;color:#3b82f6;border:1px solid #3b82f655;
                padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700;">DOCX</span>
            <span style="background:#6b728022;color:#9ca3af;border:1px solid #6b728055;
                padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700;">TXT</span>
            <span style="background:#10b98122;color:#10b981;border:1px solid #10b98155;
                padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700;">XLSX</span>
            <span style="background:#f59e0b22;color:#f59e0b;border:1px solid #f59e0b55;
                padding:4px 12px;border-radius:20px;font-size:12px;font-weight:700;">CSV</span>
        </div>
        <div style="margin-top:12px;font-size:12px;color:#6b7280;">
            Max file size: 10 MB<br>Max files: 20 per user
        </div>
    </div>"""

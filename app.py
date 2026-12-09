"""Resume Screener. Run with: streamlit run app.py"""
import html
import math

import pandas as pd
import streamlit as st

from screener import ai_client
from screener import text as T
from screener.jobs import delete_job, list_jobs, load_job, save_job
from screener.pdf_reader import read_pdf
from screener.pipeline import screen
from screener.validator import check_resume

st.set_page_config(page_title=T.APP_TITLE, layout="centered")

VERDICT_LABEL = {
    "strong": T.VERDICT_STRONG,
    "possible": T.VERDICT_POSSIBLE,
    "weak": T.VERDICT_WEAK,
}
VERDICT_COLOR = {"strong": "green", "possible": "orange", "weak": "gray"}
# bar/ring color, pill background, pill text
VERDICT_STYLE = {
    "strong": ("#2F9E6E", "#E8F5EE", "#1E6B47"),
    "possible": ("#E0A82E", "#FFF3D6", "#8A5A00"),
    "weak": ("#9AA3AF", "#EEF0F3", "#4B5563"),
}

STEPS = {"job": "1. Job Setup", "resumes": "2. Upload Resumes", "results": "3. Results"}

# ---------- Theme and motion (flat colors, motion with a purpose) ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

:root {
    --bg: #FFFCEC;
    --surface: #FFFFFF;
    --accent: #4F6BED;
    --accent-hover: #3F58D4;
    --accent-soft: #E9EDFD;
    --accent-mid: #C5CEFA;
    --text: #1F2937;
    --muted: #6B7280;
    --line: #ECE6CC;
    --track: #F1EDD6;
    --shadow: 0 1px 2px rgba(31, 41, 55, 0.05);
}

/* ---- keyframes ---- */
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
@keyframes rise   { from { opacity: 0; transform: translateY(12px); } }
@keyframes pop    { from { opacity: 0; transform: scale(0.85); } }
@keyframes grow   { from { transform: scaleX(0); } }
@keyframes ringfill { from { stroke-dashoffset: var(--c); } }
@keyframes drift  { from { transform: translate(0, 0) scale(1); } to { transform: translate(-40px, 30px) scale(1.08); } }
@keyframes bob    { from { transform: translateY(0); } to { transform: translateY(-8px); } }
@keyframes sweep  {
    0%   { top: 40px; opacity: 0; }
    6%   { opacity: 1; }
    94%  { opacity: 1; }
    100% { top: 150px; opacity: 0; }
}
@keyframes hl {
    0%   { background: #E6E1C8; }
    3%   { background: var(--accent); }
    22%  { background: var(--accent-mid); }
    45%, 100% { background: #E6E1C8; }
}

/* ---- base ---- */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    font-family: 'DM Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background-color: var(--bg);
    color: var(--text);
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    color: var(--text);
    font-family: 'DM Sans', system-ui, sans-serif;
    letter-spacing: -0.01em;
}
.stApp p, .stApp label, .stApp li,
.stApp [data-testid="stMarkdownContainer"] { color: var(--text); }
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] p { color: var(--muted); }

/* slow drifting background shapes */
[data-testid="stAppViewContainer"]::before,
[data-testid="stAppViewContainer"]::after {
    content: "";
    position: fixed;
    border-radius: 50%;
    pointer-events: none;
    z-index: 0;
}
[data-testid="stAppViewContainer"]::before {
    width: 420px; height: 420px; top: 40px; right: -160px;
    background: #E9EDFD; opacity: 0.7;
    animation: drift 18s ease-in-out infinite alternate;
}
[data-testid="stAppViewContainer"]::after {
    width: 340px; height: 340px; bottom: -120px; left: -110px;
    background: #FBEFB4; opacity: 0.6;
    animation: drift 22s ease-in-out infinite alternate-reverse;
}
[data-testid="stMain"], [data-testid="stMainBlockContainer"] { position: relative; z-index: 1; }

/* ---- hero ---- */
.hero {
    display: flex; align-items: center; justify-content: space-between;
    gap: 28px; padding: 8px 30px 8px 0; margin-bottom: 6px;
}
.hero h1 { font-size: 2.4rem; line-height: 1.15; font-weight: 700; margin: 0 0 8px; padding: 0; }
.hero p  { color: var(--muted); font-size: 1.05rem; margin: 0; max-width: 34ch; }

.doc {
    position: relative; width: 170px; height: 170px; flex: none;
    background: var(--surface); border: 1px solid var(--line);
    border-radius: 14px; box-shadow: 0 8px 22px rgba(31, 41, 55, 0.08);
}
.doc .avatar { position: absolute; left: 18px; top: 14px; width: 20px; height: 20px; border-radius: 50%; background: var(--accent-mid); }
.doc .l { position: absolute; left: 18px; height: 7px; border-radius: 4px; background: #E6E1C8; animation: hl 4s linear infinite; }
.doc .l-head { left: 46px; top: 20px; width: 60px; animation: none; }
.doc .beam {
    position: absolute; left: 8px; right: 8px; height: 3px; border-radius: 2px;
    background: var(--accent); box-shadow: 0 0 0 4px var(--accent-soft);
    animation: sweep 4s linear infinite;
}
.doc .tag {
    position: absolute; padding: 4px 10px; border-radius: 999px; font-size: 0.78rem; font-weight: 600;
    background: #E8F5EE; color: #1E6B47; border: 1px solid #CFE9DA; white-space: nowrap;
    animation: bob 3.2s ease-in-out infinite alternate;
}
.doc .t1 { right: -28px; top: 34px; }
.doc .t2 { left: -30px; bottom: 22px; animation-delay: -1.4s; }

.scan-wrap {
    display: flex; align-items: center; justify-content: center; gap: 34px;
    padding: 22px 16px; margin: 12px 0;
    background: var(--surface); border: 1px dashed var(--accent-mid); border-radius: 14px;
}
.scan-text { color: var(--muted); font-weight: 500; max-width: 20ch; }

/* ---- stepper (radio styled as pills) ---- */
[data-testid="stRadio"] [role="radiogroup"] { gap: 8px; flex-wrap: wrap; }
[data-testid="stRadio"] label {
    background: var(--surface); border: 1px solid var(--line); border-radius: 999px;
    padding: 8px 18px; cursor: pointer; box-shadow: var(--shadow);
    transition: transform 0.2s ease, border-color 0.2s ease, background-color 0.2s ease;
}
[data-testid="stRadio"] label > div:first-of-type { display: none; }
[data-testid="stRadio"] label:hover { border-color: var(--accent); transform: translateY(-2px); }
[data-testid="stRadio"] label:has(input:checked) { background: var(--accent); border-color: var(--accent); }
[data-testid="stRadio"] label:has(input:checked) * { color: #FFFFFF; }

/* each step fades in when it becomes visible */
.st-key-step_job, .st-key-step_resumes, .st-key-step_results { animation: fadeIn 0.45s ease; }

/* ---- inputs and surfaces ---- */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
    background-color: var(--surface); border: 1px solid var(--line);
    border-radius: 10px; color: var(--text); box-shadow: var(--shadow);
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within,
[data-baseweb="select"] > div:focus-within {
    border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft);
}
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea { background-color: var(--surface); color: var(--text); }
[data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"] { background-color: var(--surface); color: var(--text); }

[data-testid="stFileUploaderDropzone"] {
    background-color: var(--surface); border: 1.5px dashed #DDD5B4; border-radius: 12px;
    transition: border-color 0.2s ease, background-color 0.2s ease, transform 0.2s ease;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--accent); background-color: var(--accent-soft); transform: scale(1.01);
}
[data-testid="stExpander"] {
    background-color: var(--surface); border: 1px solid var(--line);
    border-radius: 12px; box-shadow: var(--shadow); transition: border-color 0.2s ease;
}
[data-testid="stExpander"]:hover { border-color: var(--accent-mid); }
[data-testid="stMetric"] {
    background-color: var(--bg); border: 1px solid var(--line); border-radius: 12px; padding: 14px 16px;
}
[data-testid="stMetricLabel"] p { color: var(--muted); }
[data-testid="stMetricValue"] { color: var(--text); }
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }

[data-testid="stAlert"] { border-radius: 10px; padding: 6px 10px; border: 1px solid transparent; }
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) { background-color: #E8F5EE; border-color: #CFE9DA; color: #1E6B47; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"])   { background-color: #FDEEEE; border-color: #F6D3D3; color: #A12B2B; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) { background-color: #FFF6E0; border-color: #F5E3B3; color: #8A5A00; }
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"])    { background-color: var(--accent-soft); border-color: #D3DBFA; color: #2E3F94; }
[data-testid="stAlert"] p { color: inherit; }

.stProgress > div > div > div > div { background-color: var(--accent); }
.stProgress > div > div > div { background-color: var(--accent-soft); }

/* ---- buttons ---- */
.stButton > button, .stDownloadButton > button {
    background-color: var(--surface); color: var(--text); border: 1px solid var(--line);
    border-radius: 10px; padding: 8px 18px; box-shadow: var(--shadow);
    transition: transform 0.2s ease, border-color 0.2s ease, background-color 0.2s ease, box-shadow 0.2s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: var(--accent); color: var(--accent); background-color: var(--accent-soft);
    transform: translateY(-2px); box-shadow: 0 6px 14px rgba(79, 107, 237, 0.15);
}
.stButton > button:active, .stDownloadButton > button:active { transform: scale(0.97); }
.stButton > button[kind="primary"] { background-color: var(--accent); border-color: var(--accent); color: #FFFFFF; }
.stButton > button[kind="primary"] p { color: #FFFFFF; }
.stButton > button[kind="primary"]:hover { background-color: var(--accent-hover); border-color: var(--accent-hover); color: #FFFFFF; }

button:focus-visible, [role="radio"]:focus-visible, label:focus-within { outline: 2px solid var(--accent); outline-offset: 2px; }

/* ---- results: stats ---- */
.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 6px 0 14px; }
.stat {
    background: var(--surface); border: 1px solid var(--line); border-radius: 12px;
    padding: 14px 16px; animation: rise 0.5s ease backwards; animation-delay: var(--d);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.stat:hover { transform: translateY(-2px); border-color: var(--accent-mid); }
.stat b { display: block; font-size: 1.9rem; line-height: 1.1; font-weight: 700; }
.stat span { color: var(--muted); font-size: 0.88rem; }

/* ---- results: ranking ---- */
.rank-list { display: flex; flex-direction: column; gap: 10px; margin: 8px 0 18px; }
.rank-row {
    display: grid; grid-template-columns: 34px minmax(110px, 1.1fr) 2fr 56px 96px;
    align-items: center; gap: 14px; padding: 12px 16px;
    background: var(--surface); border: 1px solid var(--line); border-radius: 12px;
    animation: rise 0.5s ease backwards; animation-delay: var(--d);
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}
.rank-row:hover { transform: translateY(-2px); border-color: var(--accent); box-shadow: 0 8px 20px rgba(31, 41, 55, 0.08); }
.rank-row .rk {
    width: 28px; height: 28px; border-radius: 50%; display: grid; place-items: center;
    background: var(--accent-soft); color: var(--accent); font-weight: 700; font-size: 0.85rem;
}
.rank-row .nm { font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.rank-row .pc { font-weight: 700; text-align: right; }
.bar { height: 8px; border-radius: 6px; background: var(--track); overflow: hidden; }
.bar > i {
    display: block; height: 100%; border-radius: 6px; background: var(--accent); transform-origin: left;
    animation: grow 0.9s cubic-bezier(0.2, 0.8, 0.2, 1) backwards; animation-delay: calc(var(--d, 0s) + 0.2s);
}
.pill { padding: 4px 10px; border-radius: 999px; font-size: 0.78rem; font-weight: 600; text-align: center; white-space: nowrap; }

/* ---- results: candidate detail ---- */
.ring { position: relative; width: 96px; height: 96px; display: grid; place-items: center; }
.ring svg { position: absolute; inset: 0; transform: rotate(-90deg); }
.ring-bg { fill: none; stroke: var(--track); stroke-width: 8; }
.ring-fg { fill: none; stroke-width: 8; stroke-linecap: round; animation: ringfill 1.1s cubic-bezier(0.2, 0.8, 0.2, 1) backwards; }
.ring span { font-weight: 700; font-size: 1.15rem; }

.chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 6px 0 14px; }
.chip {
    padding: 5px 12px; border-radius: 999px; font-size: 0.85rem; font-weight: 500;
    animation: pop 0.35s ease backwards; animation-delay: var(--d); transition: transform 0.15s ease;
}
.chip:hover { transform: scale(1.06); }
.chip.ok   { background: #E8F5EE; color: #1E6B47; }
.chip.miss { background: #FDEEEE; color: #A12B2B; }

.parts { margin-top: 10px; }
.parts-title { color: var(--muted); font-size: 0.85rem; margin-bottom: 6px; }
.part { display: grid; grid-template-columns: 110px 1fr 46px; align-items: center; gap: 12px; margin: 6px 0; font-size: 0.88rem; }
.part b { text-align: right; }

@media (max-width: 640px) {
    .hero { flex-direction: column; align-items: flex-start; padding-right: 0; }
    .doc .t1 { right: -10px; } .doc .t2 { left: -10px; }
    .rank-row { grid-template-columns: 30px 1fr 52px; }
    .rank-row .bar { grid-column: 1 / -1; order: 5; }
    .rank-row .pill { grid-column: 1 / -1; order: 6; }
    .stats { grid-template-columns: 1fr; }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
}

/* ---- Text boxes: black text on a white box (job description and title) ---- */
.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    caret-color: #4F6BED;
}
.stTextInput input {
    background-color: #FFFFFF !important;
    color: #1F2937 !important;
    -webkit-text-fill-color: #1F2937 !important;
    caret-color: #4F6BED;
}
.stTextArea textarea::placeholder, .stTextInput input::placeholder {
    color: #6B7280 !important;
    -webkit-text-fill-color: #6B7280 !important;
}

/* ---- Upload boxes: blue button with white text, readable hint text ---- */
[data-testid="stFileUploaderDropzone"] button {
    background-color: #4F6BED !important;
    border: 1px solid #4F6BED !important;
    border-radius: 10px !important;
    transition: transform 0.2s ease, background-color 0.2s ease;
}
[data-testid="stFileUploaderDropzone"] button:hover {
    background-color: #3F58D4 !important;
    transform: translateY(-2px);
}
[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploaderDropzone"] button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
[data-testid="stFileUploaderDropzoneInstructions"],
[data-testid="stFileUploaderDropzoneInstructions"] * {
    color: #6B7280 !important;
    -webkit-text-fill-color: #6B7280 !important;
}
[data-testid="stFileUploaderFile"],
[data-testid="stFileUploaderFile"] * {
    color: #1F2937 !important;
    -webkit-text-fill-color: #1F2937 !important;
}
</style>
""",
    unsafe_allow_html=True,
)


# ---------- small HTML helpers ----------
def esc(value):
    """Escape text for safe use inside HTML (and keep $ from triggering math mode)."""
    return html.escape(str(value)).replace("$", "&#36;")


def H(s):
    """Collapse an HTML snippet to one line so Markdown treats it as a raw block."""
    return "".join(line.strip() for line in s.strip().splitlines())


def pct(value):
    try:
        return max(0.0, min(100.0, float(value)))
    except (TypeError, ValueError):
        return 0.0


def doc_graphic():
    """Animated resume sheet: a scan beam sweeps down and lights up each line."""
    start, end, cycle = 40, 150, 4.0
    rows = [(44, 72), (62, 90), (80, 58), (98, 84), (116, 66), (134, 78)]
    lines = "".join(
        f'<span class="l" style="top:{top}px;width:{w}%;max-width:{w * 1.3:.0f}px;'
        f'animation-delay:{(top - start) / (end - start) * cycle:.2f}s"></span>'
        for top, w in rows
    )
    return (
        '<div class="doc" aria-hidden="true"><span class="avatar"></span>'
        '<span class="l l-head"></span>' + lines + '<span class="beam"></span>'
        '<span class="tag t1">✓ Skills</span><span class="tag t2">✓ Experience</span></div>'
    )


def ring(score, color):
    c = 2 * math.pi * 34
    off = c * (1 - pct(score) / 100)
    return H(
        f'<div class="ring"><svg viewBox="0 0 80 80" width="96" height="96">'
        f'<circle class="ring-bg" cx="40" cy="40" r="34"></circle>'
        f'<circle class="ring-fg" cx="40" cy="40" r="34" '
        f'style="--c:{c:.2f};stroke:{color};stroke-dasharray:{c:.2f};stroke-dashoffset:{off:.2f}"></circle>'
        f'</svg><span>{esc(score)}%</span></div>'
    )


def show_chips(items, kind):
    """Show skills as small animated chips."""
    if not items:
        st.caption(T.NONE)
        return
    cls, icon, tip = ("ok", "✓", "Matched") if kind == "found" else ("miss", "✕", "Missing")
    chips = "".join(
        f'<span class="chip {cls}" title="{tip}" style="--d:{min(i, 12) * 0.04:.2f}s">{icon} {esc(s)}</span>'
        for i, s in enumerate(items)
    )
    st.markdown(f'<div class="chips">{chips}</div>', unsafe_allow_html=True)


def part_bars(p):
    rows = [(T.PART_SKILLS, p["skills"]), (T.PART_EXPERIENCE, p["experience"]), (T.PART_TEXT, p["text"])]
    if p["ai"] is not None:
        rows.append((T.PART_AI, p["ai"]))
    body = "".join(
        f'<div class="part"><span>{esc(label)}</span>'
        f'<div class="bar"><i style="width:{pct(v):.0f}%"></i></div><b>{esc(v)}%</b></div>'
        for label, v in rows
    )
    st.markdown(
        f'<div class="parts"><div class="parts-title">{esc(T.SCORE_PARTS)}</div>{body}</div>',
        unsafe_allow_html=True,
    )


def go(step):
    st.session_state["step"] = step


# ---------- Header ----------
st.markdown(
    H(
        f"""<div class="hero"><div><h1>{esc(T.APP_TITLE)}</h1><p>{esc(T.APP_SUBTITLE)}</p></div>{doc_graphic()}</div>"""
    ),
    unsafe_allow_html=True,
)

# ---------- Stepper ----------
st.session_state.setdefault("step", "job")
if "goto" in st.session_state:  # set by the screening run, applied before the stepper is drawn
    st.session_state["step"] = st.session_state.pop("goto")


def step_label(key):
    done = {
        "job": bool(st.session_state.get("jd_text", "").strip()),
        "resumes": bool(st.session_state.get("resume_files")),
        "results": bool(st.session_state.get("output")),
    }[key]
    return ("✓ " if done else "") + STEPS[key]


st.radio(
    "Step", list(STEPS), key="step", horizontal=True,
    format_func=step_label, label_visibility="collapsed",
)
step = st.session_state["step"]

# Show the toast after the rerun, so the rerun does not clear it.
if st.session_state.pop("show_toast", False):
    st.toast("Analysis complete!", icon="✅")

# Every step stays rendered (so uploads and text are kept); inactive ones are hidden.
hidden = []
for k in STEPS:
    if k != step:
        hidden += [
            f".st-key-step_{k}",
            f'[data-testid="stLayoutWrapper"]:has(> .st-key-step_{k})',
            f'[data-testid="stElementContainer"]:has(> .st-key-step_{k})',
        ]
st.markdown(f"<style>{','.join(hidden)}{{display:none !important;}}</style>", unsafe_allow_html=True)

# ---------- Step 1: job description ----------
with st.container(key="step_job"):
    saved = list_jobs()
    choice = st.selectbox(T.JOB_SELECT, [T.NEW_JOB] + saved)

    if st.session_state.get("loaded_choice") != choice:
        st.session_state["loaded_choice"] = choice
        if choice == T.NEW_JOB:
            st.session_state["jd_title"], st.session_state["jd_text"] = "", ""
        else:
            job = load_job(choice)
            st.session_state["jd_title"], st.session_state["jd_text"] = job["title"], job["text"]

    upload = st.file_uploader(T.JOB_UPLOAD, type=["pdf", "txt"], key="jd_file")
    if upload is not None:
        file_key = f"{upload.name}-{upload.size}"
        if st.session_state.get("jd_file_key") != file_key:
            st.session_state["jd_file_key"] = file_key
            try:
                raw = upload.getvalue()
                if upload.name.lower().endswith(".pdf"):
                    st.session_state["jd_text"] = read_pdf(raw)
                else:
                    st.session_state["jd_text"] = raw.decode("utf-8", errors="ignore")
                if not st.session_state.get("jd_title"):
                    st.session_state["jd_title"] = upload.name.rsplit(".", 1)[0]
            except Exception:
                st.error(T.JOB_FILE_ERROR)

    st.text_input(T.JOB_TITLE, key="jd_title")
    st.text_area(T.JOB_TEXT, key="jd_text", height=220, help=T.JOB_TEXT_HELP)

    col_save, col_delete, _ = st.columns([1, 1, 2])
    if col_save.button(T.JOB_SAVE):
        if not st.session_state["jd_title"].strip():
            st.warning(T.JOB_NEED_TITLE)
        elif not st.session_state["jd_text"].strip():
            st.warning(T.JOB_NEED_TEXT)
        else:
            save_job(st.session_state["jd_title"].strip(), st.session_state["jd_text"])
            st.success(T.JOB_SAVED)
    if choice != T.NEW_JOB and col_delete.button(T.JOB_DELETE):
        delete_job(choice)
        st.session_state["loaded_choice"] = None
        st.success(T.JOB_DELETED)
        st.rerun()

    st.button("Next: upload resumes", type="primary", on_click=go, args=("resumes",), key="next_resumes")

# ---------- Step 2: resumes ----------
with st.container(key="step_resumes"):
    files = st.file_uploader(
        T.RESUME_UPLOAD, type=["pdf"], accept_multiple_files=True,
        help=T.RESUME_HELP, key="resume_files",
    )
    if files:
        st.caption(T.RESUME_COUNT.format(n=len(files)))

    has_key = ai_client.available()
    if has_key:
        use_ai = st.checkbox(T.USE_AI, value=True, help=T.USE_AI_HELP)
    else:
        use_ai = False
        st.warning(T.NO_KEY)

    run_clicked = st.button(T.RUN, type="primary")

    if run_clicked:
        jd_text = st.session_state["jd_text"].strip()
        if not jd_text:
            st.warning(T.JOB_NEED_TEXT)
        elif not files:
            st.warning(T.NEED_RESUMES)
        else:
            scan_box = st.empty()
            scan_box.markdown(
                H(f'<div class="scan-wrap">{doc_graphic()}<div class="scan-text">Scanning resumes against the job description</div></div>'),
                unsafe_allow_html=True,
            )
            bar = st.progress(0.0)
            status = st.empty()
            resumes, skipped = {}, []
            for i, f in enumerate(files):
                name = f.name.rsplit(".", 1)[0].replace("_", " ").replace("-", " ").strip()
                status.write(T.READING.format(name=name))
                try:
                    body = read_pdf(f.getvalue())
                except Exception:
                    body = ""
                if not body:
                    skipped.append(T.FILE_NO_TEXT.format(name=f.name))
                else:
                    # Only real resumes pass. Job descriptions and other files are skipped.
                    ok, why = check_resume(body, jd_text)
                    if ok:
                        resumes[name] = body
                    else:
                        skipped.append(T.SKIP_REASONS[why].format(name=f.name))
                bar.progress((i + 1) / (2 * len(files)))

            def on_progress(i, total, name):
                status.write(T.ANALYZING.format(name=name))
                bar.progress(0.5 + 0.5 * i / total)

            if resumes:
                req, results, warns = screen(
                    st.session_state["jd_title"], jd_text, resumes, use_ai, on_progress
                )
                st.session_state["output"] = {
                    "req": req, "results": results, "warns": warns, "skipped": skipped,
                }
                st.session_state["goto"] = "results"
                st.session_state["show_toast"] = True
                scan_box.empty()
                bar.empty()
                status.empty()
                st.rerun()

            scan_box.empty()
            bar.empty()
            status.empty()
            for msg in skipped:
                st.warning(msg)
            st.warning(T.NO_VALID)

# ---------- Step 3: results ----------
with st.container(key="step_results"):
    output = st.session_state.get("output")
    if not output:
        st.caption("No results yet. Finish steps 1 and 2, then select Screen resumes.")
        st.button("Go to resume upload", on_click=go, args=("resumes",), key="empty_go")
    else:
        req, results = output["req"], output["results"]
        if output["warns"]:
            st.warning(T.AI_FAILED)
        for msg in output.get("skipped", []):
            st.warning(msg)

        strong = sum(1 for r in results if r["verdict"] == "strong")
        st.subheader(T.SUMMARY.format(strong=strong, total=len(results)))

        top = max((pct(r["score"]) for r in results), default=0)
        st.markdown(
            H(
                f"""<div class="stats">
                <div class="stat" style="--d:0s"><b>{len(results)}</b><span>Candidates</span></div>
                <div class="stat" style="--d:.08s"><b>{strong}</b><span>Strong matches</span></div>
                <div class="stat" style="--d:.16s"><b>{top:g}%</b><span>Top score</span></div>
                </div>"""
            ),
            unsafe_allow_html=True,
        )

        with st.expander(T.JOB_NEEDS):
            st.write(", ".join(req["skills"]) or T.NONE)
            st.write(f"{T.MIN_YEARS}: {req['min_years']}")

        rows = []
        for i, r in enumerate(results):
            color, pill_bg, pill_fg = VERDICT_STYLE[r["verdict"]]
            rows.append(
                f'<div class="rank-row" style="--d:{i * 0.08:.2f}s">'
                f'<span class="rk">{i + 1}</span><span class="nm">{esc(r["name"])}</span>'
                f'<div class="bar"><i style="width:{pct(r["score"]):.0f}%;background:{color}"></i></div>'
                f'<span class="pc">{esc(r["score"])}%</span>'
                f'<span class="pill" style="background:{pill_bg};color:{pill_fg}">{esc(VERDICT_LABEL[r["verdict"]])}</span>'
                f"</div>"
            )
        st.markdown(f'<div class="rank-list">{"".join(rows)}</div>', unsafe_allow_html=True)

        table = pd.DataFrame([
            {
                T.COL_RANK: i + 1,
                T.COL_NAME: r["name"],
                T.COL_MATCH: r["score"],
                T.COL_RESULT: VERDICT_LABEL[r["verdict"]],
            }
            for i, r in enumerate(results)
        ])
        with st.expander("Table view (sortable)"):
            st.dataframe(
                table,
                hide_index=True,
                use_container_width=True,
                column_config={
                    T.COL_MATCH: st.column_config.ProgressColumn(
                        T.COL_MATCH, min_value=0, max_value=100, format="%d%%"
                    )
                },
            )

        st.markdown("#### Candidate details")
        for i, r in enumerate(results):
            label = f"{i + 1}. {r['name']} - {r['score']}% - {VERDICT_LABEL[r['verdict']]}"
            with st.expander(label, expanded=(i == 0 and r["verdict"] == "strong")):
                col_score, col_years = st.columns([1, 1])
                with col_score:
                    st.markdown(ring(r["score"], VERDICT_STYLE[r["verdict"]][0]), unsafe_allow_html=True)
                with col_years:
                    st.metric(label=T.YEARS, value=f"{r['years']:g}")

                st.markdown(f"**{T.SKILLS_FOUND}**")
                show_chips(r["found"], "found")
                st.markdown(f"**{T.SKILLS_MISSING}**")
                show_chips(r["missing"], "missing")

                if r["note"]:
                    st.markdown(f"**{T.AI_NOTE}:** {r['note']}")
                part_bars(r["parts"])

        csv = pd.DataFrame([
            {
                T.COL_RANK: i + 1,
                T.COL_NAME: r["name"],
                T.COL_MATCH: r["score"],
                T.COL_RESULT: VERDICT_LABEL[r["verdict"]],
                T.SKILLS_FOUND: "; ".join(r["found"]),
                T.SKILLS_MISSING: "; ".join(r["missing"]),
                T.YEARS: r["years"],
            }
            for i, r in enumerate(results)
        ]).to_csv(index=False)
        st.download_button(T.DOWNLOAD, csv, file_name="results.csv", mime="text/csv")

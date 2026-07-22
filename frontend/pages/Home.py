"""Home / Upload page – calls the CloudCompress backend API over HTTP.

The backend URL is read from the BACKEND_URL environment variable
(default: http://localhost:8000).  Set it to point at a remote server
when running the frontend on a different machine.
"""

import base64
import os
from datetime import datetime, timezone

import requests
import streamlit as st

from shared.ui import apply_page_theme, render_hero, render_section_title
from shared.state import format_size, init_compression_state, record_compression
from frontend.config import BACKEND_URL

# Supported types are fetched from the API at startup; fall back to a known set
# if the backend is unreachable so the page still renders.
_FALLBACK_TYPES = ["png", "jpg", "jpeg", "pdf", "txt"]
MAX_FILE_SIZE = 200 * 1024 * 1024  # 200 MB


def _fetch_supported_types() -> list[str]:
    """Ask the backend which file types it accepts."""
    try:
        resp = requests.get(f"{BACKEND_URL}/supported-types", timeout=4)
        resp.raise_for_status()
        return resp.json().get("types", _FALLBACK_TYPES)
    except Exception:
        return _FALLBACK_TYPES


# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Upload", page_icon="📤", layout="wide")
apply_page_theme()
init_compression_state()

st.image(os.path.join("Assets", "logo.png"), width=220)

render_hero(
    "Upload and compress files",
    "Phase two supports PNG, JPG, PDF, and TXT with local compression plus session-state tracking.",
    "Local compression workspace",
    "<p class='cc-muted'>Choose a file, pick a compression preset, and download the result immediately. The dashboard keeps a session-level history so you can compare runs without leaving the app.</p>",
)

# ---------------------------------------------------------------------------
# Backend health banner
# ---------------------------------------------------------------------------

@st.cache_data(ttl=30)
def _check_backend() -> bool:
    try:
        r = requests.get(f"{BACKEND_URL}/health", timeout=4)
        return r.status_code == 200
    except Exception:
        return False


if not _check_backend():
    st.warning(
        f"⚠️ Cannot reach the backend at **{BACKEND_URL}**. "
        "Compression is unavailable. Check that the API server is running, "
        "or set the `BACKEND_URL` environment variable to the correct address.",
        icon="🔌",
    )

# ---------------------------------------------------------------------------
# Supported formats
# ---------------------------------------------------------------------------

supported_types = _fetch_supported_types()

render_section_title(
    "Supported formats",
    "Each file type uses a different optimization path tuned to how that format stores data.",
)

format_cols = st.columns(4)
format_cards = [
    ("PDF", "Streamed page content cleanup and object deduplication."),
    ("PNG", "Lossless image optimization with Pillow compression settings."),
    ("JPG", "Quality-based recompression with progressive output."),
    ("TXT", "Whitespace normalization and newline cleanup."),
]

for column, (label, description) in zip(format_cols, format_cards):
    with column:
        st.markdown(
            f"<div class='cc-card'><h3 style='margin-top:0;'>{label}</h3><p class='cc-muted'>{description}</p></div>",
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# Upload form
# ---------------------------------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload a PDF, PNG, JPG, or TXT file",
    type=supported_types,
    accept_multiple_files=False,
)

compression_presets = {
    "low": 2,
    "med": 5,
    "high": 7,
    "extreme": 9,
}

selected_preset = st.selectbox(
    "Compression level",
    options=list(compression_presets.keys()),
    index=1,
    help="Choose how aggressive the compression should be.",
)

compression_level = compression_presets[selected_preset]

if uploaded_file is not None:
    meta_cols = st.columns(3)
    meta_cols[0].markdown(
        f"<div class='cc-card-soft'><div class='cc-muted'>File</div><div style='font-size:1.05rem; font-weight:600;'>{uploaded_file.name}</div></div>",
        unsafe_allow_html=True,
    )
    meta_cols[1].markdown(
        f"<div class='cc-card-soft'><div class='cc-muted'>Size</div><div style='font-size:1.05rem; font-weight:600;'>{format_size(uploaded_file.size)}</div></div>",
        unsafe_allow_html=True,
    )
    meta_cols[2].markdown(
        f"<div class='cc-card-soft'><div class='cc-muted'>Preset</div><div style='font-size:1.05rem; font-weight:600;'>{selected_preset.title()} · {compression_level}</div></div>",
        unsafe_allow_html=True,
    )

    if uploaded_file.size > MAX_FILE_SIZE:
        st.error(
            f"File too large ({format_size(uploaded_file.size)}). "
            "Maximum allowed size is 200 MB."
        )
        st.stop()

    st.success(
        f"File '{uploaded_file.name}' uploaded successfully "
        f"({format_size(uploaded_file.size)})"
    )

    st.caption(f"Selected preset: {selected_preset} ({compression_level})")

    # -----------------------------------------------------------------------
    # Compress button – calls the backend API
    # -----------------------------------------------------------------------

    if st.button("Compress File"):

        with st.spinner("Compressing file via API…"):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/compress",
                    files={"file": (uploaded_file.name, uploaded_file.read(), "application/octet-stream")},
                    data={"compression_level": str(compression_level)},
                    timeout=120,
                )
            except requests.exceptions.ConnectionError:
                st.error(
                    f"❌ Could not connect to the backend at **{BACKEND_URL}**. "
                    "Make sure the API server is running."
                )
                st.stop()
            except requests.exceptions.Timeout:
                st.error("❌ The compression request timed out. Try a smaller file or lower compression level.")
                st.stop()

        if response.status_code != 200:
            detail = response.json().get("detail", response.text)
            st.error(f"❌ Backend error ({response.status_code}): {detail}")
            st.stop()

        payload = response.json()
        compressed_bytes = base64.b64decode(payload["data"])
        compressed_size = payload["compressed_size"]
        reduction_percent = payload["reduction_percent"]
        file_type = payload["file_type"]
        mime_type = payload["mime_type"]
        download_name = payload["filename"]

        compression_summary = {
            "file_name": uploaded_file.name,
            "original_size": payload["original_size"],
            "compressed_size": compressed_size,
            "reduction_percent": reduction_percent,
            "preset": selected_preset,
            "level": compression_level,
            "processed_at": datetime.now(timezone.utc).isoformat(),
            "compressed_bytes": compressed_bytes,
            "mime_type": mime_type,
            "download_name": download_name,
            "file_type": file_type,
        }
        record_compression(compression_summary)

        st.download_button(
            label="Download compressed file",
            data=compressed_bytes,
            file_name=download_name,
            mime=mime_type,
        )

        result_cols = st.columns(3)
        result_cols[0].markdown(
            f"<div class='cc-card-soft'><div class='cc-muted'>Compressed size</div><div style='font-size:1.05rem; font-weight:600;'>{format_size(compressed_size)}</div></div>",
            unsafe_allow_html=True,
        )
        result_cols[1].markdown(
            f"<div class='cc-card-soft'><div class='cc-muted'>Reduction</div><div style='font-size:1.05rem; font-weight:600;'>{reduction_percent:.2f}%</div></div>",
            unsafe_allow_html=True,
        )
        result_cols[2].markdown(
            f"<div class='cc-card-soft'><div class='cc-muted'>Type</div><div style='font-size:1.05rem; font-weight:600;'>{file_type.upper()}</div></div>",
            unsafe_allow_html=True,
        )

        st.success("Compression complete. Your download is ready.")
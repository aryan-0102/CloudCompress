from __future__ import annotations

import streamlit as st


SESSION_KEY_LATEST = "latest_compression"
SESSION_KEY_HISTORY = "compression_history"


def init_compression_state() -> None:
	if SESSION_KEY_LATEST not in st.session_state:
		st.session_state[SESSION_KEY_LATEST] = None
	if SESSION_KEY_HISTORY not in st.session_state:
		st.session_state[SESSION_KEY_HISTORY] = []


def record_compression(summary: dict) -> None:
	init_compression_state()
	st.session_state[SESSION_KEY_LATEST] = summary
	st.session_state[SESSION_KEY_HISTORY] = [
		summary,
		*st.session_state[SESSION_KEY_HISTORY][:9],
	]


def format_size(size_bytes: int) -> str:
	return f"{size_bytes / 1024 / 1024:.2f} MB"
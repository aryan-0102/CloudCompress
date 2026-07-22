import os

import pandas as pd
import streamlit as st

from shared.ui import apply_page_theme, render_hero, render_section_title
from shared.state import format_size, init_compression_state


st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
apply_page_theme()
init_compression_state()

st.image(os.path.join("Assets", "logo.png"), width=220)

render_hero(
	"Compression dashboard",
	"Session-level summary of the most recent uploads and compression results.",
	"Operational view",
	"<p class='cc-muted'>Use this page to review the latest compression job, compare history, and inspect how much storage each run saved.</p>",
)

latest = st.session_state.latest_compression

if latest is None:
	st.markdown(
		"<div class='cc-card'><h3 style='margin-top:0;'>No runs yet</h3><p class='cc-muted'>Upload and compress a file on the Upload page to see dashboard metrics here.</p></div>",
		unsafe_allow_html=True,
	)
else:
	render_section_title("Latest job", "A compact summary of the most recent compression result.")
	metric_cols = st.columns(4)
	metric_cols[0].markdown(
		f"<div class='cc-card-soft'><div class='cc-muted'>File</div><div style='font-size:1rem; font-weight:600;'>{latest['file_name']}</div></div>",
		unsafe_allow_html=True,
	)
	metric_cols[1].markdown(
		f"<div class='cc-card-soft'><div class='cc-muted'>Original size</div><div style='font-size:1rem; font-weight:600;'>{format_size(latest['original_size'])}</div></div>",
		unsafe_allow_html=True,
	)
	metric_cols[2].markdown(
		f"<div class='cc-card-soft'><div class='cc-muted'>Compressed size</div><div style='font-size:1rem; font-weight:600;'>{format_size(latest['compressed_size'])}</div></div>",
		unsafe_allow_html=True,
	)
	metric_cols[3].markdown(
		f"<div class='cc-card-soft'><div class='cc-muted'>Reduction</div><div style='font-size:1rem; font-weight:600;'>{latest['reduction_percent']:.2f}%</div></div>",
		unsafe_allow_html=True,
	)

	st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
	st.markdown(
		f"<div class='cc-card'><h3 style='margin-top:0;'>Job metadata</h3><div class='cc-grid'><div><div class='cc-muted'>Preset</div><div style='font-weight:600;'>{latest['preset']}</div></div><div><div class='cc-muted'>Level</div><div style='font-weight:600;'>{latest['level']}</div></div><div><div class='cc-muted'>Type</div><div style='font-weight:600;'>{latest['file_type'].upper()}</div></div><div><div class='cc-muted'>Processed</div><div style='font-weight:600;'>{latest['processed_at']}</div></div></div></div>",
		unsafe_allow_html=True,
	)

	st.download_button(
		label="Download latest compressed file",
		data=latest["compressed_bytes"],
		file_name=latest.get("download_name", f'compressed_{latest["file_name"]}'),
		mime=latest.get("mime_type", "application/octet-stream"),
	)

render_section_title("Recent compressions", "A short queue of the last ten compression runs.")

if not st.session_state.compression_history:
	st.markdown(
		"<div class='cc-card'><p class='cc-muted' style='margin:0;'>No compression history yet.</p></div>",
		unsafe_allow_html=True,
	)
else:
	recent_jobs = pd.DataFrame(
		[
			{
				"File": item["file_name"],
				"Original": format_size(item["original_size"]),
				"Compressed": format_size(item["compressed_size"]),
				"Reduction": f'{item["reduction_percent"]:.2f}%',
				"Preset": item["preset"],
				"When": item["processed_at"],
			}
			for item in st.session_state.compression_history
		]
	)
	st.dataframe(recent_jobs, use_container_width=True, hide_index=True)
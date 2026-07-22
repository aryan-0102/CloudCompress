import streamlit as st

from shared.ui import apply_page_theme, render_hero, render_section_title


st.set_page_config(page_title="About", page_icon="ℹ️", layout="wide")
apply_page_theme()

render_hero(
	"About CloudCompress",
	"A local, event-ready compression demo built to show how the product can evolve from Streamlit MVP to AWS architecture.",
	"Project overview",
	"<p class='cc-muted'>This version focuses on fast local compression, clear metrics, and a dashboard that can later be swapped for cloud-backed processing and observability.</p>",
)

render_section_title("Algorithms used", "The app uses a different strategy for each supported file type.")

algo_cols = st.columns(2)

with algo_cols[0]:
	st.markdown(
		"""
		<div class='cc-card'>
			<h3 style='margin-top:0;'>PDF compression</h3>
			<ul>
				<li>Uses <strong>PyPDF</strong> to clone and rewrite the document.</li>
				<li>Calls <strong>page.compress_content_streams()</strong> to reduce page content stream size.</li>
				<li>Optionally deduplicates identical objects with <strong>compress_identical_objects()</strong>.</li>
				<li>Best for documents with repeated elements, embedded resources, and verbose page streams.</li>
			</ul>
		</div>
		""",
		unsafe_allow_html=True,
	)

with algo_cols[1]:
	st.markdown(
		"""
		<div class='cc-card'>
			<h3 style='margin-top:0;'>Image compression</h3>
			<ul>
				<li>Uses <strong>Pillow</strong> to reopen and rewrite PNG and JPG files.</li>
				<li>JPG output uses quality-based recompression with <strong>optimize</strong> and <strong>progressive</strong> encoding.</li>
				<li>PNG output uses lossless optimization and adjustable <strong>compress_level</strong>.</li>
				<li>Better for screenshots, photos, and graphics where recompression can save space fast.</li>
			</ul>
		</div>
		""",
		unsafe_allow_html=True,
	)

st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

text_cols = st.columns(2)

with text_cols[0]:
	st.markdown(
		"""
		<div class='cc-card'>
			<h3 style='margin-top:0;'>Text normalization</h3>
			<ul>
				<li>Removes trailing spaces and collapses repeated blank lines.</li>
				<li>Preserves readable content while trimming noisy whitespace.</li>
				<li>Encoded back as UTF-8 for a smaller, cleaner text file.</li>
				<li>Useful for notes, logs, exported text, and documentation drafts.</li>
			</ul>
		</div>
		""",
		unsafe_allow_html=True,
	)

with text_cols[1]:
	st.markdown(
		"""
		<div class='cc-card'>
			<h3 style='margin-top:0;'>Current product direction</h3>
			<ul>
				<li>Phase 1: local Streamlit upload, compress, and download.</li>
				<li>Phase 2: dashboard metrics and session history.</li>
				<li>Next: move compression into AWS Lambda and queue jobs with SQS.</li>
				<li>Later: add DynamoDB tracking, analytics, and user-facing security controls.</li>
			</ul>
		</div>
		""",
		unsafe_allow_html=True,
	)

render_section_title("What this demo is showing", "Why the architecture matters beyond the UI.")
st.markdown(
	"""
<div class='cc-shell'>
<ul>
<li><strong>Fast feedback loop:</strong> users can upload a file and immediately see size reduction.</li>
<li><strong>Extensible architecture:</strong> the same file-type dispatch can later run in backend workers.</li>
<li><strong>Cloud-ready story:</strong> the roadmap naturally expands into S3, Lambda, SQS, DynamoDB, and CloudWatch.</li>
<li><strong>Resume value:</strong> it demonstrates product thinking, file processing, and system design together.</li>
</ul>
</div>
""",
	unsafe_allow_html=True,
)
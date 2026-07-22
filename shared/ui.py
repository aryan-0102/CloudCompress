from __future__ import annotations

import streamlit as st


def apply_page_theme() -> None:
	st.markdown(
		"""
		<style>
			:root {
				--cc-bg: #08121f;
				--cc-surface: rgba(10, 20, 34, 0.82);
				--cc-surface-strong: #101d32;
				--cc-border: rgba(134, 174, 255, 0.16);
				--cc-text: #edf3ff;
				--cc-muted: #9eb0d2;
				--cc-accent: #64d2ff;
				--cc-accent-2: #7cffa4;
			}

			.stApp {
				background:
					radial-gradient(circle at top left, rgba(100, 210, 255, 0.18), transparent 30%),
					radial-gradient(circle at top right, rgba(124, 255, 164, 0.12), transparent 24%),
					linear-gradient(180deg, #08121f 0%, #0b1526 55%, #07101b 100%);
				color: var(--cc-text);
			}

			.block-container {
				padding-top: 1.8rem;
				padding-bottom: 2.5rem;
			}

			h1, h2, h3, h4, p, li, label, .stCaption, .stMarkdown, .stDataFrame {
				color: var(--cc-text) !important;
			}

			[data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
				color: var(--cc-text) !important;
			}

			[data-testid="stSidebar"] {
				background: rgba(5, 10, 18, 0.92);
			}

			.cc-shell {
				border: 1px solid var(--cc-border);
				background: linear-gradient(180deg, rgba(16, 29, 50, 0.9), rgba(10, 20, 34, 0.88));
				border-radius: 24px;
				padding: 1.4rem 1.5rem;
				box-shadow: 0 22px 60px rgba(0, 0, 0, 0.32);
			}

			.cc-hero {
				border: 1px solid var(--cc-border);
				background:
					linear-gradient(135deg, rgba(100, 210, 255, 0.16), rgba(124, 255, 164, 0.08)),
					rgba(8, 18, 31, 0.8);
				border-radius: 28px;
				padding: 1.6rem;
				box-shadow: 0 22px 70px rgba(0, 0, 0, 0.28);
			}

			.cc-pill {
				display: inline-flex;
				align-items: center;
				gap: 0.45rem;
				padding: 0.35rem 0.75rem;
				border-radius: 999px;
				background: rgba(100, 210, 255, 0.14);
				border: 1px solid rgba(100, 210, 255, 0.25);
				color: var(--cc-accent);
				font-size: 0.82rem;
				font-weight: 600;
				letter-spacing: 0.02em;
			}

			.cc-card {
				border: 1px solid var(--cc-border);
				background: var(--cc-surface);
				border-radius: 20px;
				padding: 1rem 1rem 1.1rem;
			}

			.cc-card-soft {
				border: 1px solid var(--cc-border);
				background: rgba(16, 29, 50, 0.58);
				border-radius: 18px;
				padding: 0.95rem 1rem;
			}

			.cc-accent {
				color: var(--cc-accent);
			}

			.cc-muted {
				color: var(--cc-muted);
			}

			.cc-grid {
				display: grid;
				grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
				gap: 0.8rem;
			}

			.cc-tag {
				display: inline-block;
				padding: 0.3rem 0.65rem;
				margin: 0 0.4rem 0.4rem 0;
				border-radius: 999px;
				border: 1px solid rgba(134, 174, 255, 0.18);
				background: rgba(16, 29, 50, 0.8);
				color: var(--cc-text);
				font-size: 0.82rem;
			}

			div[data-baseweb="select"] > div,
			div[data-baseweb="input"] > div,
			textarea,
			input {
				background-color: rgba(16, 29, 50, 0.72) !important;
				color: var(--cc-text) !important;
				border-color: rgba(134, 174, 255, 0.18) !important;
			}
		</style>
		""",
		unsafe_allow_html=True,
	)


def render_hero(title: str, subtitle: str, eyebrow: str, body: str | None = None) -> None:
	left, right = st.columns([3, 1])
	with left:
		st.markdown(f'<div class="cc-pill">{eyebrow}</div>', unsafe_allow_html=True)
		st.markdown(f"# {title}")
		st.markdown(f"<p class='cc-muted'>{subtitle}</p>", unsafe_allow_html=True)
		if body:
			st.markdown(body)
	with right:
		st.markdown(
			"""
			<div class="cc-shell">
				<div class="cc-muted">CloudCompress</div>
				<h3 style="margin:0.35rem 0 0.4rem 0;">Fast, local compression</h3>
				<p style="margin:0; line-height:1.55;">A polished Streamlit front end for PDFs, images, and text, with a roadmap for async AWS processing.</p>
			</div>
			""",
			unsafe_allow_html=True,
		)


def render_section_title(title: str, subtitle: str | None = None) -> None:
	st.markdown(f"## {title}")
	if subtitle:
		st.markdown(f"<p class='cc-muted'>{subtitle}</p>", unsafe_allow_html=True)

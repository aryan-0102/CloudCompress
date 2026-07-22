"""Password change page.

Currently operates in UI-only mode (no auth backend in Phase 2).
The form validates inputs client-side and is structured to accept a
real auth API call in Phase 3 – swap the _submit_password_change()
stub for an actual requests.post() call to the auth service.
"""

import re

import streamlit as st

from shared.ui import apply_page_theme, render_hero, render_section_title

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Update Password", page_icon="🔑", layout="wide")
apply_page_theme()

# ---------------------------------------------------------------------------
# Extra styles specific to this page
# ---------------------------------------------------------------------------

st.markdown(
    """
    <style>
        .pw-strength-bar {
            height: 6px;
            border-radius: 999px;
            margin: 0.4rem 0 0.2rem 0;
            transition: width 0.3s ease, background 0.3s ease;
        }
        .pw-rule {
            display: flex;
            align-items: center;
            gap: 0.4rem;
            font-size: 0.82rem;
            margin: 0.18rem 0;
            color: var(--cc-muted);
        }
        .pw-rule.ok  { color: var(--cc-accent-2); }
        .pw-rule.bad { color: #ff6b6b; }
        .cc-divider {
            border: none;
            border-top: 1px solid var(--cc-border);
            margin: 1.2rem 0;
        }
        /* tighten password input spacing */
        .pw-form .stTextInput { margin-bottom: 0.2rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------

render_hero(
    "Update your password",
    "Keep your account secure by changing your password regularly.",
    "Account security",
    "<p class='cc-muted'>Enter your current password to verify your identity, then choose a strong new password. "
    "Changes will apply to all active sessions once Phase 3 authentication is enabled.</p>",
)

# ---------------------------------------------------------------------------
# Password strength helper
# ---------------------------------------------------------------------------

_RULES = [
    ("At least 8 characters",          lambda p: len(p) >= 8),
    ("At least one uppercase letter",   lambda p: bool(re.search(r"[A-Z]", p))),
    ("At least one lowercase letter",   lambda p: bool(re.search(r"[a-z]", p))),
    ("At least one digit",              lambda p: bool(re.search(r"\d", p))),
    ("At least one special character",  lambda p: bool(re.search(r"[^A-Za-z0-9]", p))),
]


def _strength(password: str) -> int:
    """Return 0–5 based on how many rules pass."""
    return sum(1 for _, check in _RULES if check(password))


def _strength_label(score: int) -> tuple[str, str]:
    """Return (label, CSS colour) for a given strength score."""
    if score <= 1:
        return "Very weak", "#ff4d4d"
    if score == 2:
        return "Weak", "#ff9f43"
    if score == 3:
        return "Fair", "#ffd32a"
    if score == 4:
        return "Strong", "#64d2ff"
    return "Very strong", "#7cffa4"


def _render_strength_meter(password: str) -> None:
    score = _strength(password)
    label, colour = _strength_label(score)
    pct = int(score / len(_RULES) * 100)

    st.markdown(
        f"""
        <div class="pw-strength-bar"
             style="width:{pct}%; background:{colour};"></div>
        <div style="font-size:0.8rem; color:{colour}; font-weight:600; margin-bottom:0.6rem;">
            {label}
        </div>
        """,
        unsafe_allow_html=True,
    )

    for text, check in _RULES:
        passed = check(password)
        css = "ok" if passed else "bad"
        icon = "✅" if passed else "❌"
        st.markdown(
            f"<div class='pw-rule {css}'>{icon} {text}</div>",
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Phase 3 stub – replace body with requests.post() when auth API is live
# ---------------------------------------------------------------------------

def _submit_password_change(current: str, new: str) -> tuple[bool, str]:
    """Attempt a password change via the auth API.

    Phase 2 stub: always returns success so the UI flow can be demoed.
    Phase 3: replace with something like:
        resp = requests.post(
            f"{BACKEND_URL}/auth/change-password",
            json={"current_password": current, "new_password": new},
            headers={"Authorization": f"Bearer {st.session_state.token}"},
            timeout=10,
        )
        if resp.status_code == 200:
            return True, "Password updated successfully."
        return False, resp.json().get("detail", "Unknown error.")
    """
    _ = current, new  # suppress unused-variable warnings
    return True, "Password updated successfully. (Auth API not yet connected — Phase 3.)"


# ---------------------------------------------------------------------------
# Form
# ---------------------------------------------------------------------------

render_section_title("Change password", "All fields are required.")

# Use two columns so the form isn't too wide on large screens.
form_col, info_col = st.columns([2, 1])

with form_col:
    with st.form("change_password_form", clear_on_submit=False):
        st.markdown("<div class='pw-form'>", unsafe_allow_html=True)

        current_password = st.text_input(
            "Current password",
            type="password",
            placeholder="Enter your current password",
        )

        st.markdown("<hr class='cc-divider'>", unsafe_allow_html=True)

        new_password = st.text_input(
            "New password",
            type="password",
            placeholder="Choose a strong new password",
        )

        confirm_password = st.text_input(
            "Confirm new password",
            type="password",
            placeholder="Re-enter your new password",
        )

        st.markdown("</div>", unsafe_allow_html=True)

        submitted = st.form_submit_button("Update password", use_container_width=True)

    # Strength meter updates live (outside the form so it re-renders on every keystroke)
    if new_password:
        _render_strength_meter(new_password)

    # Validation + submission
    if submitted:
        errors: list[str] = []

        if not current_password:
            errors.append("Current password is required.")

        if not new_password:
            errors.append("New password is required.")
        elif _strength(new_password) < 3:
            errors.append("New password is too weak – aim for at least 'Fair' strength.")

        if new_password and confirm_password and new_password != confirm_password:
            errors.append("New passwords do not match.")

        if not confirm_password:
            errors.append("Please confirm your new password.")

        if errors:
            for msg in errors:
                st.error(msg)
        else:
            ok, message = _submit_password_change(current_password, new_password)
            if ok:
                st.success(f"✅ {message}")
                st.balloons()
            else:
                st.error(f"❌ {message}")

with info_col:
    st.markdown(
        """
        <div class='cc-card'>
            <h3 style='margin-top:0;'>Password tips</h3>
            <ul style='padding-left:1.2rem; line-height:1.8;'>
                <li>Use a <strong>passphrase</strong> instead of a single word.</li>
                <li>Mix <strong>UPPER</strong> and <strong>lower</strong> case letters.</li>
                <li>Add <strong>numbers</strong> and <strong>symbols</strong> like <code>!@#$</code>.</li>
                <li>Avoid names, dates, or dictionary words.</li>
                <li>Use a <strong>password manager</strong> to generate and store unique passwords.</li>
            </ul>
            <hr class='cc-divider'>
            <p class='cc-muted' style='font-size:0.82rem; margin:0;'>
                🔒 Passwords are never stored in plain text.<br>
                Full auth integration arrives in <strong>Phase 3</strong>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Phase 3 status notice
# ---------------------------------------------------------------------------

st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
render_section_title("Phase 3 integration note", "What gets wired up next.")
st.markdown(
    """
    <div class='cc-shell'>
        <ul>
            <li><strong>Auth API endpoint:</strong> <code>POST /auth/change-password</code> will accept a bearer token + current/new passwords.</li>
            <li><strong>Token management:</strong> login state stored in <code>st.session_state</code> and refreshed on success.</li>
            <li><strong>Verification codes:</strong> optional email/TOTP step before the change is committed.</li>
            <li><strong>Session invalidation:</strong> all other active sessions terminated on a successful password change.</li>
        </ul>
    </div>
    """,
    unsafe_allow_html=True,
)
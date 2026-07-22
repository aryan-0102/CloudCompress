import os

import streamlit as st

# Navigation
upload_page = st.Page(
    os.path.join('frontend', 'pages', 'Home.py'),
    title='Upload',
    icon='📤'
)

dashboard_page = st.Page(
    os.path.join('frontend', 'pages', 'Dashboard.py'),
    title='Dashboard',
    icon='📊'
)

about_page = st.Page(
    os.path.join('frontend', 'pages', 'About.py'),
    title='About',
    icon='ℹ️'
)

password_page = st.Page(
    os.path.join('frontend', 'pages', 'ForgotPass.py'),
    title='Update Password',
    icon='🔑'
)

pg = st.navigation([upload_page, dashboard_page, about_page, password_page])
pg.run()
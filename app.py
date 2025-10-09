import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Stock Analysis Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Redirect to home page
st.switch_page("pages/01_🏠_Home.py")

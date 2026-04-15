
import streamlit as st

DEMO_USER = "admin"
DEMO_PASSWORD = "admin"

def init_auth_state():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = ""

def login_form():
    st.subheader("Acceso a la plataforma")
    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Usuario")
        password = st.text_input("Contraseña", type="password")
        submitted = st.form_submit_button("Entrar")
    if submitted:
        if username == DEMO_USER and password == DEMO_PASSWORD:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.success("Acceso concedido")
            st.rerun()
        else:
            st.error("Credenciales incorrectas. Usa admin / admin")

def require_login():
    init_auth_state()
    if not st.session_state.logged_in:
        login_form()
        st.stop()

def logout_button():
    if st.sidebar.button("Cerrar sesión"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

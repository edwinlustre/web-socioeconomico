# login.py
import streamlit as st
from database import connect_db, check_password  # Asegúrate que database.py está en la misma carpeta

def show_login_page():
    st.title("Sistema de Estudio Socioeconómico - NU 🎓")

    role = st.selectbox("Selecciona tu rol:", ["Estudiante", "Administrador"])

    if role == "Estudiante":
        st.subheader("Inicio de Sesión para Estudiantes")
        with st.form("student_login_form"):
            matricula = st.text_input("Matrícula (10 dígitos):", max_chars=10)
            password = st.text_input("Contraseña:", type="password")
            submitted = st.form_submit_button("Ingresar")

            if submitted:
                if not matricula or not password:
                    st.error("Por favor, ingresa tu matrícula y contraseña.")
                    return

                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("SELECT password, full_name FROM students WHERE matricula = ?", (matricula,))
                result = cursor.fetchone()
                conn.close()

                if result and check_password(result[0], password):
                    st.session_state['logged_in'] = True
                    st.session_state['role'] = 'student'
                    st.session_state['matricula'] = matricula
                    st.session_state['full_name'] = result[1]
                    st.rerun()
                else:
                    st.error("Matrícula o contraseña incorrecta.")

    elif role == "Administrador":
        st.subheader("Inicio de Sesión para Administradores")
        with st.form("admin_login_form"):
            username = st.text_input("Usuario:")
            password = st.text_input("Contraseña:", type="password")
            submitted = st.form_submit_button("Ingresar")
        
            if submitted:
                if not username or not password:
                    st.error("Por favor, ingresa tu usuario y contraseña.")
                    return

                conn = connect_db()
                cursor = conn.cursor()
                cursor.execute("SELECT password FROM admins WHERE username = ?", (username,))
                result = cursor.fetchone()
                conn.close()

                if result and check_password(result[0], password):
                    st.session_state['logged_in'] = True
                    st.session_state['role'] = 'admin'
                    st.session_state['username'] = username
                    st.rerun()
                else:
                    st.error("Usuario o contraseña incorrecta.")
# login.py - LOGIN UNIFICADO (detecta automáticamente estudiante o admin)
import streamlit as st
from database import connect_db, check_password

def show_login_page():
    st.title("Sistema de Estudio Socioeconómico - NU 🎓")
    
    st.subheader("Inicio de Sesión")
    st.info("💡 Ingresa tu usuario o matrícula para acceder al sistema")
    
    with st.form("unified_login_form"):
        username_or_matricula = st.text_input(
            "Usuario / Matrícula:", 
            placeholder="Ingresa tu usuario o matrícula (10 dígitos)",
            help="Administradores: usuario | Estudiantes: matrícula de 10 dígitos"
        )
        password = st.text_input("Contraseña:", type="password")
        submitted = st.form_submit_button("Ingresar", use_container_width=True, type="primary")

        if submitted:
            if not username_or_matricula or not password:
                st.error("⚠️ Por favor, ingresa tu usuario/matrícula y contraseña.")
                return

            # Intentar autenticación automática
            user_type, user_data = authenticate_user(username_or_matricula, password)
            
            if user_type == "admin":
                # Es administrador
                st.session_state['logged_in'] = True
                st.session_state['role'] = 'admin'
                st.session_state['username'] = user_data['username']
                st.success(f"✅ Bienvenido, Administrador {user_data['username']}")
                st.rerun()
            
            elif user_type == "student":
                # Es estudiante
                st.session_state['logged_in'] = True
                st.session_state['role'] = 'student'
                st.session_state['matricula'] = user_data['matricula']
                st.session_state['full_name'] = user_data['full_name']
                st.success(f"✅ Bienvenido, {user_data['full_name']}")
                st.rerun()
            
            else:
                # Credenciales incorrectas
                st.error("❌ Usuario/Matrícula o contraseña incorrecta.")
                st.caption("💡 Si olvidaste tu contraseña, solicita su restablecimiento en el "
                           "Departamento de Servicios Escolares.")
    st.markdown("---")
    st.caption("Copyright © 2020-2026 - Desarrollado por Armentesda Group LLC.")

def authenticate_user(username_or_matricula, password):
    """
    Detecta automáticamente si es estudiante o administrador y valida credenciales.
    
    Returns:
        tuple: (user_type, user_data) donde user_type es "admin", "student" o None
    """
    conn = connect_db()
    cursor = conn.cursor()
    
    # PASO 1: Verificar si es una matrícula (estudiante)
    # Las matrículas son de 10 dígitos
    if len(username_or_matricula) == 10 and username_or_matricula.isdigit():
        cursor.execute(
            "SELECT password, full_name FROM students WHERE matricula = %s", 
            (username_or_matricula,)
        )
        result = cursor.fetchone()
        
        if result and check_password(result[0], password):
            conn.close()
            return ("student", {
                'matricula': username_or_matricula,
                'full_name': result[1]
            })
    
    # PASO 2: Si no es matrícula válida, verificar si es administrador
    cursor.execute(
        "SELECT password FROM admins WHERE username = %s", 
        (username_or_matricula,)
    )
    result = cursor.fetchone()
    
    if result and check_password(result[0], password):
        conn.close()
        return ("admin", {
            'username': username_or_matricula
        })
    
    # PASO 3: Credenciales inválidas
    conn.close()
    return (None, None)
    
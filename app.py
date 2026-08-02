# app.py - APLICACIÓN PRINCIPAL CON LOGIN UNIFICADO Y MENÚ COMPLETO
import streamlit as st
from streamlit_option_menu import option_menu

# Importa las funciones de tus módulos
from login import show_login_page
from dashboard import show_student_dashboard, show_admin_dashboard
from study_form import show_socioeconomic_form
from user_profile import show_student_profile, show_manage_students, show_manage_admins

# Configuración inicial de la página
st.set_page_config(page_title="Sistema de Estudio Socio-Economico | NovaUniversitas", layout="wide", page_icon="🎓")

def main():
    """Función principal que actúa como router."""
    
    # Verifica si el usuario ha iniciado sesión
    if 'logged_in' not in st.session_state or not st.session_state.logged_in:
        show_login_page()
    else:
        # Si el usuario está logueado, muestra el menú y la página correspondiente
        role = st.session_state.get('role', 'student')
        
        with st.sidebar:
            # Mostrar información del usuario
            if role == 'student':
                st.title("NU | Estudiante")
                st.info(f"👤 {st.session_state.get('full_name', 'Estudiante')}")
                st.caption(f"📋 {st.session_state.get('matricula', '')}")
            else:
                st.title("NU | Administrador")
                st.info(f"👨‍💼 {st.session_state.get('username', 'Admin')}")
            
            st.markdown("---")
            
            # Menú según el rol
            if role == 'student':
                selected = option_menu(
                    "Menú", 
                    ["Dashboard", "Estudio Socioeconómico", "Mi Perfil"],
                    icons=['house', 'file-earmark-text', 'person-circle'], 
                    menu_icon="cast", 
                    default_index=0
                )
            else:
                # Menú completo para administradores
                selected = option_menu(
                    "Menú Admin", 
                    ["Dashboard", "Gestionar Estudiantes", "Gestionar Administradores"],
                    icons=['speedometer2', 'people-fill', 'shield-lock'], 
                    menu_icon="cast", 
                    default_index=0
                )
            
            st.markdown("---")
            
            # Botón de cerrar sesión
            if st.button("🚪 Cerrar Sesión", use_container_width=True, type="secondary"):
                st.session_state.clear()
                st.rerun()

        # Enrutamiento basado en la selección del menú
        if selected == "Dashboard":
            if role == 'student':
                show_student_dashboard()
            else:
                show_admin_dashboard()
        
        elif selected == "Estudio Socioeconómico" and role == 'student':
            show_socioeconomic_form()
            
        elif selected == "Mi Perfil" and role == 'student':
            show_student_profile()
            
        elif selected == "Gestionar Estudiantes" and role == 'admin':
            show_manage_students()
        
        elif selected == "Gestionar Administradores" and role == 'admin':
            show_manage_admins()

if __name__ == "__main__":
    main()
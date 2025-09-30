# app.py
import streamlit as st
from streamlit_option_menu import option_menu

# Importa las funciones de tus nuevos módulos
from login import show_login_page
from dashboard import show_student_dashboard, show_admin_dashboard
from study_form import show_socioeconomic_form
from user_profile import show_student_profile, show_manage_students

# Configuración inicial de la página
st.set_page_config(page_title="Nova Universitas", layout="wide")

def main():
    """Función principal que actúa como router."""
    
    # Verifica si el usuario ha iniciado sesión
    if 'logged_in' not in st.session_state or not st.session_state.logged_in:
        show_login_page()
    else:
        # Si el usuario está logueado, muestra el menú y la página correspondiente
        role = st.session_state.get('role', 'student')
        
        with st.sidebar:
            st.title(f"NU 🎓 | {role.capitalize()}")
            
            if role == 'student':
                selected = option_menu(
                    "Menú", ["Dashboard", "Estudio Socioeconómico", "Mi Perfil"],
                    icons=['house', 'file-earmark-text', 'person-circle'], 
                    menu_icon="cast", default_index=0
                )
            else: # Rol de Admin
                selected = option_menu(
                    "Menú Admin", ["Dashboard", "Gestionar Estudiantes"],
                    icons=['speedometer2', 'people-fill'], 
                    menu_icon="cast", default_index=0
                )

            if st.button("Cerrar Sesión", use_container_width=True):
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

if __name__ == "__main__":
    main()
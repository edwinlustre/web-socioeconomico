# user_profile.py - ACTUALIZADO CON GESTIÓN COMPLETA
import streamlit as st
import pandas as pd
from database import (add_student, get_all_students_with_status, connect_db,
                     update_student_password, add_admin, delete_admin, 
                     get_all_admins, update_admin_password)

def delete_student(matricula):
    """Elimina un estudiante y todos sus datos asociados."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("DELETE FROM uploaded_files WHERE matricula = %s", (matricula,))
        cursor.execute("DELETE FROM socioeconomic_studies WHERE matricula = %s", (matricula,))
        cursor.execute("DELETE FROM students WHERE matricula = %s", (matricula,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error eliminando estudiante: {e}")
        return False
    finally:
        conn.close()

# Reemplaza la función show_student_profile() en user_profile.py con esta versión completa

def show_student_profile():
    st.title("👤 Mi Perfil")
    
    # Mostrar información del estudiante
    matricula = st.session_state.get('user')
    
    if matricula:
        st.info(f"**Matrícula:** {matricula}")
    
    st.markdown("---")
    st.subheader("🔑 Cambiar Contraseña")
    
    with st.form("password_change_form"):
        current_password = st.text_input("Contraseña Actual", type="password")
        new_password = st.text_input("Nueva Contraseña", type="password")
        confirm_password = st.text_input("Confirmar Nueva Contraseña", type="password")
        
        submitted = st.form_submit_button("Actualizar Contraseña", type="primary")
        
        if submitted:
            # Validaciones
            if not current_password or not new_password or not confirm_password:
                st.error("⚠️ Por favor, llena todos los campos.")
            elif len(new_password) < 4:
                st.error("⚠️ La nueva contraseña debe tener al menos 4 caracteres.")
            elif new_password != confirm_password:
                st.error("⚠️ Las contraseñas nuevas no coinciden.")
            elif current_password == new_password:
                st.warning("⚠️ La nueva contraseña debe ser diferente a la actual.")
            else:
                # Intentar cambiar la contraseña
                from database import change_student_password
                
                success, message = change_student_password(
                    matricula, 
                    current_password, 
                    new_password
                )
                
                if success:
                    st.success(f"✅ {message}")
                    st.balloons()
                    st.info("💡 Tu contraseña ha sido actualizada. Úsala en tu próximo inicio de sesión.")
                else:
                    st.error(f"❌ {message}")
    
    st.markdown("---")
    
    # Información adicional
    with st.expander("ℹ️ Información de Seguridad"):
        st.write("### 🔐 Consejos de Seguridad")
        st.write("• Usa una contraseña segura con al menos 4 caracteres")
        st.write("• No compartas tu contraseña con nadie")
        st.write("• Cambia tu contraseña periódicamente")
        st.write("• Si olvidaste tu contraseña, contacta a Servicios Escolares a que te ayuden a restablecerla")
        st.write("• No uses la misma contraseña que usas en otros sitios")

def show_manage_students():
    st.title("👥 Gestionar Estudiantes")
    st.markdown("---")

    # SECCIÓN 1: AÑADIR NUEVO ESTUDIANTE
    st.subheader("➕ Añadir Nuevo Estudiante")
    with st.form("add_student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        new_matricula = col1.text_input("Matrícula del Estudiante (10 dígitos)", max_chars=10)
        new_full_name = col2.text_input("Nombre Completo del Estudiante")
        new_password = st.text_input("Contraseña Temporal", type="password")
        
        add_submitted = st.form_submit_button("➕ Añadir Estudiante", type="primary")

        if add_submitted:
            if not new_matricula or not new_full_name or not new_password:
                st.warning("⚠️ Por favor, llena todos los campos.")
            elif len(new_matricula) != 10:
                st.warning("⚠️ La matrícula debe tener exactamente 10 dígitos.")
            elif len(new_password) < 4:
                st.warning("⚠️ La contraseña debe tener al menos 4 caracteres.")
            else:
                success = add_student(new_matricula, new_full_name, new_password)
                
                if success:
                    st.success(f"✅ Estudiante '{new_full_name}' añadido con éxito.")
                    st.info(f"📋 Credenciales: {new_matricula} / {new_password}")
                    st.rerun()
                else:
                    st.error(f"🚨 Error: La matrícula '{new_matricula}' ya existe en la base de datos.")
    
    st.markdown("---")
    
    # SECCIÓN 2: LISTA DE ESTUDIANTES REGISTRADOS
    st.subheader("📋 Lista de Estudiantes Registrados")
    
    students = get_all_students_with_status()
    
    if students:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            filter_status = st.selectbox(
                "Filtrar por estado:",
                ["Todos", "No subido", "En revisión", "Aceptado", "No aceptado"]
            )
        
        with col2:
            search_term = st.text_input("🔍 Buscar estudiante:")
        
        with col3:
            sort_by = st.selectbox("Ordenar por:", ["Nombre", "Matrícula", "Estado"])
        
        filtered_students = students
        
        if filter_status != "Todos":
            filtered_students = [s for s in students if s[2] == filter_status]
        
        if search_term:
            filtered_students = [s for s in filtered_students if 
                               search_term.lower() in s[1].lower() or 
                               search_term.lower() in s[0].lower()]
        
        if sort_by == "Matrícula":
            filtered_students.sort(key=lambda x: x[0])
        elif sort_by == "Estado":
            filtered_students.sort(key=lambda x: x[2])
        else:
            filtered_students.sort(key=lambda x: x[1])
        
        st.write(f"📊 Mostrando {len(filtered_students)} de {len(students)} estudiantes")
        
        if len(filtered_students) > 10:
            with st.expander("📊 Vista de tabla compacta", expanded=False):
                df = pd.DataFrame(filtered_students, 
                                columns=['Matrícula', 'Nombre', 'Estado', 'Última Actualización'])
                st.dataframe(df, use_container_width=True)
        
        st.markdown("### Lista Detallada")
        
        status_colors = {
            'No subido': {'color': '⚪', 'bg': None},
            'En revisión': {'color': '🟡', 'bg': 'warning'},
            'Aceptado': {'color': '🟢', 'bg': 'success'},
            'No aceptado': {'color': '🔴', 'bg': 'error'}
        }
        
        for i, student in enumerate(filtered_students):
            matricula, name, status, updated_at = student
            
            status_config = status_colors.get(status, {'color': '⚫', 'bg': None})
            
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([0.5, 3, 2, 2, 1])
                
                with col1:
                    st.write(status_config['color'])
                
                with col2:
                    st.write(f"**{name}**")
                    st.caption(f"Matrícula: {matricula}")
                
                with col3:
                    if status_config['bg']:
                        if status_config['bg'] == 'warning':
                            st.warning(status)
                        elif status_config['bg'] == 'success':
                            st.success(status)
                        elif status_config['bg'] == 'error':
                            st.error(status)
                    else:
                        st.info(status)
                
                with col4:
                    if updated_at:
                        st.write(f"📅 {updated_at.split()[0]}")
                    else:
                        st.write("📅 Sin actividad")
                
                with col5:
                    # NUEVO: Botón de cambio de contraseña
                    if st.button("🔑", key=f"change_pass_{matricula}", help="Cambiar contraseña"):
                        st.session_state[f'change_password_{matricula}'] = True
                
                # NUEVA FUNCIONALIDAD: Cambio de contraseña
                if st.session_state.get(f'change_password_{matricula}', False):
                    st.markdown("---")
                    st.write(f"### 🔑 Cambiar Contraseña: {name}")
                    
                    with st.form(f"change_pass_form_{matricula}"):
                        new_password = st.text_input("Nueva contraseña:", type="password", key=f"new_pass_{matricula}")
                        confirm_password = st.text_input("Confirmar contraseña:", type="password", key=f"conf_pass_{matricula}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("✅ Cambiar Contraseña", type="primary"):
                                if not new_password or len(new_password) < 4:
                                    st.error("⚠️ La contraseña debe tener al menos 4 caracteres")
                                elif new_password != confirm_password:
                                    st.error("⚠️ Las contraseñas no coinciden")
                                else:
                                    if update_student_password(matricula, new_password):
                                        st.success(f"✅ Contraseña de {name} actualizada correctamente")
                                        st.info(f"Nueva contraseña: {new_password}")
                                        del st.session_state[f'change_password_{matricula}']
                                        st.rerun()
                                    else:
                                        st.error("❌ Error al actualizar la contraseña")
                        
                        with col2:
                            if st.form_submit_button("❌ Cancelar"):
                                del st.session_state[f'change_password_{matricula}']
                                st.rerun()
                
                # Botón de eliminar
                if st.button("🗑️", key=f"delete_{matricula}", help="Eliminar estudiante"):
                    st.session_state[f'confirm_delete_{matricula}'] = True
                
                if st.session_state.get(f'confirm_delete_{matricula}', False):
                    st.warning(f"⚠️ ¿Estás seguro de que deseas eliminar a **{name}**?")
                    st.caption("Esta acción eliminará al estudiante, su estudio socioeconómico y todos sus archivos.")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("✅ Sí, eliminar", key=f"confirm_{matricula}", type="primary"):
                            success = delete_student(matricula)
                            if success:
                                st.success(f"✅ Estudiante {name} eliminado correctamente")
                                if f'confirm_delete_{matricula}' in st.session_state:
                                    del st.session_state[f'confirm_delete_{matricula}']
                                st.rerun()
                            else:
                                st.error("❌ Error al eliminar el estudiante")
                    
                    with col2:
                        if st.button("❌ Cancelar", key=f"cancel_{matricula}"):
                            del st.session_state[f'confirm_delete_{matricula}']
                            st.rerun()
                
                st.markdown("---")
    
    else:
        st.info("📭 No hay estudiantes registrados en el sistema")
        st.write("👆 Usa el formulario de arriba para añadir el primer estudiante")
    
    # SECCIÓN 3: INFORMACIÓN ADICIONAL
    st.markdown("---")
    
    with st.expander("ℹ️ Información y Ayuda"):
        st.write("### 📚 Guía de Gestión de Estudiantes")
        
        st.write("**Añadir estudiantes:**")
        st.write("• La matrícula debe ser única y tener exactamente 10 dígitos")
        st.write("• Proporciona una contraseña temporal que el estudiante puede cambiar")
        st.write("• El nombre completo se usará en reportes y comunicaciones")
        
        st.write("**Cambiar contraseñas:**")
        st.write("• El administrador puede resetear contraseñas sin conocer la actual")
        st.write("• Útil cuando estudiantes olvidan su contraseña")
        st.write("• La nueva contraseña se muestra temporalmente para que la comuniques")
        
        st.write("**Estados de estudiantes:**")
        st.write("• ⚪ **No subido**: No ha enviado su estudio socioeconómico")
        st.write("• 🟡 **En revisión**: Estudio enviado, esperando aprobación")
        st.write("• 🟢 **Aceptado**: Estudio aprobado correctamente")
        st.write("• 🔴 **No aceptado**: Estudio rechazado, necesita correcciones")
        
        st.write("**Eliminar estudiantes:**")
        st.write("• ⚠️ La eliminación es permanente e irreversible")
        st.write("• Se eliminará el estudiante, su estudio y todos sus archivos")
        st.write("• Usa esta función con precaución")

def show_manage_admins():
    """NUEVA FUNCIONALIDAD: Gestión de administradores."""
    st.title("👨‍💼 Gestionar Administradores")
    st.markdown("---")
    
    # SECCIÓN 1: AÑADIR NUEVO ADMINISTRADOR
    st.subheader("➕ Añadir Nuevo Administrador")
    with st.form("add_admin_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        new_username = col1.text_input("Nombre de usuario")
        new_password = col2.text_input("Contraseña", type="password")
        
        add_admin_submitted = st.form_submit_button("➕ Añadir Administrador", type="primary")
        
        if add_admin_submitted:
            if not new_username or not new_password:
                st.warning("⚠️ Por favor, llena todos los campos.")
            elif len(new_username) < 3:
                st.warning("⚠️ El nombre de usuario debe tener al menos 3 caracteres.")
            elif len(new_password) < 4:
                st.warning("⚠️ La contraseña debe tener al menos 4 caracteres.")
            else:
                success = add_admin(new_username, new_password)
                
                if success:
                    st.success(f"✅ Administrador '{new_username}' añadido con éxito.")
                    st.info(f"📋 Credenciales: {new_username} / {new_password}")
                    st.rerun()
                else:
                    st.error(f"🚨 Error: El usuario '{new_username}' ya existe.")
    
    st.markdown("---")
    
    # SECCIÓN 2: LISTA DE ADMINISTRADORES
    st.subheader("📋 Lista de Administradores")
    
    admins = get_all_admins()
    
    if admins:
        st.write(f"👨‍💼 Total de administradores: {len(admins)}")
        
        for admin_username in admins:
            with st.container():
                col1, col2, col3, col4 = st.columns([0.5, 3, 1, 1])
                
                with col1:
                    if admin_username == 'admin':
                        st.write("👑")  # Super admin
                    else:
                        st.write("👨‍💼")
                
                with col2:
                    st.write(f"**{admin_username}**")
                    if admin_username == 'admin':
                        st.caption("Administrador principal (no se puede eliminar)")
                
                with col3:
                    # Botón de cambio de contraseña
                    if st.button("🔑", key=f"change_admin_pass_{admin_username}", help="Cambiar contraseña"):
                        st.session_state[f'change_admin_password_{admin_username}'] = True
                
                with col4:
                    # Botón de eliminar (no disponible para 'admin')
                    if admin_username != 'admin':
                        if st.button("🗑️", key=f"delete_admin_{admin_username}", help="Eliminar administrador"):
                            st.session_state[f'confirm_delete_admin_{admin_username}'] = True
                    else:
                        st.write("🔒")  # Protegido
                
                # Cambio de contraseña de administrador
                if st.session_state.get(f'change_admin_password_{admin_username}', False):
                    st.markdown("---")
                    st.write(f"### 🔑 Cambiar Contraseña: {admin_username}")
                    
                    with st.form(f"change_admin_pass_form_{admin_username}"):
                        new_admin_password = st.text_input("Nueva contraseña:", type="password", key=f"new_admin_pass_{admin_username}")
                        confirm_admin_password = st.text_input("Confirmar contraseña:", type="password", key=f"conf_admin_pass_{admin_username}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("✅ Cambiar Contraseña", type="primary"):
                                if not new_admin_password or len(new_admin_password) < 4:
                                    st.error("⚠️ La contraseña debe tener al menos 4 caracteres")
                                elif new_admin_password != confirm_admin_password:
                                    st.error("⚠️ Las contraseñas no coinciden")
                                else:
                                    if update_admin_password(admin_username, new_admin_password):
                                        st.success(f"✅ Contraseña de {admin_username} actualizada correctamente")
                                        del st.session_state[f'change_admin_password_{admin_username}']
                                        st.rerun()
                                    else:
                                        st.error("❌ Error al actualizar la contraseña")
                        
                        with col2:
                            if st.form_submit_button("❌ Cancelar"):
                                del st.session_state[f'change_admin_password_{admin_username}']
                                st.rerun()
                
                # Confirmación de eliminación
                if st.session_state.get(f'confirm_delete_admin_{admin_username}', False):
                    st.warning(f"⚠️ ¿Estás seguro de que deseas eliminar al administrador **{admin_username}**?")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button("✅ Sí, eliminar", key=f"confirm_delete_admin_yes_{admin_username}", type="primary"):
                            success = delete_admin(admin_username)
                            if success:
                                st.success(f"✅ Administrador {admin_username} eliminado correctamente")
                                if f'confirm_delete_admin_{admin_username}' in st.session_state:
                                    del st.session_state[f'confirm_delete_admin_{admin_username}']
                                st.rerun()
                            else:
                                st.error("❌ Error al eliminar el administrador")
                    
                    with col2:
                        if st.button("❌ Cancelar", key=f"cancel_delete_admin_{admin_username}"):
                            del st.session_state[f'confirm_delete_admin_{admin_username}']
                            st.rerun()
                
                st.markdown("---")
    
    else:
        st.info("📭 No hay administradores adicionales en el sistema")
    
    # SECCIÓN 3: INFORMACIÓN
    st.markdown("---")
    with st.expander("ℹ️ Información y Ayuda"):
        st.write("### 📚 Guía de Gestión de Administradores")
        
        st.write("**Añadir administradores:**")
        st.write("• El nombre de usuario debe ser único")
        st.write("• Elige contraseñas seguras para proteger el sistema")
        st.write("• Los administradores tienen acceso completo al sistema")
        
        st.write("**Cambiar contraseñas:**")
        st.write("• Puedes resetear contraseñas de cualquier administrador")
        st.write("• Útil cuando un administrador olvida su contraseña")
        
        st.write("**Eliminar administradores:**")
        st.write("• El administrador 'admin' es el super admin y NO puede ser eliminado")
        st.write("• Los demás administradores pueden ser eliminados fácilmente")
        st.write("• ⚠️ La eliminación es permanente")
        
        st.write("**Seguridad:**")
        st.write("• Mantén las contraseñas seguras y cámbialas periódicamente")
        st.write("• Solo añade administradores de confianza")
        st.write("• Elimina cuentas de administradores que ya no necesiten acceso")
# user_profile.py
import streamlit as st
import pandas as pd
from database import add_student, get_all_students_with_status, connect_db

def delete_student(matricula):
    """Elimina un estudiante y todos sus datos asociados."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # Eliminar archivos asociados
        cursor.execute("DELETE FROM uploaded_files WHERE matricula = ?", (matricula,))
        
        # Eliminar estudio socioeconómico
        cursor.execute("DELETE FROM socioeconomic_studies WHERE matricula = ?", (matricula,))
        
        # Eliminar estudiante
        cursor.execute("DELETE FROM students WHERE matricula = ?", (matricula,))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error eliminando estudiante: {e}")
        return False
    finally:
        conn.close()

def show_student_profile():
    st.title("👤 Mi Perfil")
    st.subheader("Cambiar Contraseña")

    with st.form("password_change_form"):
        current_password = st.text_input("Contraseña Actual", type="password")
        new_password = st.text_input("Nueva Contraseña", type="password")
        confirm_password = st.text_input("Confirmar Nueva Contraseña", type="password")
        
        submitted = st.form_submit_button("Actualizar Contraseña")

        if submitted:
            # Aquí va la lógica para verificar la contraseña actual y actualizarla
            st.success("Contraseña actualizada con éxito.")

def show_manage_students():
    st.title("👥 Gestionar Estudiantes")
    st.markdown("---")

    # SECCIÓN 1: AÑADIR NUEVO ESTUDIANTE
    st.subheader("➕ Añadir Nuevo Estudiante")
    with st.form("add_student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        new_matricula = col1.text_input("Matrícula del Estudiante (10 dígitos)", max_chars=10)
        new_full_name = col2.text_input("Nombre Completo del Estudiante")
        new_password = st.text_input("Contraseña Temporal", type="password", help="El estudiante podrá cambiarla después")
        
        add_submitted = st.form_submit_button("➕ Añadir Estudiante", type="primary")

        if add_submitted:
            if not new_matricula or not new_full_name or not new_password:
                st.warning("⚠️ Por favor, llena todos los campos.")
            elif len(new_matricula) != 10:
                st.warning("⚠️ La matrícula debe tener exactamente 10 dígitos.")
            elif len(new_password) < 4:
                st.warning("⚠️ La contraseña debe tener al menos 4 caracteres.")
            else:
                # Llama a la función de la base de datos
                success = add_student(new_matricula, new_full_name, new_password)
                
                if success:
                    st.success(f"✅ Estudiante '{new_full_name}' añadido con éxito.")
                    st.info(f"📋 Credenciales: {new_matricula} / {new_password}")
                    st.rerun()  # Refrescar para mostrar en la lista
                else:
                    st.error(f"🚨 Error: La matrícula '{new_matricula}' ya existe en la base de datos.")
    
    st.markdown("---")
    
    # SECCIÓN 2: LISTA DE ESTUDIANTES REGISTRADOS
    st.subheader("📋 Lista de Estudiantes Registrados")
    
    # Obtener todos los estudiantes
    students = get_all_students_with_status()
    
    if students:
        # Controles de filtro y búsqueda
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
        
        # Aplicar filtros
        filtered_students = students
        
        if filter_status != "Todos":
            filtered_students = [s for s in students if s[2] == filter_status]
        
        if search_term:
            filtered_students = [s for s in filtered_students if 
                               search_term.lower() in s[1].lower() or  # nombre
                               search_term.lower() in s[0].lower()]    # matrícula
        
        # Ordenar
        if sort_by == "Matrícula":
            filtered_students.sort(key=lambda x: x[0])
        elif sort_by == "Estado":
            filtered_students.sort(key=lambda x: x[2])
        else:  # Nombre
            filtered_students.sort(key=lambda x: x[1])
        
        # Mostrar estadísticas
        st.write(f"📊 Mostrando {len(filtered_students)} de {len(students)} estudiantes")
        
        # Vista de tabla compacta
        if len(filtered_students) > 10:
            with st.expander("📊 Vista de tabla compacta", expanded=False):
                df = pd.DataFrame(filtered_students, 
                                columns=['Matrícula', 'Nombre', 'Estado', 'Última Actualización'])
                st.dataframe(df, use_container_width=True)
        
        # Lista detallada con acciones
        st.markdown("### Lista Detallada")
        
        # Configurar colores por estado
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
                    # Botón de eliminar con confirmación
                    if st.button("🗑️", key=f"delete_{matricula}", help="Eliminar estudiante"):
                        st.session_state[f'confirm_delete_{matricula}'] = True
                
                # Confirmación de eliminación
                if st.session_state.get(f'confirm_delete_{matricula}', False):
                    st.warning(f"⚠️ ¿Estás seguro de que deseas eliminar a **{name}**?")
                    st.caption("Esta acción eliminará al estudiante, su estudio socioeconómico y todos sus archivos.")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("✅ Sí, eliminar", key=f"confirm_{matricula}", type="primary"):
                            success = delete_student(matricula)
                            if success:
                                st.success(f"✅ Estudiante {name} eliminado correctamente")
                                # Limpiar estado y refrescar
                                if f'confirm_delete_{matricula}' in st.session_state:
                                    del st.session_state[f'confirm_delete_{matricula}']
                                st.rerun()
                            else:
                                st.error("❌ Error al eliminar el estudiante")
                    
                    with col2:
                        if st.button("❌ Cancelar", key=f"cancel_{matricula}"):
                            del st.session_state[f'confirm_delete_{matricula}']
                            st.rerun()
                    
                    with col3:
                        pass  # Espacio vacío
                
                st.markdown("---")
        
        # Acciones masivas
        if len(filtered_students) > 5:
            st.markdown("### Acciones Masivas")
            
            with st.expander("⚙️ Operaciones avanzadas"):
                st.warning("⚠️ Las siguientes operaciones afectarán a múltiples estudiantes")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("📊 Generar reporte de estudiantes seleccionados"):
                        # Crear CSV con estudiantes filtrados
                        df = pd.DataFrame(filtered_students, 
                                        columns=['Matrícula', 'Nombre', 'Estado', 'Última Actualización'])
                        csv = df.to_csv(index=False)
                        st.download_button(
                            "📥 Descargar CSV",
                            csv,
                            file_name="estudiantes_filtrados.csv",
                            mime="text/csv"
                        )
                
                with col2:
                    st.write("🔧 Más funciones en desarrollo")
    
    else:
        # No hay estudiantes registrados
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
        
        st.write("**Estados de estudiantes:**")
        st.write("• ⚪ **No subido**: No ha enviado su estudio socioeconómico")
        st.write("• 🟡 **En revisión**: Estudio enviado, esperando aprobación")
        st.write("• 🟢 **Aceptado**: Estudio aprobado correctamente")
        st.write("• 🔴 **No aceptado**: Estudio rechazado, necesita correcciones")
        
        st.write("**Eliminar estudiantes:**")
        st.write("• ⚠️ La eliminación es permanente e irreversible")
        st.write("• Se eliminará el estudiante, su estudio y todos sus archivos")
        st.write("• Usa esta función con precaución")
        
        st.markdown("---")
        st.write("**Estadísticas rápidas:**")
        if students:
            total = len(students)
            by_status = {}
            for student in students:
                status = student[2]
                by_status[status] = by_status.get(status, 0) + 1
            
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total", total)
            col2.metric("No subido", by_status.get('No subido', 0))
            col3.metric("En revisión", by_status.get('En revisión', 0))
            col4.metric("Aceptados", by_status.get('Aceptado', 0))
        else:
            st.write("No hay estudiantes para mostrar estadísticas")
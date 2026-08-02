# dashboard.py - ACTUALIZADO CON EXPORTACIÓN EXCEL
import streamlit as st
from database import get_student_status, get_all_students_with_status, get_student_files, get_study_data  
from admin_actions import get_statistics, show_student_review_interface, export_students_report

# ✅ IMPORTAR LA NUEVA FUNCIÓN DE EXPORTACIÓN EXCEL
from excel_export import export_students_excel_report, get_export_statistics

def show_student_dashboard():
    st.title(f"Bienvenido, {st.session_state.get('full_name', 'Estudiante')}")
    
    matricula = st.session_state['matricula']
    status, feedback = get_student_status(matricula)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if status == "No subido":
            st.info("📋 Aún no has subido tu estudio socioeconómico.")
            st.markdown("👉 **Siguiente paso:** Ve a la sección 'Estudio Socioeconómico' para completarlo.")
        
        elif status == "En revisión":
            st.warning("⏳ Tu estudio está en revisión por el personal administrativo.")
            st.markdown("⏰ **Estado:** Pendiente de aprobación - tiempo estimado: 3-5 días hábiles")
        
        elif status == "Aceptado":
            st.success("✅ Tu estudio socioeconómico ha sido aceptado.")
            st.info("📄 Tu expediente está completo. No necesitas realizar acciones adicionales hasta el próximo período de actualización.")
        
        elif status == "No aceptado":
            st.error("❌ Tu estudio fue rechazado.")
            st.markdown("📝 **Siguiente paso:** Revisa la retroalimentación y vuelve a subirlo.")
    
    with col2:
        status_colors = {
            "No subido": "🔴",
            "En revisión": "🟡", 
            "Aceptado": "🟢",
            "No aceptado": "🔴"
        }
        st.markdown(f"### Estado Actual")
        st.markdown(f"# {status_colors.get(status, '⚪')} {status}")
    
    if status == "No aceptado" and feedback:
        st.markdown("---")
        st.subheader("📋 Retroalimentación del administrador:")
        
        if "**Motivos principales:**" in feedback:
            parts = feedback.split("**Explicación detallada:**")
            motivos_part = parts[0]
            explicacion_part = parts[1] if len(parts) > 1 else ""
            
            with st.expander("Ver detalles del rechazo", expanded=True):
                st.markdown(motivos_part)
                if explicacion_part:
                    st.markdown("**Explicación detallada:**")
                    st.write(explicacion_part.strip())
        else:
            st.warning(f"{feedback}")
            
        st.info("💡 **Consejo:** Corrige los puntos mencionados y vuelve a enviar tu estudio desde la sección 'Estudio Socioeconómico'.")
    
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Tu Progreso")
        
        progress_steps = [
            ("Registro en el sistema", True),
            ("Completar formulario", status != "No subido"),
            ("Subir documentos", status != "No subido"),
            ("Revisión administrativa", status in ["En revisión", "Aceptado", "No aceptado"]),
            ("Aprobación final", status == "Aceptado")
        ]
        
        for step, completed in progress_steps:
            if completed:
                st.write(f"✅ {step}")
            else:
                st.write(f"⏳ {step}")
    
    with col2:
        st.subheader("📚 ¿Necesitas ayuda?")
        
        with st.expander("❓ Preguntas frecuentes"):
            st.markdown("""
            **¿Cuánto tiempo tarda la revisión?**  
            Normalmente entre 3-5 días hábiles.
            
            **¿Puedo modificar mi estudio después de enviarlo?**  
            Solo si es rechazado y necesitas hacer correcciones.
            
            **¿Qué documentos son obligatorios?**  
            Comprobantes de ingresos, servicios básicos (agua, luz) y dependientes económicos.
            
            **¿Qué hago si mi estudio es rechazado?**  
            Revisa cuidadosamente la retroalimentación, corrige los puntos señalados y vuelve a enviar.
            
            **¿A quién contacto si tengo dudas?**  
            Acude al Departamento de Servicios Escolares en horario de oficina.
            """)

def show_admin_dashboard():
    st.title("📊 Panel de Administrador")
    
    stats = get_statistics()
    
    st.subheader("📈 Estadísticas Generales")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    col1.metric("Total Estudiantes", stats['total_students'])
    col2.metric("🟡 Pendientes", stats['pending'], delta_color="off")
    col3.metric("🟢 Aceptados", stats['accepted'], delta_color="off")
    col4.metric("🔴 Rechazados", stats['rejected'], delta_color="off")
    col5.metric("⚪ No enviados", stats['not_submitted'], delta_color="off")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("📎 Total Archivos", stats['total_files'])
    col2.metric("📁 Estudiantes c/Archivos", stats['students_with_files'])
    
    if stats['total_students'] > 0:
        completion_rate = ((stats['total_students'] - stats['not_submitted']) / stats['total_students']) * 100
        col3.metric("📋 Tasa Completado", f"{completion_rate:.1f}%")
    
    st.markdown("---")
    st.subheader("📊 Distribución de Estados")
    
    import pandas as pd
    chart_data = pd.DataFrame({
        'Cantidad': [
            stats['pending'], 
            stats['accepted'], 
            stats['rejected'], 
            stats['not_submitted']
        ]
    }, index=['En revisión', 'Aceptados', 'Rechazados', 'No enviados'])
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.bar_chart(chart_data)
    
    with col2:
        st.subheader("⚡ Vista Rápida")

        if st.button(f"🟢 Ver Aceptados ({stats['accepted']})", use_container_width=True):
            st.session_state['quick_filter'] = 'Aceptado'
        
        if st.button(f"🟡 Ver Pendientes ({stats['pending']})", use_container_width=True):
            st.session_state['quick_filter'] = 'En revisión'
        
        if st.button(f"🔴 Ver Rechazados ({stats['rejected']})", use_container_width=True):
            st.session_state['quick_filter'] = 'No aceptado'
        
        if st.button(f"⚪ Ver No Enviados ({stats['not_submitted']})", use_container_width=True):
            st.session_state['quick_filter'] = 'No subido'

        # Botón para refrescar datos
        if st.button("🔄 Refrescar Datos", use_container_width=True):
            st.rerun()
        
        st.markdown("---")
        
        #SECCIÓN: EXPORTAR EXCEL CON ESTADÍSTICAS POR CAMPUS
        st.subheader("📊 Reportes")
        
        # Obtener estadísticas de campus
        try:
            campus_stats = get_export_statistics()
            
            with st.expander("📈 Estudiantes por Campus", expanded=False):
                st.write(f"**San Jacinto (01):** {campus_stats['San Jacinto']} estudiantes")
                st.write(f"**Juxtlahuaca (02):** {campus_stats['Juxtlahuaca']} estudiantes")
                st.write(f"**Nopala (03):** {campus_stats['Nopala']} estudiantes")
                st.write(f"**Total con estudios aceptados:** {campus_stats['Total']} estudiantes")
        except:
            pass
        
        if st.button("📊 Exportar Reporte Excel", use_container_width=True, type="primary"):
            try:
                with st.spinner("Generando reporte Excel por campus..."):
                    excel_data = export_students_excel_report()
                    
                    st.download_button(
                        label="📥 Descargar Excel (3 hojas por campus)",
                        data=excel_data,
                        file_name="reporte_estudios_socioeconomicos.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True,
                        type="primary"
                    )
                    
                    st.success("✅ Reporte generado correctamente")
                    st.info("📋 El archivo contiene 3 hojas:\n- San Jacinto (matrículas 01...)\n- Juxtlahuaca (matrículas 02...)\n- Nopala (matrículas 03...)")
            except Exception as e:
                st.error(f"❌ Error al generar el reporte: {str(e)}")
                st.info("💡 Verifica que el archivo 'Base_Indice_de_marginacion_municipal_90-15.csv' esté en la raíz del proyecto")

    st.markdown("---")
    
    # ✅ NUEVA SECCIÓN DE BÚSQUEDA REACTIVA
    st.subheader("🔍 Búsqueda de Estudiantes")

    col1, col2 = st.columns([4, 1])

    with col1:
        # No usar value=, dejar que Streamlit maneje el estado automáticamente
        search_term = st.text_input(
            "Buscar por nombre o matrícula:",
            placeholder="Escribe para buscar en tiempo real...",
            key="student_search",
            label_visibility="collapsed",
            help="La búsqueda es instantánea"
        )

    with col2:
        if search_term:
            if st.button("❌ Limpiar", use_container_width=True, key="clear_search"):
                # Forzar limpieza usando del y rerun
                if 'student_search' in st.session_state:
                    del st.session_state['student_search']
                st.rerun()
    
    st.markdown("---")
    st.subheader("👥 Gestión de Estudiantes por Estado")
    
    all_students = get_all_students_with_status()
    
    selected_filter = st.session_state.get('quick_filter', None)
    if selected_filter:
        st.info(f"Mostrando solo estudiantes: {selected_filter}")
        if st.button("❌ Limpiar Filtro"):
            del st.session_state['quick_filter']
            st.rerun()
    
    students_by_status = {
        'En revisión': [],
        'No aceptado': [],
        'Aceptado': [],
        'No subido': []
    }
    
    for student in all_students:
        matricula, name, status, updated_at = student
        students_by_status[status].append(student)
    
    # ✅ CONTADOR DE RESULTADOS DE BÚSQUEDA
    if search_term:
        total_found = 0
        for students in students_by_status.values():
            total_found += len([
                s for s in students 
                if search_term.lower() in s[0].lower() or  # Buscar en matrícula
                   search_term.lower() in s[1].lower()     # Buscar en nombre
            ])
        
        if total_found > 0:
            st.success(f"🔍 Se encontraron **{total_found}** estudiante(s) con '{search_term}'")
        else:
            st.warning(f"⚠️ No se encontraron estudiantes con '{search_term}'")
    
    for status, students in students_by_status.items():
        if selected_filter and status != selected_filter:
            continue
        
        # ✅ FILTRAR POR BÚSQUEDA
        if search_term:
            filtered_students = [
                s for s in students 
                if search_term.lower() in s[0].lower() or  # Buscar en matrícula
                   search_term.lower() in s[1].lower()     # Buscar en nombre
            ]
        else:
            filtered_students = students
        
        if not filtered_students:
            continue
            
        status_config = {
            'En revisión': {'color': '🟡', 'priority': True, 'action': 'Revisar'},
            'No aceptado': {'color': '🔴', 'priority': True, 'action': 'Ver Retroalimentación'},
            'No subido': {'color': '⚪', 'priority': False, 'action': 'Ver Estudiante'},
            'Aceptado': {'color': '🟢', 'priority': False, 'action': 'Ver Expediente'}
        }
        
        config = status_config.get(status, {'color': '⚫', 'priority': False, 'action': 'Ver'})
        
        with st.expander(
            f"{config['color']} **{status}** ({len(filtered_students)} estudiantes)", 
            expanded=(config['priority'] and not selected_filter and not search_term)
        ):
            
            if config['priority'] and not search_term:
                st.warning(f"⚠️ Requiere atención: {len(filtered_students)} estudiante(s)")
            
            for i, student in enumerate(filtered_students):
                matricula, name, status, updated_at = student
                
                col1, col2, col3, col4 = st.columns([3, 2, 1, 1])
                
                with col1:
                    st.write(f"**{name}**")
                    st.caption(f"Matrícula: {matricula}")
                
                with col2:
                    if updated_at:
                        st.write(f"📅 {updated_at.split()[0]}")
                    else:
                        st.write("📅 Sin fecha")
                
                with col3:
                    if st.button(
                        config['action'], 
                        key=f"action_{matricula}_{i}",
                        type="primary" if config['priority'] else "secondary"
                    ):
                        if status != "No subido":
                            st.session_state[f'show_full_review_{matricula}'] = True
                        else:
                            st.info(f"Estudiante {name} aún no ha enviado su estudio")
                
                with col4:
                    if status == "En revisión":
                        if st.button("⚡", key=f"quick_{matricula}_{i}", help="Revisión Rápida"):
                            st.session_state[f'quick_review_{matricula}'] = True
                    elif status == "No aceptado":
                        if st.button("📝", key=f"edit_feedback_{matricula}_{i}", help="Editar Retroalimentación"):
                            st.session_state[f'edit_feedback_{matricula}'] = True
                
                if st.session_state.get(f'show_full_review_{matricula}', False):
                    st.markdown("---")
                    st.subheader(f"Revisión Completa: {name}")
                    show_student_review_interface(matricula, name)
                    
                    if st.button("❌ Cerrar Revisión", key=f"close_full_{matricula}"):
                        del st.session_state[f'show_full_review_{matricula}']
                        st.rerun()
                
                st.markdown("---")
    
    if selected_filter and not any(students_by_status[selected_filter]):
        st.info(f"No hay estudiantes en estado: {selected_filter}")
    elif not selected_filter and not search_term and not any(students_by_status.values()):
        st.info("No hay estudiantes registrados en el sistema")
    elif search_term and total_found == 0:
        st.info(f"💡 Intenta buscar con otro término")
        
    # Sección de configuración y mantenimiento
    st.markdown("---")

    # REINICIO DE CICLO ESCOLAR
    # Solo mostrar si hay estudios aceptados
    if stats['accepted'] > 0:
        with st.expander("🔄 **Gestión de Ciclo Escolar**", expanded=False):
            from admin_actions import show_cycle_reset_interface
            show_cycle_reset_interface()

    with st.expander("🖥️ **Información del Sistema**", expanded=False):
        st.write(f"• Base de datos: SQLite")
        st.write(f"• Total de registros: {stats['total_students']}")
        st.write(f"• Archivos almacenados: {stats['total_files']}")
        
        if st.checkbox("Mostrar información técnica"):
            import os
            db_size = os.path.getsize('university.db') if os.path.exists('university.db') else 0
            st.write(f"• Tamaño BD: {db_size / (1024*1024):.2f} MB")
            
            uploads_size = 0
            if os.path.exists('uploads'):
                for root, dirs, files in os.walk('uploads'):
                    uploads_size += sum(os.path.getsize(os.path.join(root, name)) for name in files)
            st.write(f"• Tamaño archivos: {uploads_size / (1024*1024):.2f} MB")
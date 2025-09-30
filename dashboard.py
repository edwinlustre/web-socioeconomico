# dashboard_admin.py - Dashboard completo del administrador
import streamlit as st
from database import get_student_status, get_all_students_with_status, get_student_files, get_study_data  
from admin_actions import get_statistics, show_student_review_interface, export_students_report

def show_student_dashboard():
    st.title(f"Bienvenido, {st.session_state.get('full_name', 'Estudiante')}")
    
    matricula = st.session_state['matricula']
    status, feedback = get_student_status(matricula)
    
    # Mostrar estado con colores
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if status == "No subido":
            st.info("📋 Aún no has subido tu estudio socioeconómico.")
            st.markdown("👉 **Siguiente paso:** Ve a la sección 'Estudio Socioeconómico' para completarlo.")
        
        elif status == "En revisión":
            st.warning("⏳ Tu estudio está en revisión por el personal administrativo.")
            st.markdown("⏰ **Estado:** Pendiente de aprobación - tiempo estimado: 3-5 días hábiles")
        
        elif status == "Aceptado":
            st.success("✅ ¡Felicidades! Tu estudio socioeconómico ha sido aceptado.")
            st.markdown("🎉 **Estado:** Aprobado correctamente")
            st.info("📄 Tu expediente está completo. No necesitas realizar acciones adicionales hasta el próximo período de actualización.")
        
        elif status == "No aceptado":
            st.error("❌ Tu estudio fue rechazado.")
            st.markdown("📝 **Siguiente paso:** Revisa la retroalimentación y vuelve a subirlo.")
    
    with col2:
        # Indicador visual del estado
        status_colors = {
            "No subido": "🔴",
            "En revisión": "🟡", 
            "Aceptado": "🟢",
            "No aceptado": "🔴"
        }
        st.markdown(f"### Estado Actual")
        st.markdown(f"# {status_colors.get(status, '⚪')} {status}")
    
    # Mostrar retroalimentación si existe
    if status == "No aceptado" and feedback:
        st.markdown("---")
        st.subheader("📋 Retroalimentación del administrador:")
        
        # Parsear feedback si contiene motivos estructurados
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
    
    # Sección de progreso y ayuda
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
    
    # Obtener estadísticas actualizadas
    stats = get_statistics()
    
    # Métricas principales
    st.subheader("📈 Estadísticas Generales")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    col1.metric("Total Estudiantes", stats['total_students'])
    col2.metric("🟡 Pendientes", stats['pending'], delta_color="off")
    col3.metric("🟢 Aceptados", stats['accepted'], delta_color="off")
    col4.metric("🔴 Rechazados", stats['rejected'], delta_color="off")
    col5.metric("⚪ No enviados", stats['not_submitted'], delta_color="off")
    
    # Métricas adicionales
    col1, col2, col3 = st.columns(3)
    col1.metric("📎 Total Archivos", stats['total_files'])
    col2.metric("📁 Estudiantes c/Archivos", stats['students_with_files'])
    
    if stats['total_students'] > 0:
        completion_rate = ((stats['total_students'] - stats['not_submitted']) / stats['total_students']) * 100
        col3.metric("📋 Tasa Completado", f"{completion_rate:.1f}%")
    
    # Gráfico de distribución
    st.markdown("---")
    st.subheader("📊 Distribución de Estados")
    
    # Crear gráfico simple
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
        
        # Botones para filtrado rápido
        if st.button(f"🟡 Ver Pendientes ({stats['pending']})", use_container_width=True):
            st.session_state['quick_filter'] = 'En revisión'
        
        if st.button(f"🔴 Ver Rechazados ({stats['rejected']})", use_container_width=True):
            st.session_state['quick_filter'] = 'No aceptado'
        
        if st.button(f"⚪ Ver No Enviados ({stats['not_submitted']})", use_container_width=True):
            st.session_state['quick_filter'] = 'No subido'
        
        if st.button("📊 Exportar Reporte", use_container_width=True):
            csv_data = export_students_report()
            st.download_button(
                label="📥 Descargar CSV",
                data=csv_data,
                file_name="reporte_estudiantes.csv",
                mime="text/csv",
                use_container_width=True
            )

    # SECCIÓN PRINCIPAL: LISTAS DE ESTUDIANTES POR CATEGORÍA
    st.markdown("---")
    st.subheader("👥 Gestión de Estudiantes por Estado")
    
    # Obtener todos los estudiantes
    all_students = get_all_students_with_status()
    
    # Filtro rápido si se seleccionó
    selected_filter = st.session_state.get('quick_filter', None)
    if selected_filter:
        st.info(f"Mostrando solo estudiantes: {selected_filter}")
        if st.button("❌ Limpiar Filtro"):
            del st.session_state['quick_filter']
            st.rerun()
    
    # Organizar estudiantes por estado
    students_by_status = {
        'En revisión': [],
        'No aceptado': [],
        'Aceptado': [],
        'No subido': []
    }
    
    for student in all_students:
        matricula, name, status, updated_at = student
        students_by_status[status].append(student)
    
    # Mostrar cada categoría
    for status, students in students_by_status.items():
        if selected_filter and status != selected_filter:
            continue
            
        if not students:
            continue
            
        # Color y emoji por estado
        status_config = {
            'En revisión': {'color': '🟡', 'priority': True, 'action': 'Revisar'},
            'No aceptado': {'color': '🔴', 'priority': True, 'action': 'Ver Retroalimentación'},
            'No subido': {'color': '⚪', 'priority': False, 'action': 'Ver Estudiante'},
            'Aceptado': {'color': '🟢', 'priority': False, 'action': 'Ver Expediente'}
        }
        
        config = status_config.get(status, {'color': '⚫', 'priority': False, 'action': 'Ver'})
        
        with st.expander(
            f"{config['color']} **{status}** ({len(students)} estudiantes)", 
            expanded=(config['priority'] and not selected_filter)
        ):
            
            if config['priority']:
                st.warning(f"⚠️ Requiere atención: {len(students)} estudiante(s)")
            
            # Crear tabla con acciones
            for i, student in enumerate(students):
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
                    # Botón de acción principal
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
                    # Acciones rápidas
                    if status == "En revisión":
                        if st.button("⚡", key=f"quick_{matricula}_{i}", help="Revisión Rápida"):
                            st.session_state[f'quick_review_{matricula}'] = True
                    elif status == "No aceptado":
                        if st.button("📝", key=f"edit_feedback_{matricula}_{i}", help="Editar Retroalimentación"):
                            st.session_state[f'edit_feedback_{matricula}'] = True
                
                # Mostrar interfaz de revisión completa
                if st.session_state.get(f'show_full_review_{matricula}', False):
                    st.markdown("---")
                    st.subheader(f"Revisión Completa: {name}")
                    show_student_review_interface(matricula, name)
                    
                    if st.button("❌ Cerrar Revisión", key=f"close_full_{matricula}"):
                        del st.session_state[f'show_full_review_{matricula}']
                        st.rerun()
                
                # Revisión rápida para pendientes
                if st.session_state.get(f'quick_review_{matricula}', False):
                    st.markdown("---")
                    st.write(f"### ⚡ Revisión Rápida: {name}")
                    
                    # Mostrar info básica
                    study_basic = get_study_data(matricula)
                    if study_basic:
                        col1, col2, col3 = st.columns(3)
                        col1.write(f"**Carrera:** {study_basic[13]}")
                        col2.write(f"**Semestre:** {study_basic[14]}")
                        col3.write(f"**Beca:** {study_basic[6]}")
                        
                        files_count = len(get_student_files(matricula))
                        st.write(f"**Archivos adjuntos:** {files_count}")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("✅ Aceptar", key=f"quick_accept_{matricula}", type="primary"):
                            if update_study_status(matricula, "Aceptado", "Estudio aprobado en revisión rápida"):
                                st.success("Estudio aceptado")
                                del st.session_state[f'quick_review_{matricula}']
                                st.rerun()
                    
                    with col2:
                        if st.button("❌ Rechazar", key=f"quick_reject_{matricula}"):
                            st.session_state[f'quick_reject_feedback_{matricula}'] = True
                    
                    with col3:
                        if st.button("👁️ Revisión Completa", key=f"to_full_{matricula}"):
                            del st.session_state[f'quick_review_{matricula}']
                            st.session_state[f'show_full_review_{matricula}'] = True
                            st.rerun()
                    
                    # Feedback rápido para rechazo
                    if st.session_state.get(f'quick_reject_feedback_{matricula}', False):
                        with st.form(f"quick_feedback_{matricula}"):
                            feedback = st.text_area("Motivo del rechazo:", placeholder="Documentos incompletos, información inconsistente, etc.")
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                if st.form_submit_button("Confirmar Rechazo"):
                                    if feedback.strip():
                                        if update_study_status(matricula, "No aceptado", feedback):
                                            st.success("Estudio rechazado")
                                            del st.session_state[f'quick_review_{matricula}']
                                            del st.session_state[f'quick_reject_feedback_{matricula}']
                                            st.rerun()
                            with col2:
                                if st.form_submit_button("Cancelar"):
                                    del st.session_state[f'quick_reject_feedback_{matricula}']
                                    st.rerun()
                    
                    if st.button("❌ Cerrar", key=f"close_quick_{matricula}"):
                        del st.session_state[f'quick_review_{matricula}']
                        st.rerun()
                
                st.markdown("---")
    
    # Si no hay estudiantes que mostrar
    if selected_filter and not any(students_by_status[selected_filter]):
        st.info(f"No hay estudiantes en estado: {selected_filter}")
    elif not selected_filter and not any(students_by_status.values()):
        st.info("No hay estudiantes registrados en el sistema")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.bar_chart(chart_data)
    
    with col2:
        st.subheader("⚡ Acciones Rápidas")
        
        # Botón para exportar reporte
        if st.button("📊 Exportar Reporte CSV", use_container_width=True):
            csv_data = export_students_report()
            st.download_button(
                label="📥 Descargar CSV",
                data=csv_data,
                file_name="reporte_estudiantes.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        # Botón para refrescar datos
        if st.button("🔄 Refrescar Datos", use_container_width=True):
            st.rerun()
            
        # Información de prioridades
        if stats['pending'] > 0:
            st.info(f"📋 Hay {stats['pending']} estudios pendientes de revisión")
    
    # Lista de estudiantes para gestionar
    st.markdown("---")
    st.subheader("👥 Gestión de Estudiantes")
    
    # Controles de filtros
    col1, col2, col3 = st.columns(3)
    
    with col1:
        filter_status = st.selectbox(
            "Filtrar por estado:", 
            ["Todos", "En revisión", "Aceptado", "No aceptado", "No subido"],
            index=1 if stats['pending'] > 0 else 0  # Default a "En revisión" si hay pendientes
        )
    
    with col2:
        search_term = st.text_input("🔍 Buscar por nombre o matrícula:")
    
    with col3:
        sort_by = st.selectbox("Ordenar por:", ["Nombre", "Matrícula", "Estado", "Fecha"])
    
    # Obtener estudiantes
    students = get_all_students_with_status()
    
    # Aplicar filtros
    if filter_status != "Todos":
        students = [s for s in students if s[2] == filter_status]
    
    if search_term:
        students = [s for s in students if 
                   search_term.lower() in s[1].lower() or  # nombre
                   search_term.lower() in s[0].lower()]    # matrícula
    
    # Ordenar estudiantes
    if sort_by == "Estado":
        # Priorizar pendientes de revisión
        priority_order = {"En revisión": 0, "No aceptado": 1, "No subido": 2, "Aceptado": 3}
        students.sort(key=lambda x: (priority_order.get(x[2], 4), x[1]))
    elif sort_by == "Matrícula":
        students.sort(key=lambda x: x[0])
    elif sort_by == "Fecha":
        students.sort(key=lambda x: x[3] or "0000-00-00", reverse=True)
    else:  # Nombre
        students.sort(key=lambda x: x[1])
    
    # Mostrar estudiantes
    if students:
        st.write(f"📋 Mostrando {len(students)} estudiante(s)")
        
        # Tabla resumen para vista rápida
        if len(students) > 10:
            with st.expander(f"📊 Vista rápida de todos los estudiantes ({len(students)})", expanded=False):
                student_df = pd.DataFrame(students, columns=['Matrícula', 'Nombre', 'Estado', 'Última Actualización'])
                st.dataframe(student_df, use_container_width=True)
        
        # Cards individuales para revisión detallada
        for i, student in enumerate(students):
            matricula, name, status, updated_at = student
            
            # Color de fondo según estado
            status_colors = {
                "En revisión": "🟡",
                "Aceptado": "🟢", 
                "No aceptado": "🔴",
                "No subido": "⚪"
            }
            
            # Priorizar estudiantes pendientes
            is_priority = status == "En revisión"
            
            with st.expander(
                f"{status_colors.get(status, '⚪')} **{name}** ({matricula}) - {status}" + (" 🔥 PRIORITARIO" if is_priority else ""),
                expanded=(i < 2 and is_priority)  # Auto-expandir primeros 2 pendientes
            ):
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    if updated_at:
                        st.write(f"📅 Última actualización: {updated_at}")
                    
                    # Estado y acciones rápidas
                    if status == "En revisión":
                        st.write("⚠️ **Requiere revisión inmediata**")
                    elif status == "No aceptado":
                        st.write("🔄 Esperando correcciones del estudiante")
                    elif status == "Aceptado":
                        st.write("✅ Expediente completo")
                    else:
                        st.write("📝 Esperando que el estudiante envíe su estudio")
                
                with col2:
                    # Botón para revisión completa
                    if st.button(
                        "👁️ Revisar Completo" if status != "No subido" else "👁️ Ver Estudiante", 
                        key=f"review_{matricula}",
                        use_container_width=True
                    ):
                        st.session_state[f'show_review_{matricula}'] = True
                        st.rerun()
                
                with col3:
                    # Acciones rápidas según estado
                    if status == "En revisión":
                        if st.button("⚡ Revisión Rápida", key=f"quick_{matricula}", use_container_width=True):
                            st.session_state[f'quick_review_{matricula}'] = True
                    elif status == "Aceptado":
                        if st.button("📄 Ver Resumen", key=f"summary_{matricula}", use_container_width=True):
                            st.info("Estudio ya aprobado - sin acciones pendientes")
                
                # Mostrar interfaz de revisión completa si se solicitó
                if st.session_state.get(f'show_review_{matricula}', False):
                    st.markdown("---")
                    
                    if status != "No subido":
                        show_student_review_interface(matricula, name)
                    else:
                        st.warning("Este estudiante aún no ha enviado su estudio socioeconómico.")
                    
                    if st.button("❌ Cerrar Revisión", key=f"close_{matricula}"):
                        st.session_state[f'show_review_{matricula}'] = False
                        st.rerun()
                
                # Revisión rápida (solo para pendientes)
                if st.session_state.get(f'quick_review_{matricula}', False) and status == "En revisión":
                    st.markdown("---")
                    st.write("### ⚡ Revisión Rápida")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("✅ Aceptar Rápido", key=f"quick_accept_{matricula}", type="primary"):
                            from admin_actions import update_study_status
                            if update_study_status(matricula, "Aceptado", "Estudio aprobado en revisión rápida"):
                                st.success("Estudio aceptado")
                                del st.session_state[f'quick_review_{matricula}']
                                st.rerun()
                    
                    with col2:
                        if st.button("❌ Necesita Revisión Completa", key=f"full_review_{matricula}"):
                            del st.session_state[f'quick_review_{matricula}']
                            st.session_state[f'show_review_{matricula}'] = True
                            st.rerun()
    
    else:
        st.info("No se encontraron estudiantes con los criterios seleccionados.")
        
        # Sugerencias si no hay resultados
        if filter_status != "Todos" or search_term:
            st.write("💡 **Sugerencias:**")
            st.write("• Prueba cambiar el filtro de estado")
            st.write("• Verifica la ortografía en la búsqueda")
            st.write("• Usa 'Todos' para ver todos los estudiantes")
    
    # Sección de configuración y mantenimiento
    st.markdown("---")
    with st.expander("⚙️ Configuración y Mantenimiento del Sistema"):
        st.write("**Herramientas administrativas:**")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🗑️ Limpiar archivos antiguos"):
                # Función para limpiar archivos de más de 30 días
                st.info("🔧 Función en desarrollo - limpiará archivos antiguos")
        
        with col2:
            if st.button("📊 Generar estadísticas avanzadas"):
                st.info("🔧 Función en desarrollo - estadísticas detalladas")
        
        with col3:
            if st.button("💾 Respaldar base de datos"):
                st.info("🔧 Función en desarrollo - respaldo automático")
        
        st.markdown("---")
        st.write("**Información del sistema:**")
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
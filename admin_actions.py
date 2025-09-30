# admin_actions.py
import streamlit as st
import zipfile
import os
import json
from database import (
    get_study_data, 
    update_study_status, 
    get_student_files,
    connect_db
)

def safe_numeric_display(value, default=0, format_type="currency"):
    """Convierte de forma segura valores a números para mostrar."""
    if value is None or value == "":
        return default
    
    try:
        if isinstance(value, str):
            # Limpiar string de caracteres no numéricos (excepto punto y coma)
            cleaned = ''.join(c for c in value if c.isdigit() or c in '.,')
            if not cleaned or cleaned in '.,':
                return default
            # Reemplazar coma por punto si es necesario
            cleaned = cleaned.replace(',', '.')
            numeric_value = float(cleaned)
        else:
            numeric_value = float(value)
            
        if format_type == "currency":
            return f"${numeric_value:,.2f}"
        elif format_type == "number":
            return f"{numeric_value:,.0f}"
        else:
            return numeric_value
            
    except (ValueError, TypeError):
        if format_type == "currency":
            return f"${default:,.2f}"
        elif format_type == "number":
            return f"{default:,.0f}"
        else:
            return default

def safe_text_display(value, default="No especificado"):
    """Convierte de forma segura valores a texto para mostrar."""
    if value is None or str(value).strip() == "":
        return default
    return str(value)

def safe_json_display(value, default_list=None):
    """Convierte de forma segura JSON a lista para mostrar."""
    if default_list is None:
        default_list = []
    
    if not value:
        return default_list
    
    try:
        if isinstance(value, str):
            return json.loads(value)
        elif isinstance(value, list):
            return value
        else:
            return default_list
    except (json.JSONDecodeError, TypeError):
        return default_list

def show_student_review_interface(matricula, name):
    """Interface completa para revisar un estudiante."""
    st.subheader(f"Revisión del Estudio: {name} ({matricula})")
    
    # Obtener datos del estudio
    study_data = get_study_data(matricula)
    
    if not study_data:
        st.warning("Este estudiante no ha subido su estudio socioeconómico.")
        return
    
    # Estado actual
    current_status = study_data[2]  # status es la columna 2
    
    # Indicador visual del estado
    if current_status == "En revisión":
        st.warning(f"⏳ Estado actual: **{current_status}**")
    elif current_status == "Aceptado":
        st.success(f"✅ Estado actual: **{current_status}**")
    elif current_status == "No aceptado":
        st.error(f"❌ Estado actual: **{current_status}**")
    else:
        st.info(f"Estado actual: **{current_status}**")
    
    # Crear tabs para organizar la información
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Resumen", 
        "👤 Datos Personales", 
        "💰 Información Económica", 
        "🏠 Información Familiar",
        "📎 Archivos Adjuntos"
    ])
    
    with tab1:
        st.write("### Resumen Ejecutivo")
        
        # Información clave en cards
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Solicita Beca", safe_text_display(study_data[6]))
            st.metric("Edad", f"{safe_text_display(study_data[10], '0')} años")
            st.metric("Semestre", f"{safe_text_display(study_data[14], '1')}°")
            
        with col2:
            gastos = safe_numeric_display(study_data[26], 0, "number")  # gastos_manutencion
            st.metric("Gastos Manutención", safe_numeric_display(study_data[26]))
            
            ingreso_familiar = safe_numeric_display(study_data[107])  # ingreso_total_mensual
            st.metric("Ingreso Familiar", safe_numeric_display(study_data[107]))
            
            # Calcular ratio de forma segura
            try:
                gastos_num = safe_numeric_display(study_data[26], 0, "raw")
                ingreso_num = safe_numeric_display(study_data[107], 0, "raw")
                if isinstance(gastos_num, (int, float)) and isinstance(ingreso_num, (int, float)) and ingreso_num > 0:
                    ratio = (gastos_num / ingreso_num) * 100
                    st.metric("% Gastos/Ingresos", f"{ratio:.1f}%")
                else:
                    st.metric("% Gastos/Ingresos", "N/A")
            except:
                st.metric("% Gastos/Ingresos", "N/A")
            
        with col3:
            dependientes = safe_text_display(study_data[106], "0")  # total_dependientes_ingreso
            st.metric("Dependientes del Ingreso", dependientes)
            
            # Verificar automóvil de forma segura
            tiene_auto = safe_text_display(study_data[131], "No")  # tiene_automovil
            if tiene_auto.lower() == "sí":
                st.write("🚗 Cuenta con automóvil")
            else:
                st.write("🚌 No cuenta con automóvil")
                
            # Verificar casa de forma segura
            casa_tipo = safe_text_display(study_data[118], "No especificado")  # casa_familiar_es
            if casa_tipo.lower() == "propia":
                st.write("🏠 Casa propia")
            else:
                st.write(f"🏘️ Casa {casa_tipo.lower()}")

    with tab2:
        st.write("### Datos del Solicitante")
        
        col1, col2 = st.columns(2)
        with col1:
            # Construir nombre completo de forma segura
            nombres = safe_text_display(study_data[9], "")  # nombres
            ap_paterno = safe_text_display(study_data[7], "")  # apellido_paterno
            ap_materno = safe_text_display(study_data[8], "")  # apellido_materno
            nombre_completo = f"{nombres} {ap_paterno} {ap_materno}".strip()
            
            st.write(f"**Nombre completo:** {nombre_completo}")
            st.write(f"**Edad:** {safe_text_display(study_data[10])} años")
            st.write(f"**Sexo:** {safe_text_display(study_data[11])}")
            st.write(f"**Estado Civil:** {safe_text_display(study_data[12])}")
            st.write(f"**Carrera:** {safe_text_display(study_data[13])}")
            st.write(f"**Semestre:** {safe_text_display(study_data[14])}°")
            st.write(f"**Grupo:** {safe_text_display(study_data[15])}")
            
        with col2:
            st.write(f"**Teléfono:** {safe_text_display(study_data[16])}")
            st.write(f"**Otro idioma:** {safe_text_display(study_data[17])}")
            
            if safe_text_display(study_data[18]) == "Sí":
                st.write("**Domicilio durante estudios:**")
                calle = safe_text_display(study_data[19], "")
                num = safe_text_display(study_data[20], "")
                colonia = safe_text_display(study_data[21], "")
                municipio = safe_text_display(study_data[22], "")
                estado = safe_text_display(study_data[23], "")
                
                if calle or num:
                    st.write(f"{calle} #{num}")
                if colonia or municipio:
                    st.write(f"{colonia}, {municipio}")
                if estado:
                    st.write(f"{estado}")
                
                propietario = safe_text_display(study_data[24], "")
                parentesco = safe_text_display(study_data[25], "")
                if propietario:
                    st.write(f"**Propietario:** {propietario}")
                if parentesco:
                    st.write(f"**Parentesco:** {parentesco}")

    with tab3:
        st.write("### Información Económica")
        
        # Gastos del solicitante
        col1, col2 = st.columns(2)
        with col1:
            st.write("**Gastos del Solicitante:**")
            st.metric("Manutención mensual", safe_numeric_display(study_data[26]))
            
            causa_medicos = safe_text_display(study_data[27], "")
            if causa_medicos:
                st.write(f"**Gastos médicos por:** {causa_medicos}")
                st.metric("Monto médicos", safe_numeric_display(study_data[28]))
            
            renta_mensual = safe_numeric_display(study_data[31], 0, "raw")
            if renta_mensual > 0:
                st.metric("Pago de renta", safe_numeric_display(study_data[31]))
                personas_renta = safe_text_display(study_data[30], "0")
                if personas_renta != "0":
                    st.write(f"Comparte renta con {personas_renta} personas")
                    
        with col2:
            st.write("**Situación Laboral:**")
            empleado = safe_text_display(study_data[42], "No")
            if empleado.lower() == "sí":
                st.write("✅ Empleado actualmente")
                centro_trabajo = safe_text_display(study_data[43], "")
                if centro_trabajo:
                    st.write(f"**Lugar:** {centro_trabajo}")
                ingreso_empleo = safe_numeric_display(study_data[44], 0, "raw")
                if ingreso_empleo > 0:
                    st.metric("Ingreso del empleo", safe_numeric_display(study_data[44]))
            else:
                st.write("❌ No empleado actualmente")
                
            jefe_familia = safe_text_display(study_data[46], "No")
            if jefe_familia.lower() == "sí":
                st.write("👨‍👩‍👧‍👦 Es jefe de familia")
                dependientes_ud = safe_text_display(study_data[47], "0")
                if dependientes_ud != "0":
                    st.write(f"**Dependientes:** {dependientes_ud} personas")
        
        # Ingresos familiares
        st.write("### Ingresos Familiares")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            ingreso_padre = safe_numeric_display(study_data[96], 0, "raw")
            if ingreso_padre > 0:
                st.metric("Ingreso Padre", safe_numeric_display(study_data[96]))
                
            ingreso_madre = safe_numeric_display(study_data[97], 0, "raw")
            if ingreso_madre > 0:
                st.metric("Ingreso Madre", safe_numeric_display(study_data[97]))
                
        with col2:
            apoyo_gov = safe_text_display(study_data[100], "No")
            if apoyo_gov.lower() == "sí":
                st.write("🏛️ **Recibe apoyo gubernamental**")
                
                tipos_apoyo = safe_json_display(study_data[101])
                if tipos_apoyo:
                    st.write(f"Tipos: {', '.join(tipos_apoyo)}")
                        
                monto_apoyo = safe_numeric_display(study_data[103], 0, "raw")
                if monto_apoyo > 0:
                    st.metric("Monto apoyo", safe_numeric_display(study_data[103]))
                    
        with col3:
            ingreso_total = safe_numeric_display(study_data[107], 0, "raw")
            if ingreso_total > 0:
                st.metric("INGRESO TOTAL FAMILIAR", safe_numeric_display(study_data[107]))
                
            dependientes = safe_text_display(study_data[106], "1")
            st.write(f"**Total dependientes:** {dependientes} personas")

    with tab4:
        st.write("### Información del Hogar")
        
        col1, col2 = st.columns(2)
        with col1:
            st.write("**Vivienda:**")
            st.write(f"**Tipo:** {safe_text_display(study_data[119])}")  # tipo_vivienda
            st.write(f"**Propiedad:** {safe_text_display(study_data[118])}")  # casa_familiar_es
            st.write(f"**Material paredes:** {safe_text_display(study_data[120])}")  # mat_paredes
            st.write(f"**Material piso:** {safe_text_display(study_data[121])}")  # mat_piso
            st.write(f"**Material techo:** {safe_text_display(study_data[122])}")  # mat_techo
            
            cuartos = safe_text_display(study_data[127], "0")
            banios_comp = safe_text_display(study_data[128], "0")
            banios_medios = safe_text_display(study_data[129], "0")
            st.write(f"**Cuartos:** {cuartos}")
            st.write(f"**Baños completos:** {banios_comp}")
            st.write(f"**Medios baños:** {banios_medios}")
            
        with col2:
            st.write("**Servicios y Equipamiento:**")
            
            # Servicios públicos
            servicios_pub = safe_json_display(study_data[123])
            if servicios_pub:
                st.write("**Servicios públicos:** " + ", ".join(servicios_pub))
            
            # Servicios de la vivienda
            servicios_viv = safe_json_display(study_data[124])
            if servicios_viv:
                st.write("**Servicios vivienda:** " + ", ".join(servicios_viv))
            
            # Electrodomésticos
            electros = safe_json_display(study_data[125])
            if electros:
                st.write("**Electrodomésticos:**")
                for electro in electros[:5]:  # Mostrar solo los primeros 5
                    st.write(f"• {electro}")
                if len(electros) > 5:
                    st.write(f"... y {len(electros) - 5} más")
            
            # Automóvil
            tiene_auto = safe_text_display(study_data[131], "No")
            if tiene_auto.lower() == "sí":
                marca = safe_text_display(study_data[132], "")
                modelo = safe_text_display(study_data[133], "")
                anio = safe_text_display(study_data[134], "")
                st.write("🚗 **Automóvil:**")
                st.write(f"{marca} {modelo} ({anio})")

    with tab5:
        st.write("### Archivos Adjuntos")
        files = get_student_files(matricula)
        
        if files:
            st.write(f"📁 Total de archivos: {len(files)}")
            
            # Crear tabla de archivos
            for file_info in files:
                file_id, _, file_name, file_type, file_path, uploaded_at = file_info
                
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                # Icono según tipo de archivo
                icon = get_file_icon(file_name)
                col1.write(f"{icon} **{file_name}**")
                col2.write(file_type.split('/')[1] if '/' in file_type else file_type)
                
                # Fecha formateada
                fecha = uploaded_at.split(' ')[0] if uploaded_at else "N/A"
                col3.write(f"📅 {fecha}")
                
                # Botón para descargar archivo individual
                if os.path.exists(file_path):
                    try:
                        with open(file_path, "rb") as file:
                            col4.download_button(
                                "⬇️",
                                file.read(),
                                file_name=file_name,
                                key=f"download_{file_id}",
                                help="Descargar archivo"
                            )
                    except Exception as e:
                        col4.write("❌ Error")
                else:
                    col4.write("❌ No encontrado")
            
            st.markdown("---")
            
            # Botón para descargar todos los archivos en ZIP
            if st.button("📦 Descargar todos los archivos (ZIP)", key=f"zip_{matricula}"):
                create_zip_download(matricula, name, files)
                
        else:
            st.warning("📭 No se han subido archivos para este estudiante.")
            st.info("El estudiante debe adjuntar los documentos requeridos para completar su solicitud.")
    
    # SECCIÓN DE ACCIONES DE REVISIÓN
    st.markdown("---")
    st.write("## 🔍 Acciones de Revisión")
    
    show_review_actions(matricula, name, current_status)

def create_zip_download(matricula, name, files):
    """Crea y ofrece descarga de un archivo ZIP con todos los documentos."""
    zip_path = f"temp_{matricula}.zip"
    
    try:
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for file_info in files:
                _, _, file_name, _, file_path, _ = file_info
                if os.path.exists(file_path):
                    zipf.write(file_path, file_name)
        
        # Ofrecer descarga del ZIP
        if os.path.exists(zip_path):
            with open(zip_path, "rb") as file:
                st.download_button(
                    label=f"⬇️ Descargar {name}_{matricula}_documentos.zip",
                    data=file.read(),
                    file_name=f"{name}_{matricula}_documentos.zip",
                    mime="application/zip",
                    key=f"zip_download_{matricula}",
                    help="Descarga todos los archivos del estudiante en un ZIP"
                )
            
            # Limpiar archivo temporal después de un momento
            try:
                os.remove(zip_path)
            except:
                pass  # Si no se puede eliminar, no es crítico
                
            st.success("✅ Archivo ZIP generado correctamente")
        
    except Exception as e:
        st.error(f"❌ Error al crear el archivo ZIP: {e}")

def show_review_actions(matricula, name, current_status):
    """Muestra las acciones de revisión para un estudiante."""
    
    # Mostrar estado actual con colores
    if current_status == "En revisión":
        st.info("Este estudio está listo para ser revisado. Puedes aceptarlo o rechazarlo.")
    elif current_status == "Aceptado":
        st.success("Este estudio ya fue aceptado previamente.")
    elif current_status == "No aceptado":
        st.error("Este estudio fue rechazado previamente.")
    else:
        st.warning(f"Estado no reconocido: {current_status}")
    
    # Solo mostrar acciones si el estudio está en revisión
    if current_status == "En revisión":
        st.write("**Decisión de Revisión:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("✅ ACEPTAR ESTUDIO", key=f"accept_{matricula}", type="primary", use_container_width=True):
                if update_study_status(matricula, "Aceptado", "Estudio socioeconómico aceptado correctamente. Cumple con todos los requisitos."):
                    st.success(f"✅ Estudio de {name} ACEPTADO")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ Error al actualizar el estado")
        
        with col2:
            if st.button("❌ RECHAZAR ESTUDIO", key=f"reject_{matricula}", use_container_width=True):
                st.session_state[f'show_feedback_{matricula}'] = True
                st.rerun()
        
        # Formulario de rechazo
        if st.session_state.get(f'show_feedback_{matricula}', False):
            st.markdown("---")
            st.write("### ✍️ Motivo del Rechazo")
            
            with st.form(f"feedback_form_{matricula}"):
                st.warning("⚠️ El estudiante verá este mensaje. Sé específico sobre qué debe corregir.")
                
                # Opciones predefinidas
                motivos_comunes = st.multiselect(
                    "Selecciona los motivos principales:",
                    [
                        "Documentos ilegibles o de mala calidad",
                        "Falta documentación requerida", 
                        "Información inconsistente entre formulario y documentos",
                        "Comprobantes de ingresos desactualizados (más de 3 meses)",
                        "Falta información de dependientes económicos",
                        "Datos incompletos en sección familiar",
                        "Croquis de localización unclear o faltante",
                        "Formulario incompleto - faltan campos obligatorios",
                        "Documentos no corresponden a la persona solicitante",
                        "Información económica no verificable"
                    ]
                )
                
                feedback_detallado = st.text_area(
                    "Explicación detallada (obligatorio):",
                    placeholder="Explica específicamente qué documentos faltan, qué información debe corregirse, o qué aspectos necesitan aclaración. Sé claro para que el estudiante sepa exactamente qué corregir.",
                    height=120,
                    help="Este mensaje será visible para el estudiante"
                )
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.form_submit_button("📝 CONFIRMAR RECHAZO", type="primary", use_container_width=True):
                        if feedback_detallado.strip():
                            # Combinar motivos comunes con explicación detallada
                            feedback_final = ""
                            if motivos_comunes:
                                feedback_final += "**Motivos principales que requieren corrección:**\n"
                                for i, motivo in enumerate(motivos_comunes, 1):
                                    feedback_final += f"{i}. {motivo}\n"
                                feedback_final += "\n"
                            feedback_final += f"**Instrucciones específicas:**\n{feedback_detallado}\n\n"
                            feedback_final += "**Siguiente paso:** Corrige los puntos mencionados y vuelve a enviar tu estudio desde la sección 'Estudio Socioeconómico'."
                            
                            if update_study_status(matricula, "No aceptado", feedback_final):
                                st.success(f"❌ Estudio de {name} RECHAZADO con retroalimentación detallada")
                                del st.session_state[f'show_feedback_{matricula}']
                                st.rerun()
                            else:
                                st.error("❌ Error al actualizar el estado")
                        else:
                            st.error("⚠️ La explicación detallada es obligatoria")
                
                with col2:
                    if st.form_submit_button("🚫 CANCELAR", use_container_width=True):
                        del st.session_state[f'show_feedback_{matricula}']
                        st.rerun()
    
    else:
        # Opciones para cambiar estado si no está en revisión
        st.write("**Opciones adicionales:**")
        col1, col2 = st.columns(2)
        
        with col1:
            if current_status in ["Aceptado", "No aceptado"]:
                if st.button("🔄 Volver a Revisión", key=f"to_review_{matricula}", help="Cambiar el estado a 'En revisión' para poder modificar la decisión"):
                    if update_study_status(matricula, "En revisión", "Estado cambiado a revisión por el administrador"):
                        st.success("Estado cambiado a 'En revisión'")
                        st.rerun()
        
        with col2:
            if current_status == "No aceptado":
                if st.button("📝 Editar Retroalimentación", key=f"edit_feedback_{matricula}", help="Modificar el mensaje de retroalimentación"):
                    st.session_state[f'show_feedback_{matricula}'] = True
                    st.rerun()

# Funciones auxiliares requeridas
def get_statistics():
    """Obtiene estadísticas para el dashboard administrativo."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # Estadísticas básicas
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM socioeconomic_studies WHERE status = 'En revisión'")
        pending = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM socioeconomic_studies WHERE status = 'Aceptado'")
        accepted = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM socioeconomic_studies WHERE status = 'No aceptado'")
        rejected = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM students s 
            LEFT JOIN socioeconomic_studies ss ON s.matricula = ss.matricula 
            WHERE ss.matricula IS NULL
        """)
        not_submitted = cursor.fetchone()[0]
        
        # Estadísticas adicionales
        cursor.execute("SELECT COUNT(*) FROM uploaded_files")
        total_files = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT matricula) FROM uploaded_files")
        students_with_files = cursor.fetchone()[0]
        
    except Exception as e:
        # En caso de error, devolver valores por defecto
        total_students = pending = accepted = rejected = not_submitted = 0
        total_files = students_with_files = 0
        print(f"Error obteniendo estadísticas: {e}")
    finally:
        conn.close()
    
    return {
        'total_students': total_students,
        'pending': pending,
        'accepted': accepted,
        'rejected': rejected,
        'not_submitted': not_submitted,
        'total_files': total_files,
        'students_with_files': students_with_files
    }

def export_students_report():
    """Exporta un reporte de todos los estudiantes en formato CSV."""
    conn = connect_db()
    cursor = conn.cursor()
    
    query = """
    SELECT 
        s.matricula,
        s.full_name,
        COALESCE(ss.status, 'No subido') as status,
        ss.created_at as fecha_creacion,
        ss.updated_at as fecha_actualizacion,
        ss.solicita_beca_alimentaria,
        COALESCE(ss.gastos_manutencion, 0) as gastos_manutencion,
        COALESCE(ss.ingreso_total_mensual, 0) as ingreso_total_mensual,
        COALESCE(ss.total_dependientes_ingreso, 0) as dependientes,
        ss.carrera,
        ss.semestre
    FROM students s
    LEFT JOIN socioeconomic_studies ss ON s.matricula = ss.matricula
    ORDER BY s.full_name
    """
    
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    
    # Crear CSV
    import csv
    import io
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Headers
    writer.writerow([
        'Matrícula', 'Nombre Completo', 'Estado', 'Fecha Creación', 
        'Fecha Actualización', 'Solicita Beca', 'Gastos Manutención', 
        'Ingreso Familiar', 'Dependientes', 'Carrera', 'Semestre'
    ])
    
    # Data
    for row in results:
        writer.writerow(row)
    
    return output.getvalue()

def get_file_icon(file_path):
    """Retorna un icono basado en la extensión del archivo."""
    extension = os.path.splitext(file_path)[1].lower()
    
    icons = {
        '.pdf': '📄',
        '.doc': '📝', '.docx': '📝',
        '.jpg': '🖼️', '.jpeg': '🖼️', '.png': '🖼️', '.gif': '🖼️',
        '.zip': '📦', '.rar': '📦',
        '.txt': '📃',
        '.xls': '📊', '.xlsx': '📊'
    }
    
    return icons.get(extension, '📎')
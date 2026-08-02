# admin_actions.py - VERSIÓN CON DICCIONARIOS (SIN MÁS ÍNDICES)
import streamlit as st
import zipfile
import os
import json
import io
import csv
from database import get_study_data, update_study_status, get_student_files, connect_db, get_system_statistics, get_all_students_for_export, get_cycle_reset_stats, reset_accepted_studies_to_new_cycle
from pdf_generator import generate_study_pdf 

# ✅ YA NO NECESITAS FIELD_INDEX - TODO ES POR NOMBRE DE CAMPO

def get_field(study_data, field_name, default=None):
    """Obtiene un campo de forma segura del diccionario"""
    if not study_data:
        return default
    
    value = study_data.get(field_name)
    return value if value not in [None, "", "None"] else default

def safe_numeric_display(value, default=0, format_type="currency"):
    """Muestra valores numéricos de forma segura"""
    if value is None or value == "" or value == "None":
        return default if format_type == "raw" else (f"${default:,.2f}" if format_type == "currency" else f"{default:,.0f}")
    try:
        if isinstance(value, str):
            cleaned = ''.join(c for c in value if c.isdigit() or c in '.,')
            if not cleaned or cleaned in '.,':
                return default if format_type == "raw" else (f"${default:,.2f}" if format_type == "currency" else f"{default:,.0f}")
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
        return default if format_type == "raw" else (f"${default:,.2f}" if format_type == "currency" else f"{default:,.0f}")

def safe_text_display(value, default="No especificado"):
    """Muestra texto de forma segura"""
    if value is None or str(value).strip() == "" or str(value) == "None":
        return default
    return str(value)

def safe_json_display(value, default_list=None):
    """Convierte JSON a lista de forma segura"""
    if default_list is None:
        default_list = []
    if not value or value == "None":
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
    """Interfaz principal de revisión"""
    st.subheader(f"📊 Revisión del Estudio: {name} ({matricula})")
    study_data = get_study_data(matricula)
    
    if not study_data:
        st.warning("⚠️ Este estudiante no ha subido su estudio socioeconómico.")
        return
    
    current_status = get_field(study_data, 'status', 'No subido')
    
    if current_status == "En revisión":
        st.warning(f"⏳ Estado actual: **{current_status}**")
    elif current_status == "Aceptado":
        st.success(f"✅ Estado actual: **{current_status}**")
    elif current_status == "No aceptado":
        st.error(f"❌ Estado actual: **{current_status}**")
    
    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab10, tab11 = st.tabs([
        "📊 Resumen",
        "👤 1. Personales",
        "💰 2. Gastos",
        "📚 3. Medios",
        "👨‍👩‍👧 4. Dependiente",
        "🏫 5. Responsable",
        "💵 6. Ingresos",
        "💳 7. Gastos Fam.",
        "👨‍👩‍👧‍👦 8. Dependientes",
        "🏠 9. Vivienda",
        "📎 Archivos"
    ])
    
    with tab1:
        show_resumen_tab(study_data, matricula)
    with tab2:
        show_datos_personales_tab(study_data)
    with tab3:
        show_gastos_solicitante_tab(study_data)
    with tab4:
        show_medios_tab(study_data)
    with tab5:
        show_dependiente_tab(study_data)
    with tab6:
        show_responsable_tab(study_data)
    with tab7:
        show_ingresos_tab(study_data)
    with tab8:
        show_gastos_familiares_tab(study_data)
    with tab9:
        show_dependientes_estudiando_tab(study_data)
    with tab10:
        show_vivienda_tab(study_data)
    with tab11:
        show_archivos_tab(matricula)
    
    st.markdown("---")
    st.write("## 🔍 Acciones de Revisión")
    show_review_actions(matricula, name, current_status, study_data)

def show_resumen_tab(study_data, matricula):
    """Tab Resumen Ejecutivo"""
    st.write("### 📊 Resumen Ejecutivo del Estudio")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Solicita Beca", safe_text_display(get_field(study_data, 'solicita_beca_alimentaria')))
        st.metric("Edad", f"{safe_text_display(get_field(study_data, 'edad'))} años")
    
    with col2:
        st.metric("Semestre", f"{safe_text_display(get_field(study_data, 'semestre'))}°")
        st.metric("Estado Civil", safe_text_display(get_field(study_data, 'estado_civil')))
    
    with col3:
        st.metric("Jefe Familia", safe_text_display(get_field(study_data, 'es_jefe_familia')))
        st.metric("Dependen", safe_text_display(get_field(study_data, 'personas_dependen_ud')))
    
    with col4:
        st.metric("Empleado", safe_text_display(get_field(study_data, 'esta_empleado')))
        if get_field(study_data, 'esta_empleado') == "Sí":
            st.metric("Ingreso", safe_numeric_display(get_field(study_data, 'ingreso_mensual_empleo')))
    
    st.markdown("---")
    st.write("### 💰 Resumen Financiero")
    
    ingreso_padre = safe_numeric_display(get_field(study_data, 'ingreso_padre'), 0, "raw")
    ingreso_madre = safe_numeric_display(get_field(study_data, 'ingreso_madre'), 0, "raw")
    ingreso_otros = safe_numeric_display(get_field(study_data, 'ingreso_otros'), 0, "raw")
    ingreso_empleo = safe_numeric_display(get_field(study_data, 'ingreso_mensual_empleo'), 0, "raw")
    apoyo_gobierno = safe_numeric_display(get_field(study_data, 'monto_apoyo'), 0, "raw")
    apoyo_privado = safe_numeric_display(get_field(study_data, 'monto_apoyo_privado'), 0, "raw")
    apoyo_estudios = safe_numeric_display(get_field(study_data, 'apoyo_estudios_monto'), 0, "raw")
    
    ingreso_total = ingreso_padre + ingreso_madre + ingreso_otros + ingreso_empleo + apoyo_gobierno + apoyo_privado + apoyo_estudios
    gasto_total = safe_numeric_display(get_field(study_data, 'gasto_total'), 0, "raw")
    personas_habitan = safe_numeric_display(get_field(study_data, 'personas_habitan_total'), 1, "raw")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("💰 Ingreso Total", f"${ingreso_total:,.2f}")
    with col2:
        st.metric("💳 Gasto Total", f"${gasto_total:,.2f}")
    with col3:
        balance = ingreso_total - gasto_total
        if balance >= 0:
            st.metric("📈 Balance", f"${balance:,.2f}", delta="Superávit")
        else:
            st.metric("📉 Balance", f"${abs(balance):,.2f}", delta="Déficit", delta_color="inverse")
    with col4:
        ingreso_percapita = ingreso_total / personas_habitan if personas_habitan > 0 else 0
        st.metric("👥 Per Cápita", f"${ingreso_percapita:,.2f}")
    
    st.markdown("---")
    files = get_student_files(matricula)
    if files:
        st.info(f"📁 {len(files)} archivo(s) adjunto(s)")
    else:
        st.warning("⚠️ Sin archivos adjuntos")

def show_datos_personales_tab(study_data):
    """Sección 1: Datos Personales"""
    st.write("### 👤 SECCIÓN 1: Datos Personales")
    
    col1, col2 = st.columns(2)
    
    with col1:
        nombre = f"{safe_text_display(get_field(study_data, 'nombres'))} {safe_text_display(get_field(study_data, 'apellido_paterno'))} {safe_text_display(get_field(study_data, 'apellido_materno'))}"
        st.write(f"**Nombre Completo:** {nombre.strip()}")
        st.write(f"**Edad:** {safe_text_display(get_field(study_data, 'edad'))} años")
        st.write(f"**Sexo:** {safe_text_display(get_field(study_data, 'sexo'))}")
        st.write(f"**Estado Civil:** {safe_text_display(get_field(study_data, 'estado_civil'))}")
        st.write(f"**Carrera:** {safe_text_display(get_field(study_data, 'carrera'))}")
        st.write(f"**Semestre:** {safe_text_display(get_field(study_data, 'semestre'))}°")
        st.write(f"**Grupo:** {safe_text_display(get_field(study_data, 'grupo'))}")
    
    with col2:
        st.write(f"**Teléfono celular:** {safe_text_display(get_field(study_data, 'telefono_celular'))}")
        st.write(f"**Otro idioma/dialecto:** {safe_text_display(get_field(study_data, 'otro_idioma'))}")
        
        residencia_distinta = safe_text_display(get_field(study_data, 'residencia_distinta'))
        st.write(f"**Residencia distinta a la familiar:** {residencia_distinta}")
        
        if residencia_distinta == "Sí":
            st.markdown("**Domicilio mientras estudia:**")
            st.write(f"• Calle: {safe_text_display(get_field(study_data, 'calle_residencia'))}")
            st.write(f"• Número: {safe_text_display(get_field(study_data, 'num_residencia'))}")
            st.write(f"• Colonia: {safe_text_display(get_field(study_data, 'colonia_residencia'))}")
            st.write(f"• Municipio: {safe_text_display(get_field(study_data, 'municipio_residencia'))}")
            st.write(f"• Estado: {safe_text_display(get_field(study_data, 'estado_residencia'))}")
            st.write(f"• Propietario: {safe_text_display(get_field(study_data, 'nombre_propietario'))}")
            st.write(f"• Parentesco: {safe_text_display(get_field(study_data, 'parentesco_propietario'))}")

def show_gastos_solicitante_tab(study_data):
    """Sección 2: Gastos del Solicitante"""
    st.write("### 💰 SECCIÓN 2: Gastos del Solicitante")
    
    st.metric("Gastos Mensuales de Manutención", safe_numeric_display(get_field(study_data, 'gastos_manutencion')))
    
    st.markdown("---")
    st.write("**Gastos médicos:**")
    causa = safe_text_display(get_field(study_data, 'gastos_medicos_causa'))
    if causa != "No especificado":
        st.write(f"• Causa/Detalle: {causa}")
        st.metric("• Monto", safe_numeric_display(get_field(study_data, 'gastos_medicos_monto')))
    else:
        st.info("Sin gastos médicos reportados")
    
    st.markdown("---")
    st.write("**Renta:**")
    comparte = safe_numeric_display(get_field(study_data, 'personas_comparte_renta'), 0, "raw")
    if comparte > 0:
        st.write(f"• Comparte renta con: {int(comparte)} persona(s)")
        st.metric("• Pago mensual", safe_numeric_display(get_field(study_data, 'pago_renta_mensual')))
    else:
        st.info("No paga renta")
    
    st.markdown("---")
    st.write(f"**Medio de transporte:** {safe_text_display(get_field(study_data, 'medio_transporte'))}")
    marca = safe_text_display(get_field(study_data, 'vehiculo_marca'))
    if marca != "No especificado":
        st.write(f"• Marca vehículo: {marca}")
        st.write(f"• Modelo: {safe_text_display(get_field(study_data, 'vehiculo_modelo'))}")
    
    st.markdown("---")
    st.write(f"**Tiene celular:** {safe_text_display(get_field(study_data, 'tiene_celular'))}")
    if get_field(study_data, 'tiene_celular') == "Sí":
        st.write(f"• Modelo: {safe_text_display(get_field(study_data, 'modelo_celular'))}")
        otros = safe_json_display(get_field(study_data, 'otros_aparatos'))
        if otros:
            st.write("• Otros aparatos:")
            for aparato in otros:
                st.write(f"  - {aparato}")
    
    st.markdown("---")
    st.write(f"**¿Se encuentra empleado?** {safe_text_display(get_field(study_data, 'esta_empleado'))}")
    if get_field(study_data, 'esta_empleado') == "Sí":
        st.write(f"• Centro de trabajo: {safe_text_display(get_field(study_data, 'centro_trabajo'))}")
        st.metric("• Ingreso mensual", safe_numeric_display(get_field(study_data, 'ingreso_mensual_empleo')))
        st.write(f"• Domicilio/Tel: {safe_text_display(get_field(study_data, 'domicilio_trabajo'))}")
    
    st.markdown("---")
    st.write(f"**¿Es jefe de familia?** {safe_text_display(get_field(study_data, 'es_jefe_familia'))}")
    dependen = safe_numeric_display(get_field(study_data, 'personas_dependen_ud'), 0, "raw")
    st.write(f"**Personas que dependen de usted:** {int(dependen)}")

def show_medios_tab(study_data):
    """Sección 3: Medios para Estudiar"""
    st.write("### 📚 SECCIÓN 3: Medios para Estudiar")
    
    medios = safe_json_display(get_field(study_data, 'medios_estudio'))
    if medios:
        st.write("**Medios disponibles:**")
        for medio in medios:
            st.write(f"✓ {medio}")
    else:
        st.warning("No se reportaron medios de estudio")
    
    st.markdown("---")
    internet = safe_json_display(get_field(study_data, 'tipo_internet'))
    if internet:
        st.write("**Tipo de Internet:**")
        for tipo in internet:
            st.write(f"✓ {tipo}")
    else:
        st.info("Sin internet reportado")
    
    st.markdown("---")
    faltante = safe_text_display(get_field(study_data, 'medio_faltante'))
    if faltante != "No especificado":
        st.write(f"**Medio que hace falta:** {faltante}")

def show_dependiente_tab(study_data):
    """Sección 4a: Persona de quien depende económicamente"""
    st.write("### 👨‍👩‍👧 SECCIÓN 4: Datos de quien depende económicamente")
    
    nombre = f"{safe_text_display(get_field(study_data, 'dep_nombres'))} {safe_text_display(get_field(study_data, 'dep_ap_paterno'))} {safe_text_display(get_field(study_data, 'dep_ap_materno'))}"
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Nombre:** {nombre.strip()}")
        st.write(f"**Sexo:** {safe_text_display(get_field(study_data, 'dep_sexo'))}")
        st.write(f"**Edad:** {safe_text_display(get_field(study_data, 'dep_edad'))} años")
        st.write(f"**Estado Civil:** {safe_text_display(get_field(study_data, 'dep_estado_civil'))}")
        st.write(f"**Parentesco:** {safe_text_display(get_field(study_data, 'dep_parentesco'))}")
        st.write(f"**Celular:** {safe_text_display(get_field(study_data, 'dep_celular'))}")
        st.write(f"**Tel. Fijo:** {safe_text_display(get_field(study_data, 'dep_tel_fijo'))}")
    
    with col2:
        st.write("**Domicilio:**")
        st.write(f"• Calle: {safe_text_display(get_field(study_data, 'dep_calle'))}")
        st.write(f"• No.: {safe_text_display(get_field(study_data, 'dep_num'))}")
        st.write(f"• Colonia: {safe_text_display(get_field(study_data, 'dep_colonia'))}")
        st.write(f"• Municipio: {safe_text_display(get_field(study_data, 'dep_municipio'))}")
        st.write(f"• Región: {safe_text_display(get_field(study_data, 'dep_region'))}")
        st.write(f"• Estado: {safe_text_display(get_field(study_data, 'dep_estado'))}")
    
    st.markdown("---")
    st.write("**Datos laborales:**")
    st.write(f"• Escolaridad: {safe_text_display(get_field(study_data, 'dep_escolaridad'))}")
    st.write(f"• Tipo de trabajo: {safe_text_display(get_field(study_data, 'dep_tipo_trabajo'))}")
    st.write(f"• Ocupación: {safe_text_display(get_field(study_data, 'dep_ocupacion_tipo'))}")
    
    empresa = safe_text_display(get_field(study_data, 'dep_empresa_nombre'))
    if empresa != "No especificado":
        st.write(f"• Empresa: {empresa}")
        st.write(f"• Área: {safe_text_display(get_field(study_data, 'dep_empresa_area'))}")
        st.write(f"• Cargo: {safe_text_display(get_field(study_data, 'dep_empresa_cargo'))}")
        st.write(f"• Antigüedad: {safe_text_display(get_field(study_data, 'dep_empresa_antiguedad'))}")

def show_responsable_tab(study_data):
    """Sección 5: Responsable/Tutor"""
    st.write("### 🏫 SECCIÓN 5: Datos del Responsable")
    
    nombre = f"{safe_text_display(get_field(study_data, 'resp_nombres'))} {safe_text_display(get_field(study_data, 'resp_ap_paterno'))} {safe_text_display(get_field(study_data, 'resp_ap_materno'))}"
    
    if nombre.strip() == "No especificado No especificado No especificado":
        st.info("ℹ️ El responsable es la misma persona de la Sección 4 (quien aporta el ingreso)")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Nombre:** {nombre.strip()}")
        st.write(f"**Parentesco:** {safe_text_display(get_field(study_data, 'resp_parentesco'))}")
        st.write(f"**Edad:** {safe_text_display(get_field(study_data, 'resp_edad'))} años")
        st.write(f"**Estado Civil:** {safe_text_display(get_field(study_data, 'resp_estado_civil'))}")
        st.write(f"**Tel. Fijo:** {safe_text_display(get_field(study_data, 'resp_tel_fijo'))}")
        st.write(f"**Celular:** {safe_text_display(get_field(study_data, 'resp_celular'))}")
    
    with col2:
        st.write("**Domicilio:**")
        st.write(f"• Calle: {safe_text_display(get_field(study_data, 'resp_calle'))}")
        st.write(f"• No.: {safe_text_display(get_field(study_data, 'resp_num'))}")
        st.write(f"• Colonia: {safe_text_display(get_field(study_data, 'resp_colonia'))}")
        st.write(f"• Municipio: {safe_text_display(get_field(study_data, 'resp_municipio'))}")
        st.write(f"• Región: {safe_text_display(get_field(study_data, 'resp_region'))}")
        st.write(f"• Estado: {safe_text_display(get_field(study_data, 'resp_estado'))}")
    
    st.markdown("---")
    st.write("**Datos laborales:**")
    st.write(f"• Escolaridad: {safe_text_display(get_field(study_data, 'resp_escolaridad'))}")
    st.write(f"• Tipo de trabajo: {safe_text_display(get_field(study_data, 'resp_tipo_trabajo'))}")
    st.write(f"• Ocupación: {safe_text_display(get_field(study_data, 'resp_ocupacion_tipo'))}")
    
    empresa = safe_text_display(get_field(study_data, 'resp_empresa_nombre'))
    if empresa != "No especificado":
        st.write(f"• Empresa: {empresa}")
        st.write(f"• Área: {safe_text_display(get_field(study_data, 'resp_empresa_area'))}")
        st.write(f"• Cargo: {safe_text_display(get_field(study_data, 'resp_empresa_cargo'))}")

def show_ingresos_tab(study_data):
    """Sección 6: Ingresos Familiares"""
    st.write("### 💵 SECCIÓN 6: Ingresos Familiares Mensuales")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Ingreso Padre", safe_numeric_display(get_field(study_data, 'ingreso_padre')))
    with col2:
        st.metric("Ingreso Madre", safe_numeric_display(get_field(study_data, 'ingreso_madre')))
    with col3:
        otros_ing = safe_numeric_display(get_field(study_data, 'ingreso_otros'), 0, "raw")
        if otros_ing > 0:
            st.metric("Otros Ingresos", f"${otros_ing:,.2f}")
            st.caption(f"Especifica: {safe_text_display(get_field(study_data, 'espec_otros'))}")
        else:
            st.metric("Otros Ingresos", "$0.00")
    
    st.markdown("---")
    st.write("**Apoyos gubernamentales:**")
    apoyo_gob = safe_text_display(get_field(study_data, 'apoyo_gobierno'))
    st.write(f"¿Recibe apoyo? {apoyo_gob}")
    
    if apoyo_gob == "Sí":
        tipos = safe_json_display(get_field(study_data, 'tipo_apoyo_gobierno'))
        if tipos:
            st.write("Tipo(s):")
            for tipo in tipos:
                st.write(f"• {tipo}")
        st.write(f"Folio: {safe_text_display(get_field(study_data, 'folio_apoyo'))}")
        st.metric("Monto mensual", safe_numeric_display(get_field(study_data, 'monto_apoyo')))
    
    st.markdown("---")
    st.write("**Apoyo de iniciativa privada:**")
    privado = safe_text_display(get_field(study_data, 'apoyo_privado'))
    if privado != "No especificado":
        st.write(f"Descripción: {privado}")
        st.metric("Monto", safe_numeric_display(get_field(study_data, 'monto_apoyo_privado')))
    else:
        st.info("Sin apoyo privado reportado")
    
    st.markdown("---")
    st.write("**Apoyo para estudios:**")
    economico = get_field(study_data, 'apoyo_estudios_economico')
    especie = get_field(study_data, 'apoyo_estudios_en_especie')
    
    if economico == "True" or especie == "True":
        if economico == "True":
            st.write("✓ Económico")
            st.metric("Monto", safe_numeric_display(get_field(study_data, 'apoyo_estudios_monto')))
        if especie == "True":
            st.write(f"✓ En especie: {safe_text_display(get_field(study_data, 'apoyo_estudios_especie_especificar'))}")
        st.write(f"Periodo: {safe_text_display(get_field(study_data, 'apoyo_estudios_periodo'))}")
        st.write(f"Dependencia: {safe_text_display(get_field(study_data, 'apoyo_estudios_dependencia'))}")
    else:
        st.info("Sin apoyo para estudios reportado")
    
    st.markdown("---")
    st.write("**Resumen:**")
    col1, col2 = st.columns(2)
    
    with col1:
        personas_trabajan = safe_numeric_display(get_field(study_data, 'personas_trabajan'), 0, "raw")
        st.metric("Personas que trabajan", f"{int(personas_trabajan)}")
    
    with col2:
        dependen = safe_numeric_display(get_field(study_data, 'total_dependientes_ingreso'), 0, "raw")
        st.metric("Personas que dependen del ingreso", f"{int(dependen)}")
    
    st.metric("💰 INGRESO TOTAL MENSUAL FAMILIAR", safe_numeric_display(get_field(study_data, 'ingreso_total_mensual')))

def show_gastos_familiares_tab(study_data):
    """Sección 7: Gastos Familiares Mensuales"""
    st.write("### 💳 SECCIÓN 7: Gastos Familiares Mensuales")
    
    st.write("**Servicios básicos:**")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Agua", safe_numeric_display(get_field(study_data, 'gasto_agua')))
    with col2:
        st.metric("Luz", safe_numeric_display(get_field(study_data, 'gasto_luz')))
    with col3:
        st.metric("Teléfono", safe_numeric_display(get_field(study_data, 'gasto_telefono')))
    with col4:
        st.metric("Gas", safe_numeric_display(get_field(study_data, 'gasto_gas')))
    
    st.markdown("---")
    st.write("**Otros servicios:**")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Educación", safe_numeric_display(get_field(study_data, 'gasto_educacion')))
    with col2:
        st.metric("Transporte", safe_numeric_display(get_field(study_data, 'gasto_transporte')))
    with col3:
        st.metric("Renta", safe_numeric_display(get_field(study_data, 'gasto_renta')))
    with col4:
        st.metric("TV Cable", safe_numeric_display(get_field(study_data, 'gasto_tv_cable')))
    
    st.metric("Internet", safe_numeric_display(get_field(study_data, 'gasto_internet')))
    
    otros_tipo = safe_text_display(get_field(study_data, 'gasto_otros_tipo'))
    if otros_tipo != "No especificado":
        st.write(f"**Otros ({otros_tipo}):** {safe_numeric_display(get_field(study_data, 'gasto_otros_monto'))}")
    
    st.markdown("---")
    st.write("**Gastos generales:**")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Alimentación", safe_numeric_display(get_field(study_data, 'gasto_alimentacion')))
    with col2:
        st.metric("Vestido", safe_numeric_display(get_field(study_data, 'gasto_vestido')))
    with col3:
        st.metric("Médico", safe_numeric_display(get_field(study_data, 'gasto_medico')))
    with col4:
        st.metric("Diversión", safe_numeric_display(get_field(study_data, 'gasto_diversion')))
    
    varios_tipo = safe_text_display(get_field(study_data, 'gasto_otros_varios_tipo'))
    if varios_tipo != "No especificado":
        st.write(f"**Otros varios ({varios_tipo}):** {safe_numeric_display(get_field(study_data, 'gasto_otros_varios_monto'))}")
    
    st.markdown("---")
    st.metric("💳 GASTO TOTAL MENSUAL", safe_numeric_display(get_field(study_data, 'gasto_total')))

def show_dependientes_estudiando_tab(study_data):
    """Sección 8: Dependientes que estudian"""
    st.write("### 👨‍👩‍👧‍👦 SECCIÓN 8: Dependientes Económicos (Hermanos/Familiares)")
    
    num_hermanos = safe_numeric_display(get_field(study_data, 'num_hermanos'), 0, "raw")
    st.write(f"**Número total de hermanos/dependientes:** {int(num_hermanos)}")
    
    if num_hermanos == 0:
        st.info("Sin dependientes registrados")
        return
    
    st.markdown("---")
    dependientes = safe_json_display(get_field(study_data, 'dependientes_data'))
    
    if dependientes:
        for i, dep in enumerate(dependientes, 1):
            with st.expander(f"👤 Dependiente {i}: {dep.get('nombre', 'Sin nombre')}", expanded=True):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Nombre:** {dep.get('nombre', 'N/A')}")
                    st.write(f"**Edad:** {dep.get('edad', 'N/A')} años")
                
                with col2:
                    st.write(f"**Parentesco:** {dep.get('parentesco', 'N/A')}")
                
                with col3:
                    st.write(f"**Comprobante:** {dep.get('comprobante', 'N/A')}")
    else:
        st.warning(f"⚠️ Se declararon {int(num_hermanos)} hermanos pero no hay detalles registrados")

def show_vivienda_tab(study_data):
    """Sección 9: Datos de Vivienda"""
    st.write("### 🏠 SECCIÓN 9: Información de la Vivienda Familiar")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**La casa es:** {safe_text_display(get_field(study_data, 'casa_familiar_es'))}")
        st.write(f"**Tipo de vivienda:** {safe_text_display(get_field(study_data, 'tipo_vivienda'))}")
        st.write("**Materiales:**")
        st.write(f"• Paredes: {safe_text_display(get_field(study_data, 'mat_paredes'))}")
        st.write(f"• Piso: {safe_text_display(get_field(study_data, 'mat_piso'))}")
        st.write(f"• Techo: {safe_text_display(get_field(study_data, 'mat_techo'))}")
    
    with col2:
        personas = safe_numeric_display(get_field(study_data, 'personas_habitan_total'), 0, "raw")
        st.metric("Personas que habitan", f"{int(personas)}")
        
        cuartos = safe_numeric_display(get_field(study_data, 'num_cuartos'), 0, "raw")
        st.metric("Número de cuartos", f"{int(cuartos)}")
        
        banios = safe_numeric_display(get_field(study_data, 'num_banios'), 0, "raw")
        st.metric("Baños totales", f"{int(banios)}")
    
    st.markdown("---")
    st.write("**Servicios públicos:**")
    servicios_pub = safe_json_display(get_field(study_data, 'servicios_publicos'))
    if servicios_pub:
        for servicio in servicios_pub:
            st.write(f"✓ {servicio}")
    else:
        st.info("No se reportaron servicios públicos")
    
    st.markdown("---")
    st.write("**Servicios de la vivienda:**")
    servicios_viv = safe_json_display(get_field(study_data, 'servicios_vivienda'))
    if servicios_viv:
        for servicio in servicios_viv:
            st.write(f"✓ {servicio}")
    else:
        st.info("No se reportaron servicios de vivienda")
    
    st.markdown("---")
    st.write("**Electrodomésticos:**")
    electro = safe_json_display(get_field(study_data, 'electrodomesticos'))
    if electro:
        cols = st.columns(3)
        for i, item in enumerate(electro):
            cols[i % 3].write(f"✓ {item}")
    else:
        st.info("No se reportaron electrodomésticos")
    
    st.markdown("---")
    st.write(f"**Número de focos:** {safe_text_display(get_field(study_data, 'num_focos'))}")
    
    st.markdown("---")
    auto = safe_text_display(get_field(study_data, 'tiene_automovil'))
    st.write(f"**¿Cuenta con automóvil?** {auto}")
    if auto == "Sí":
        st.write(f"• Marca: {safe_text_display(get_field(study_data, 'auto_marca'))}")
        st.write(f"• Modelo: {safe_text_display(get_field(study_data, 'auto_modelo'))}")
        anio = safe_numeric_display(get_field(study_data, 'auto_anio'), 0, "raw")
        if anio > 0:
            st.write(f"• Año: {int(anio)}")

def show_archivos_tab(matricula):
    """Tab de Archivos Adjuntos"""
    st.write("### 📎 Documentos Adjuntos")
    
    files = get_student_files(matricula)
    
    if files:
        st.write(f"**Total de archivos:** {len(files)}")
        st.markdown("---")
        
        for f in files:
            with st.expander(f"📄 {f[2]}", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Nombre:** {f[2]}")
                    st.write(f"**Tipo:** {f[3]}")
                    fecha = f[5].split()[0] if f[5] else 'N/A'
                    st.write(f"**Fecha de subida:** {fecha}")
                
                with col2:
                    if os.path.exists(f[4]):
                        with open(f[4], "rb") as file:
                            st.download_button(
                                "⬇️ Descargar",
                                file.read(),
                                f[2],
                                key=f"dl_{f[0]}",
                                use_container_width=True
                            )
                    else:
                        st.error("❌ Archivo no encontrado")
        
        st.markdown("---")
        if st.button("📦 Descargar todos en ZIP", key=f"zip_{matricula}", use_container_width=True):
            create_zip_download(matricula, files)
    else:
        st.warning("⚠️ Este estudiante no ha adjuntado documentos")

def show_review_actions(matricula, name, current_status, study_data):
    """Acciones de revisión del estudio con descarga de PDF"""
    
    # ✅ BOTÓN DE DESCARGA DE PDF SIEMPRE VISIBLE (si hay estudio)
    if study_data and study_data.get('status') != 'No subido':
        st.markdown("---")
        st.write("### 📄 Expediente del Estudiante")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.info("💡 Descarga el expediente completo en formato PDF con toda la información del estudio socioeconómico")
        
        with col2:
            if st.button("📥 Descargar PDF", key=f"download_pdf_{matricula}", type="primary", use_container_width=True):
                try:
                    # Generar PDF
                    with st.spinner("Generando PDF..."):
                        pdf_buffer = generate_study_pdf(matricula, study_data, name)
                    
                    # Nombre del archivo
                    pdf_filename = f"Estudio_{matricula}_{name.replace(' ', '_')}.pdf"
                    
                    # Botón de descarga
                    st.download_button(
                        label="💾 Guardar PDF",
                        data=pdf_buffer,
                        file_name=pdf_filename,
                        mime="application/pdf",
                        key=f"save_pdf_{matricula}",
                        use_container_width=True
                    )
                    
                    st.success("✅ PDF generado correctamente")
                    
                except Exception as e:
                    st.error(f"❌ Error al generar el PDF")
                    with st.expander("🔍 Ver detalles del error"):
                        st.code(str(e))
        
        st.markdown("---")
    
    if current_status == "En revisión":
        st.write("**Seleccione una acción:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("✅ ACEPTAR ESTUDIO", key=f"acc_{matricula}", type="primary", use_container_width=True):
                if update_study_status(matricula, "Aceptado", "Estudio aprobado correctamente"):
                    st.success("✅ ¡Estudio ACEPTADO exitosamente!")
                    st.balloons()
                    
                    # ✅ RECORDATORIO DE PDF
                    st.info("📄 Recuerda descargar el PDF del expediente usando el botón de arriba ⬆️")
                    st.rerun()
        
        with col2:
            if st.button("❌ RECHAZAR ESTUDIO", key=f"rej_{matricula}", use_container_width=True):
                st.session_state[f'feedback_{matricula}'] = True
                st.rerun()
        
        if st.session_state.get(f'feedback_{matricula}'):
            st.markdown("---")
            st.write("### ✍️ Proporcionar Retroalimentación al Estudiante")
            
            with st.form(f"form_feedback_{matricula}"):
                motivos = st.multiselect(
                    "Seleccione motivo(s) de rechazo:",
                    [
                        "Documentos ilegibles o de mala calidad",
                        "Falta documentación requerida",
                        "Información inconsistente entre secciones",
                        "Datos incompletos o faltantes",
                        "Comprobantes no válidos o vencidos",
                        "Información económica no comprobable"
                    ]
                )
                
                detalle = st.text_area(
                    "Detalles específicos (OBLIGATORIO):",
                    height=150,
                    placeholder="Especifique claramente qué debe corregir el estudiante...\n\nEjemplo: 'El comprobante de ingresos del padre no es legible. Por favor, suba una imagen más clara.'"
                )
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.form_submit_button("📝 CONFIRMAR RECHAZO", type="primary", use_container_width=True):
                        if detalle.strip():
                            feedback = "**MOTIVOS DEL RECHAZO:**\n\n"
                            if motivos:
                                feedback += "\n".join([f"{i+1}. {m}" for i, m in enumerate(motivos)])
                                feedback += "\n\n"
                            feedback += "**DETALLES Y CORRECCIONES NECESARIAS:**\n\n" + detalle
                            feedback += "\n\n---\n*Por favor, corrija los puntos mencionados y vuelva a enviar su estudio.*"
                            
                            if update_study_status(matricula, "No aceptado", feedback):
                                st.success("❌ Estudio RECHAZADO. El estudiante recibirá la retroalimentación.")
                                
                                # ✅ RECORDATORIO DE PDF
                                st.info("📄 Puedes descargar el PDF del estudio arriba ⬆️ para tu registro antes de rechazarlo")
                                
                                del st.session_state[f'feedback_{matricula}']
                                st.rerun()
                        else:
                            st.error("⚠️ Debe proporcionar detalles específicos del rechazo")
                
                with col2:
                    if st.form_submit_button("🚫 CANCELAR", use_container_width=True):
                        del st.session_state[f'feedback_{matricula}']
                        st.rerun()
    
    elif current_status == "Aceptado":
        st.success("✅ Este estudio ha sido ACEPTADO")
        if st.button("🔄 Regresar a 'En revisión'", key=f"rev_{matricula}"):
            if update_study_status(matricula, "En revisión", ""):
                st.info("Estado cambiado a 'En revisión'")
                st.rerun()
    
    elif current_status == "No aceptado":
        st.error("❌ Este estudio fue RECHAZADO")
        feedback = get_field(study_data, 'feedback')
        if feedback:
            with st.expander("📋 Ver retroalimentación enviada al estudiante", expanded=True):
                st.markdown(feedback)
        
        if st.button("🔄 Regresar a 'En revisión'", key=f"rev2_{matricula}"):
            if update_study_status(matricula, "En revisión", ""):
                st.info("Estado cambiado a 'En revisión'")
                st.rerun()

def create_zip_download(matricula, files):
    """Crea un archivo ZIP con todos los documentos del estudiante"""
    zip_path = f"temp_{matricula}.zip"
    
    try:
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for f in files:
                if os.path.exists(f[4]):
                    zipf.write(f[4], f[2])
        
        with open(zip_path, "rb") as file:
            st.download_button(
                f"⬇️ Descargar archivos_{matricula}.zip",
                file.read(),
                f"archivos_{matricula}.zip",
                "application/zip",
                key=f"download_zip_{matricula}",
                use_container_width=True
            )
        
        os.remove(zip_path)
        st.success("✅ Archivo ZIP generado correctamente")
    except Exception as e:
        st.error(f"❌ Error al generar el ZIP: {e}")

def get_statistics():
    """
    Obtiene estadísticas del sistema usando la función de database.py
    """
    return get_system_statistics()


def export_students_report():
    """
    Exporta un reporte CSV con todos los estudiantes.
    """
    # Obtener datos desde database.py
    students_data = get_all_students_for_export()
    
    # Crear el CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Escribir encabezados
    writer.writerow([
        'Matrícula', 
        'Nombre', 
        'Estado', 
        'Gastos', 
        'Ingresos', 
        'Carrera', 
        'Última Actualización'
    ])
    
    # Escribir datos
    for student in students_data:
        writer.writerow([
            student['matricula'],
            student['full_name'],
            student['status'],
            student['gastos_manutencion'] if student['gastos_manutencion'] else 'N/A',
            student['ingreso_total_mensual'] if student['ingreso_total_mensual'] else 'N/A',
            student['carrera'] if student['carrera'] else 'N/A',
            student['updated_at'] if student['updated_at'] else 'N/A'
        ])
    
    return output.getvalue()


def show_cycle_reset_interface():
    """
    Interfaz para eliminar los registros socio-económicos aceptados y permitir nuevos envíos.
    """
    st.markdown("---")
    st.write("## 🔄 Actualización de Estudio Socio-Economico")
    
    # Obtener estadísticas desde database.py
    stats = get_cycle_reset_stats()
    accepted_count = stats['accepted']
    pending_count = stats['pending']
    rejected_count = stats['rejected']
    
    # Mostrar información
    st.warning(f"""
    ⚠️ **ATENCIÓN: Esta función es para actualizar el estudio socio-economico de los estudiantes**
    
    Al ejecutar esta acción:
    - ✅ **{accepted_count} estudios ACEPTADOS** cambiarán a estado "No subido"
    - Los estudiantes podrán enviar un nuevo estudio socioeconómico
    - Se conservarán los datos anteriores en la base de datos (solo cambia el estado)
    - ⏳ Los {pending_count} estudios en revisión NO se verán afectados
    - ❌ Los {rejected_count} estudios rechazados NO se verán afectados
    
    **IMPORTANTE:** Esta acción NO se puede deshacer fácilmente.
    """)
    
    if accepted_count == 0:
        st.info("📭 No hay estudios aceptados en el sistema.")
        return
    
    # Mostrar resumen en columnas
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("🟢 Estudios Aceptados", accepted_count, 
                 help="Estos cambiarán a 'No subido'")
    
    with col2:
        st.metric("🟡 En Revisión", pending_count, 
                 help="NO se verán afectados")
    
    with col3:
        st.metric("🔴 Rechazados", rejected_count, 
                 help="NO se verán afectados")
    
    st.markdown("---")
    
    # PRIMERA CONFIRMACIÓN
    if 'show_cycle_confirmation' not in st.session_state:
        st.session_state.show_cycle_confirmation = False
    
    if not st.session_state.show_cycle_confirmation:
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if st.button(
                "🔄 INICIAR REINICIO", 
                type="primary", 
                use_container_width=True,
                help="Haz clic para continuar con el proceso de reinicio"
            ):
                st.session_state.show_cycle_confirmation = True
                st.rerun()
        
        return
    
    # SEGUNDA CONFIRMACIÓN (con formulario)
    st.error("⚠️ **CONFIRMACIÓN REQUERIDA**")
    
    with st.form("cycle_reset_confirmation_form"):
        st.write(f"### Estás a punto de reiniciar **{accepted_count} estudios aceptados**")
        
        st.write("**Para continuar, completa los siguientes pasos:**")
        
        # Paso: Confirmación escrita
        st.markdown("---")
        
        confirmation_text = st.text_input(
            "Escribe la palabra **REINICIAR** para confirmar:",
            key="confirmation_text",
            placeholder="REINICIAR"
        )
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            submit_reset = st.form_submit_button(
                "✅ CONFIRMAR REINICIO",
                type="primary",
                use_container_width=True
            )
        
        with col2:
            cancel_reset = st.form_submit_button(
                "❌ CANCELAR",
                use_container_width=True
            )
        
        if cancel_reset:
            st.session_state.show_cycle_confirmation = False
            st.info("❌ Operación cancelada")
            st.rerun()
        
        if submit_reset:
            if confirmation_text.strip().upper() != "REINICIAR":
                st.error("⚠️ Debes escribir exactamente 'REINICIAR' para confirmar")
                return
            
            # EJECUTAR REINICIO usando función de database.py
            with st.spinner(f"Reiniciando {accepted_count} estudios..."):
                count, error = reset_accepted_studies_to_new_cycle()
            
            if error:
                st.error(f"❌ Error: {error}")
            else:
                st.success(f"✅ ¡Ciclo escolar reiniciado exitosamente!")
                st.success(f"📊 Se reiniciaron {count} estudios aceptados")
                st.info("Los estudiantes ahora pueden enviar un nuevo estudio socioeconómico")
                st.balloons()
                
                # Limpiar estado
                st.session_state.show_cycle_confirmation = False
                
                # Mostrar información adicional
                st.markdown("---")
                st.write("### 📋 Próximos pasos:")
                st.write("1. ✅ Notifica a los estudiantes sobre el nuevo ciclo")
                st.write("2. ✅ Los estudiantes verán el estado 'No subido' en su dashboard")
                st.write("3. ✅ Podrán enviar su nuevo estudio socioeconómico")
                
                st.rerun()
    
    # Botón adicional para cancelar fuera del formulario
    if st.session_state.show_cycle_confirmation:
        st.markdown("---")
        if st.button("🚫 Cancelar operación", use_container_width=True):
            st.session_state.show_cycle_confirmation = False
            st.rerun()
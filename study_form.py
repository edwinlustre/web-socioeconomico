# study_form.py - VERSIÓN COMPLETA CON TODOS LOS CAMPOS
import streamlit as st
import os
import json
from database import save_socioeconomic_study, save_uploaded_file, get_student_status

def disable_enter_submit():
    st.markdown("""
    <style>
    .stForm {
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 20px;
    }
    </style>
    
    <script>
    function preventEnterSubmit() {
        document.addEventListener('keydown', function(event) {
            if (event.key === 'Enter' && event.target.tagName === 'INPUT' && event.target.type === 'text') {
                event.preventDefault();
                return false;
            }
            if (event.key === 'Enter' && event.target.tagName === 'TEXTAREA' && !event.shiftKey) {
                event.preventDefault();
                return false;
            }
        });
    }
    
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', preventEnterSubmit);
    } else {
        preventEnterSubmit();
    }
    
    const observer = new MutationObserver(preventEnterSubmit);
    observer.observe(document.body, { childList: true, subtree: true });
    </script>
    """, unsafe_allow_html=True)

def validate_and_convert_numeric(value, field_name):
    if value is None:
        return 0
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        if value.strip() == "":
            return 0
        try:
            return float(value)
        except ValueError:
            st.error(f"Error en {field_name}: '{value}' no es un número válido")
            return 0
    return 0

def validate_form_data(form_data):
    validated_data = {}
    
    text_fields = [
        'solicita_beca_alimentaria', 'apellido_paterno', 'apellido_materno', 'nombres',
        'sexo', 'estado_civil', 'carrera', 'grupo', 'telefono_celular', 'otro_idioma',
        'residencia_distinta', 'calle_residencia', 'num_residencia', 'colonia_residencia',
        'municipio_residencia', 'estado_residencia', 'nombre_propietario', 'parentesco_propietario',
        'renta_vive_familiares', 'renta_parentesco_con_usted',
        'gastos_medicos_causa', 'medio_transporte', 'vehiculo_marca', 'vehiculo_modelo',
        'tiene_celular', 'modelo_celular', 'esta_empleado', 'centro_trabajo', 
        'domicilio_trabajo', 'es_jefe_familia', 'medio_faltante',
        'dep_ap_paterno', 'dep_ap_materno', 'dep_nombres', 'dep_sexo', 'dep_celular',
        'dep_parentesco', 'dep_estado_civil', 'dep_tel_fijo', 'dep_calle', 'dep_num', 
        'dep_colonia', 'dep_municipio', 'dep_region', 'dep_estado', 'dep_escolaridad', 
        'dep_tipo_trabajo', 'dep_ocupacion_tipo', 'dep_ocupacion_especificar',
        'dep_comerciante_negocio_propio', 'dep_comerciante_producto', 'dep_jubilado_empresa',
        'dep_ocupacion_otro', 'dep_empresa_nombre', 'dep_empresa_area', 'dep_empresa_cargo',
        'dep_empresa_antiguedad', 'dep_empresa_telefono', 'dep_empresa_calle', 'dep_empresa_no',
        'dep_empresa_colonia', 'dep_empresa_localidad', 'dep_empresa_municipio', 
        'dep_empresa_region', 'dep_empresa_estado',
        'dep_es_productor_agropecuario', 'dep_tipo_cultivo', 'dep_tipo_ganado',
        'dep_tiene_rancho', 'dep_tiene_parcela', 'implementos_agricolas',
        'dep_tiene_ganado', 'dep_tiene_terrenos', 'dep_tiene_casas', 'dep_tiene_departamentos',
        'dep_tiene_negocio', 'dep_tipo_negocio', 'dep_otros_bienes_especificar',
        'dep_asistencia_imss', 'dep_asistencia_issste', 'dep_asistencia_pemex',
        'dep_asistencia_ssa', 'dep_asistencia_particulares', 'dep_asistencia_otros',
        'tercero_ap_paterno', 'tercero_ap_materno', 'tercero_nombres',
        'tercero_parentesco', 'tercero_estado_civil', 'tercero_tel_fijo', 
        'tercero_celular', 'tercero_ocupacion',
        # RESPONSABLE - CAMPOS COMPLETOS (11 NUEVOS AGREGADOS)
        'resp_ap_paterno', 'resp_ap_materno', 'resp_nombres', 'resp_parentesco', 
        'resp_estado_civil', 'resp_tel_fijo', 'resp_celular', 'resp_sex', 'resp_calle', 'resp_num', 
        'resp_colonia', 'resp_municipio', 'resp_region', 'resp_estado', 'resp_escolaridad', 
        'resp_tipo_trabajo', 'resp_ocupacion_tipo', 'resp_ocupacion_especificar',
        'resp_comerciante_negocio_propio', 'resp_comerciante_producto',  # NUEVO
        'resp_jubilado_empresa', 'resp_ocupacion_otro',  # NUEVO
        'resp_empresa_nombre', 'resp_empresa_area', 'resp_empresa_cargo', 
        'resp_empresa_antiguedad', 'resp_empresa_telefono',
        'resp_empresa_calle', 'resp_empresa_no', 'resp_empresa_colonia',  # NUEVO
        'resp_empresa_localidad', 'resp_empresa_municipio', 'resp_empresa_region',  # NUEVO
        'resp_empresa_estado',  # NUEVO
        # FIN RESPONSABLE
        'espec_otros', 'apoyo_gobierno', 'folio_apoyo', 'apoyo_privado',
        'apoyo_estudios_economico', 'apoyo_estudios_en_especie', 
        'apoyo_estudios_especie_especificar', 'apoyo_estudios_periodo',
        'apoyo_estudios_dependencia', 'gasto_otros_tipo', 'gasto_otros_varios_tipo',
        'casa_familiar_es', 'tipo_vivienda', 'mat_paredes', 'mat_piso', 'mat_techo',
        'servicios_publicos_otros', 'servicios_vivienda_otros', 'espacios_vivienda_cantidad',
        'num_focos', 'tiene_automovil', 'auto_marca', 'auto_modelo'
    ]

    for field in text_fields:
        value = form_data.get(field, "")
        validated_data[field] = str(value).strip() if value else ""
    
    integer_fields = [
        'edad', 'semestre', 'personas_comparte_renta', 'personas_dependen_ud',
        'renta_personas_habitan', 'dep_edad', 'dep_num_terrenos', 'dep_num_casas',
        'dep_num_departamentos', 'tercero_edad', 'resp_edad', 'personas_trabajan',
        'total_dependientes_ingreso', 'num_cuartos', 'num_banios', 'num_banios_completos',
        'num_banios_medios', 'auto_anio', 'num_hermanos', 'personas_habitan_total'
    ]
    
    for field in integer_fields:
        value = form_data.get(field, 0)
        validated_data[field] = int(validate_and_convert_numeric(value, field))
    
    decimal_fields = [
        'gastos_manutencion', 'gastos_medicos_monto', 'pago_renta_mensual',
        'ingreso_mensual_empleo', 'ingreso_padre', 'ingreso_madre', 'ingreso_otros',
        'monto_apoyo', 'monto_apoyo_privado', 'apoyo_estudios_monto',
        'ingreso_total_mensual', 'gasto_agua', 'gasto_luz', 'gasto_telefono', 
        'gasto_gas', 'gasto_educacion', 'gasto_transporte', 'gasto_renta', 
        'gasto_tv_cable', 'gasto_internet', 'gasto_otros_monto',
        'gasto_alimentacion', 'gasto_vestido', 'gasto_medico', 'gasto_diversion',
        'gasto_otros_varios_monto', 'gasto_total'
    ]
    
    for field in decimal_fields:
        value = form_data.get(field, 0)
        validated_data[field] = validate_and_convert_numeric(value, field)
    
    json_fields = [
        'otros_aparatos', 'medios_estudio', 'tipo_apoyo_gobierno',
        'servicios_publicos', 'servicios_vivienda', 'electrodomesticos',
        'tipo_cocina', 'espacios_vivienda', 'dependientes_data', 'tipo_internet'
    ]
    
    for field in json_fields:
        value = form_data.get(field, [])
        if isinstance(value, str):
            try:
                json.loads(value)
                validated_data[field] = value
            except:
                validated_data[field] = "[]"
        elif isinstance(value, list):
            validated_data[field] = json.dumps(value)
        else:
            validated_data[field] = "[]"
    
    return validated_data

def save_file_to_disk(uploaded_file, matricula, category):
    upload_dir = f"uploads/{matricula}"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    file_extension = os.path.splitext(uploaded_file.name)[1]
    safe_filename = f"{category}_{uploaded_file.name}"
    file_path = os.path.join(upload_dir, safe_filename)
    
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return file_path

def process_uploaded_files(matricula, files_dict):
    saved_files = []
    
    for category, files in files_dict.items():
        if files:
            if isinstance(files, list):
                for file in files:
                    try:
                        file_path = save_file_to_disk(file, matricula, category)
                        if save_uploaded_file(matricula, file.name, file.type, file_path):
                            saved_files.append(file.name)
                    except Exception as e:
                        st.error(f"Error guardando {file.name}: {e}")
            else:
                try:
                    file_path = save_file_to_disk(files, matricula, category)
                    if save_uploaded_file(matricula, files.name, files.type, file_path):
                        saved_files.append(files.name)
                except Exception as e:
                    st.error(f"Error guardando {files.name}: {e}")
    
    return len(saved_files)

def show_socioeconomic_form():
    disable_enter_submit()
    
    matricula = st.session_state['matricula']
    status, feedback = get_student_status(matricula)
    
    if status in ["En revisión", "Aceptado"]:
        if status == "En revisión":
            st.warning("⏳ Tu estudio está en revisión. No puedes modificarlo.")
        else:
            st.success("✅ Tu estudio ha sido aceptado.")
        
        if st.button("🔙 Volver al Dashboard"):
            st.session_state['page'] = 'dashboard'
        return
    
    if status == "No aceptado":
        st.error("❌ Tu estudio fue rechazado. Revisa la retroalimentación.")
        if feedback:
            with st.expander("Ver motivos del rechazo", expanded=True):
                st.markdown(feedback)
        st.markdown("---")
    
    st.title("📋 Estudio Socioeconómico")
    st.info("Llena la información con datos verídicos. Usa Tab para navegar entre campos.")
    st.warning("⚠️ Para enviar usa ÚNICAMENTE el botón al final del formulario.")

    if 'num_dependientes' not in st.session_state:
        st.session_state.num_dependientes = 1

    form_data = {}
    
    st.subheader("Solicitud de Beca Alimentaria")
    form_data['solicita_beca_alimentaria'] = st.radio(
        "¿Solicita Beca Alimentaria?", 
        ["Sí", "No"], 
        horizontal=True, 
        index=1
    )
    
    with st.expander("1. Datos Personales del Solicitante", expanded=True):
        col1, col2, col3 = st.columns(3)
        form_data['apellido_paterno'] = col1.text_input("Apellido Paterno*")
        form_data['apellido_materno'] = col2.text_input("Apellido Materno*")
        form_data['nombres'] = col3.text_input("Nombre(s)*")

        col1, col2, col3 = st.columns(3)
        form_data['edad'] = col1.number_input("Edad*", min_value=17, max_value=100, step=1, value=18)
        form_data['sexo'] = col2.radio("Sexo*", ["M", "F"], horizontal=True)
        form_data['estado_civil'] = col3.selectbox("Estado Civil*", ["Soltero(a)", "Casado(a)", "Unión libre", "Divorciado(a)", "Separado(a)", "Viudo(a)"])
        
        col1, col2, col3 = st.columns(3)
        form_data['carrera'] = col1.text_input("Carrera*")
        form_data['semestre'] = col2.number_input("Semestre*", min_value=1, max_value=10, step=1, value=1)
        form_data['grupo'] = col3.text_input("Grupo")

        col1, col2 = st.columns(2)
        form_data['telefono_celular'] = col1.text_input("Teléfono celular (LADA)")
        form_data['otro_idioma'] = col2.text_input("¿Qué otro idioma, lenguaje o dialecto habla?")

        form_data['residencia_distinta'] = st.radio(
            "¿Residencia distinta a la familiar?", 
            ["Sí", "No"], 
            horizontal=True, 
            index=1,
            key="radio_residencia_distinta"
        )

        if form_data['residencia_distinta'] == "Sí":
            st.write("**Domicilio donde vivirá mientras estudia:**")
            col1, col2, col3 = st.columns(3)
            form_data['calle_residencia'] = col1.text_input("Calle", key="calle_res")
            form_data['num_residencia'] = col2.text_input("Número", key="num_res")
            form_data['colonia_residencia'] = col3.text_input("Colonia", key="col_res")

            col1, col2 = st.columns(2)
            form_data['municipio_residencia'] = col1.text_input("Municipio", key="mun_res")
            form_data['estado_residencia'] = col2.text_input("Estado", key="est_res")

            form_data['nombre_propietario'] = st.text_input("Nombre de la casa de huésped o del propietario(si la residencia es distinta a la familiar)", key="prop")
            form_data['parentesco_propietario'] = st.text_input("Parentesco", key="parent_prop")
        else:
            form_data['calle_residencia'] = ""
            form_data['num_residencia'] = ""
            form_data['colonia_residencia'] = ""
            form_data['municipio_residencia'] = ""
            form_data['estado_residencia'] = ""
            form_data['nombre_propietario'] = ""
            form_data['parentesco_propietario'] = ""

    with st.expander("2. Información Sobre Gastos del Solicitante"):
        form_data['gastos_manutencion'] = st.number_input(
            "¿A cuánto ascienden sus gastos mensuales totales de manutención, incluyendo lo que paga de: alimentación, transporte, " \
            "vivienda, servicios medicos, libros y materiales escolares, entretenimiento, etc .? (por favor, no incluya los gastos " \
            "en colegiatura e inscripciones de la universidad):",
            min_value=0.0, 
            format="%.2f", 
            value=0.0
        )

        st.write("Si tiene gastos adicionales por concepto de servicios médicos especializados , indique la causa y el monto mensual.")
        col1, col2 = st.columns(2)
        form_data['gastos_medicos_causa'] = col1.text_input("Causa y detalle")
        form_data['gastos_medicos_monto'] = col2.number_input("Monto ($)", min_value=0.0, format="%.2f", value=0.0)

        st.write("Si renta cuarto o casa:")
        col1, col2 = st.columns(2)
        form_data['personas_comparte_renta'] = col1.number_input("Personas con quien comparte renta (No se cuente Ud.)", min_value=0, step=1, value=0)
        form_data['pago_renta_mensual'] = col2.number_input("¿Cuánto paga de renta mensualmente (anote solo lo que Ud. Aporta)?", min_value=0.0, format="%.2f", value=0.0)

        form_data['renta_vive_familiares'] = st.radio("¿Renta y vive con familiares?", ["Sí", "No"], horizontal=True, index=1, key="renta_fam")
        if form_data['renta_vive_familiares'] == "Sí":
            col1, col2 = st.columns(2)
            form_data['renta_personas_habitan'] = col1.number_input("¿Cuántas personas habitan la vivienda?", min_value=0, step=1, value=0)
            form_data['renta_parentesco_con_usted'] = col2.text_input("¿Que parentesco tiene con usted?")
        else:
            form_data['renta_personas_habitan'] = 0
            form_data['renta_parentesco_con_usted'] = ""

        form_data['medio_transporte'] = st.selectbox(
            "Medio de transporte:",
            ["Taxi", "Mototaxi", "Bicicleta", "Motocicleta", "Automóvil propio", "Otro"]
        )
        if form_data['medio_transporte'] == "Otro":
            form_data['medio_transporte'] = st.text_input("Especifique otro medio de transporte:")

        
        if form_data['medio_transporte'] in ["Motocicleta", "Automóvil propio"]:
            st.write("En caso de que el medio de traslado sea motocicleta o automóvil propio, indique marca, modelo y año:")
            col1, col2 = st.columns(2)
            form_data['vehiculo_marca'] = col1.text_input("Marca vehículo")
            form_data['vehiculo_modelo'] = col2.text_input("Modelo vehículo")
        
        st.write("Aparatos electrónicos que tiene para su uso personal. ")

        form_data['tiene_celular'] = st.radio("Celular:", ["Sí", "No"], index=0, horizontal=True)    
        if form_data['tiene_celular'] == "Sí":
            form_data['modelo_celular'] = st.text_input("Modelo de celular:")    
        form_data['otros_aparatos'] = st.multiselect("Otros aparatos:", [
            "Ninguno","Cámara fotográfica", "Reproductor de audio", "Tableta electrónica"
        ])


        form_data['esta_empleado'] = st.radio("¿Se encuentra empleado?", ["Sí", "No"], index=1, horizontal=True)
        if form_data['esta_empleado'] == "Sí":
            form_data['centro_trabajo'] = st.text_input("Nombre del centro de trabajo")
            form_data['ingreso_mensual_empleo'] = st.number_input("Ingreso mensual que percibe:", min_value=0.0, format="%.2f", value=0.0)
            form_data['domicilio_trabajo'] = st.text_input("Domicilio/teléfono del centro de trabajo")

        form_data['es_jefe_familia'] = st.radio("¿Jefe de familia?", ["Sí", "No"], index=1, horizontal=True)
        if form_data['es_jefe_familia'] == "Sí":
            form_data['personas_dependen_ud'] = st.number_input("¿Cuántas personas dependen de ti?", min_value=0, step=1, value=0)

    with st.expander("3. Medios para Estudiar"):
        form_data['medios_estudio'] = st.multiselect("Marque tantas opciones como sea necesario:",
            ["Computadora de escritorio", "Laptop", "Impresora", "DVD-CD/WR", 
                "Máquina de escribir", "Calculadora", "Escritorio/mesa de trabajo", 
                "Enciclopedias", "Libros Especializados"])
        
        form_data['tipo_internet'] = st.multiselect("Internet:", ["No tengo", "Telefonía", "Banda Ancha"])
        form_data['medio_faltante'] = st.text_area("¿Qué medio le hace falta?")

    with st.expander("4. Datos de la(s) Persona(s) de Quien(es) Depende Económicamente"):
        st.subheader("a) Datos de quien depende económicamente")
        
        col1, col2, col3 = st.columns(3)
        form_data['dep_ap_paterno'] = col1.text_input("Ap. Paterno", key="dep_ap_pat")
        form_data['dep_ap_materno'] = col2.text_input("Ap. Materno", key="dep_ap_mat")
        form_data['dep_nombres'] = col3.text_input("Nombre(s)", key="dep_nom")

        col1, col2, col3 = st.columns(3)
        form_data['dep_sexo'] = col1.radio("Sexo", ["Masculino", "Femenino"], horizontal=True, key="dep_sex")
        form_data['dep_celular'] = col2.text_input("Celular", key="dep_cel")
        form_data['dep_estado_civil'] = col3.selectbox("Estado Civil*", ["Soltero(a)", "Casado(a)", "Unión libre", "Divorciado(a)", "Separado(a)", "Viudo(a)"], key="dep_ecivil")

        col1, col2 = st.columns(2)
        form_data['dep_edad'] = col1.number_input("Edad", min_value=18, step=1, value=18, key="dep_ed")
        form_data['dep_tel_fijo'] = col2.text_input("Teléfono Fijo (lada)", key="dep_tel")
        
        form_data['dep_parentesco'] = st.text_input("Parentesco con usted", key="dep_parent")
        
        st.write("**Domicilio:**")
        col1, col2, col3 = st.columns(3)
        form_data['dep_calle'] = col1.text_input("Calle", key="dep_calle")
        form_data['dep_num'] = col2.text_input("No.", key="dep_num")
        form_data['dep_colonia'] = col3.text_input("Colonia", key="dep_col")
        
        col1, col2, col3 = st.columns(3)
        form_data['dep_municipio'] = col1.text_input("Municipio", key="dep_mun")
        form_data['dep_region'] = col2.text_input("Región", key="dep_reg")
        form_data['dep_estado'] = col3.text_input("Estado", key="dep_est")
        
        form_data['dep_escolaridad'] = st.selectbox("Grado de escolaridad", 
            ["Ninguna", "Primaria", "Secundaria", "Bachillerato", "Profesional", "Postgrado"], key="dep_esc")
        
        form_data['dep_tipo_trabajo'] = st.radio("Tipo trabajo:", ["Temporal", "Permanente"], horizontal=True, key="dep_trab")
        
        form_data['dep_ocupacion_tipo'] = st.selectbox("Ocupación:", [
            "Empleado de gobierno", "Empleado empresa privada", "Empleado empresa ejidal o comunal", 
            "Comerciante", "Labores del campo o de la pesca", "Jubilado o pensionado", "Otro"
        ], key="dep_ocup")
        
        if form_data['dep_ocupacion_tipo'] == "Otro":
            form_data['dep_ocupacion_especificar'] = st.text_input("Especifique:", key="dep_ocup_esp")
        else:
            form_data['dep_ocupacion_especificar'] = ""
        
        st.info("Si seleccionó comerciante:")
        col1, col2 = st.columns(2)
        form_data['dep_comerciante_negocio_propio'] = str(col1.checkbox("¿Tiene negocio propio?"))
        form_data['dep_comerciante_producto'] = col2.text_input("Tipo de producto", key="dep_prod")
        
        st.info("Si seleccionó jubilado/pensionado:")
        col1, col2 = st.columns(2)
        form_data['dep_jubilado_empresa'] = col1.text_input("Empresa que lo jubiló", key="dep_jub")
        form_data['dep_ocupacion_otro'] = col2.text_input("Otro", key="dep_otro")
        
        st.info("En caso de trabajar actualmente:")
        form_data['dep_empresa_nombre'] = st.text_input("Nombre empresa", key="dep_emp_nom")
        
        col1, col2 = st.columns(2)
        form_data['dep_empresa_area'] = col1.text_input("Área o Departamento", key="dep_area")
        form_data['dep_empresa_cargo'] = col2.text_input("Cargo", key="dep_cargo")
        
        col1, col2 = st.columns(2)
        form_data['dep_empresa_antiguedad'] = col1.text_input("Antigüedad", key="dep_antig")
        form_data['dep_empresa_telefono'] = col2.text_input("Teléfono (lada)", key="dep_tel_trab")
        
        st.write("**Domicilio trabajo:**")
        col1, col2, col3 = st.columns(3)
        form_data['dep_empresa_calle'] = col1.text_input("Calle", key="dep_emp_calle")
        form_data['dep_empresa_no'] = col2.text_input("No.", key="dep_emp_no")
        form_data['dep_empresa_colonia'] = col3.text_input("Colonia", key="dep_emp_col")
        
        col1, col2, col3 = st.columns(3)
        form_data['dep_empresa_localidad'] = col1.text_input("Localidad", key="dep_emp_loc")
        form_data['dep_empresa_municipio'] = col2.text_input("Municipio", key="dep_emp_mun")
        form_data['dep_empresa_region'] = col3.text_input("Región", key="dep_emp_reg")
        form_data['dep_empresa_estado'] = st.text_input("Estado", key="dep_emp_est")

        st.markdown("---")
        st.subheader("b) Datos de un tercero que apoya económicamente")
        st.warning("⚠️ Si el responsable es la misma persona de quien depende económicamente, pasar al punto 6.")
        col1, col2, col3 = st.columns(3)
        form_data['tercero_ap_paterno'] = col1.text_input("Ap. Paterno", key="terc_ap_pat")
        form_data['tercero_ap_materno'] = col2.text_input("Ap. Materno", key="terc_ap_mat")
        form_data['tercero_nombres'] = col3.text_input("Nombre(s)", key="terc_nom")
        
        col1, col2, col3 = st.columns(3)
        form_data['tercero_parentesco'] = col1.text_input("Parentesco", key="terc_par")
        form_data['tercero_estado_civil'] = col2.text_input("Estado Civil", key="terc_ecivil")
        form_data['tercero_edad'] = col3.number_input("Edad", min_value=18, step=1, value=18, key="terc_edad")
        
        col1, col2 = st.columns(2)
        form_data['tercero_tel_fijo'] = col1.text_input("Teléfono fijo", key="terc_tel")
        form_data['tercero_celular'] = col2.text_input("Celular", key="terc_cel")
        
        form_data['tercero_ocupacion'] = st.text_input("Ocupación", key="terc_ocup")


    with st.expander("5. Datos del Responsable"):
        st.warning("⚠️ Si el responsable es la misma persona de quien depende económicamente, pasar al punto 6.")        
        col1, col2, col3 = st.columns(3)
        form_data['resp_ap_paterno'] = col1.text_input("Ap. Paterno", key="resp_ap_pat")
        form_data['resp_ap_materno'] = col2.text_input("Ap. Materno", key="resp_ap_mat")
        form_data['resp_nombres'] = col3.text_input("Nombre(s)", key="resp_nom")
        
        col1, col2, col3 = st.columns(3)
        form_data['resp_parentesco'] = col1.text_input("Parentesco", key="resp_par")
        form_data['resp_estado_civil'] = col2.text_input("Estado Civil", key="resp_ecivil")
        form_data['resp_sexo'] = col3.radio("Sexo", ["Masculino", "Femenino"], horizontal=True, key="resp_sex")
        
        col1, col2, col3 = st.columns(3)
        form_data['resp_edad'] = col1.number_input("Edad", min_value=18, step=1, value=18, key="resp_edad")
        form_data['resp_tel_fijo'] = col2.text_input("Teléfono fijo", key="resp_tel")
        form_data['resp_celular'] = col3.text_input("Celular", key="resp_cel")
        
        st.write("**Domicilio:**")
        col1, col2, col3 = st.columns(3)
        form_data['resp_calle'] = col1.text_input("Calle", key="resp_calle")
        form_data['resp_num'] = col2.text_input("No.", key="resp_num")
        form_data['resp_colonia'] = col3.text_input("Colonia", key="resp_col")
        
        col1, col2, col3 = st.columns(3)
        form_data['resp_municipio'] = col1.text_input("Municipio", key="resp_mun")
        form_data['resp_region'] = col2.text_input("Región", key="resp_reg")
        form_data['resp_estado'] = col3.text_input("Estado", key="resp_est")
        
        form_data['resp_escolaridad'] = st.selectbox("Grado de escolaridad", 
            ["Ninguna", "Primaria", "Secundaria", "Bachillerato", "Profesional", "Postgrado"], key="resp_esc")
        
        form_data['resp_tipo_trabajo'] = st.radio("Tipo trabajo:", ["Temporal", "Permanente"], horizontal=True, key="resp_tipo")
        
        form_data['resp_ocupacion_tipo'] = st.selectbox("Ocupación:", [
            "Empleado de gobierno", "Empleado empresa privada", "Empleado empresa ejidal o comunal", 
            "Comerciante", "Labores del campo o de la pesca", "Jubilado o pensionado", "Otro"
        ], key="resp_ocup")
        
        if form_data['resp_ocupacion_tipo'] == "Otro":
            form_data['resp_ocupacion_especificar'] = st.text_input("Especifique:", key="resp_ocup_esp")
        else:
            form_data['resp_ocupacion_especificar'] = ""
        
        st.info("Si seleccionó comerciante:")
        col1, col2 = st.columns(2)
        form_data['resp_comerciante_negocio_propio'] = str(col1.checkbox("¿Tiene negocio propio?", key="resp_negocio"))
        form_data['resp_comerciante_producto'] = col2.text_input("Tipo de producto", key="resp_prod")
        
        st.info("Si seleccionó jubilado/pensionado:")
        col1, col2 = st.columns(2)
        form_data['resp_jubilado_empresa'] = col1.text_input("Empresa que lo jubiló", key="resp_jub")
        form_data['resp_ocupacion_otro'] = col2.text_input("Otro", key="resp_otro")
        
        st.info("Si trabaja actualmente:")
        form_data['resp_empresa_nombre'] = st.text_input("Nombre empresa", key="resp_emp_nom")
        
        col1, col2 = st.columns(2)
        form_data['resp_empresa_area'] = col1.text_input("Área", key="resp_area")
        form_data['resp_empresa_cargo'] = col2.text_input("Cargo", key="resp_cargo")
        
        col1, col2 = st.columns(2)
        form_data['resp_empresa_antiguedad'] = col1.text_input("Antigüedad", key="resp_antig")
        form_data['resp_empresa_telefono'] = col2.text_input("Tel trabajo", key="resp_tel_trab")
        
        st.write("**Domicilio trabajo:**")
        col1, col2, col3 = st.columns(3)
        form_data['resp_empresa_calle'] = col1.text_input("Calle", key="resp_emp_calle")
        form_data['resp_empresa_no'] = col2.text_input("No.", key="resp_emp_no")
        form_data['resp_empresa_colonia'] = col3.text_input("Colonia", key="resp_emp_col")
        
        col1, col2, col3 = st.columns(3)
        form_data['resp_empresa_localidad'] = col1.text_input("Localidad", key="resp_emp_loc")
        form_data['resp_empresa_municipio'] = col2.text_input("Municipio", key="resp_emp_mun")
        form_data['resp_empresa_region'] = col3.text_input("Región", key="resp_emp_reg")
        form_data['resp_empresa_estado'] = st.text_input("Estado", key="resp_emp_est")

    with st.expander("6. Ingreso Familiar Mensual"):
        form_data['personas_trabajan'] = st.number_input("Número de personas que trabajan", min_value=0, step=1)
        
        st.subheader("Ingreso mensual de la familia:")
        col1, col2 = st.columns(2)
        form_data['ingreso_padre'] = col1.number_input("Padre ($)", min_value=0.0, format="%.2f", key="ing_padre")
        form_data['ingreso_madre'] = col2.number_input("Madre ($)", min_value=0.0, format="%.2f", key="ing_madre")
        
        col1, col2 = st.columns(2)
        form_data['espec_otros'] = col1.text_input("Otros (Especifique):")
        form_data['ingreso_otros'] = col2.number_input("Otros ($)", min_value=0.0, format="%.2f", key="ing_otros")
        
        form_data['apoyo_gobierno'] = st.radio("**¿Recibe apoyo tu familia por parte del Gobierno?**", ["Sí", "No"], index=1, horizontal=True)
        if form_data['apoyo_gobierno'] == "Sí":
            form_data['tipo_apoyo_gobierno'] = st.multiselect("Indica cual:", ["PROSPERA", "PROCAMPO", "PROGRESA"])
            form_data['folio_apoyo'] = st.text_input("Número de Folio:")
            form_data['monto_apoyo'] = st.number_input("Monto ($)", min_value=0.0, format="%.2f", key="monto_apo")
        else:
            form_data['tipo_apoyo_gobierno'] = []
            form_data['folio_apoyo'] = ""
            form_data['monto_apoyo'] = 0.0
        
        st.markdown("---")
        form_data['apoyo_privado'] = st.text_input("Iniciativa privada:")
        form_data['monto_apoyo_privado'] = st.number_input("Monto ($)", min_value=0.0, format="%.2f", key="monto_priv")
        
        st.markdown("---")
        form_data['total_dependientes_ingreso'] = st.number_input("Personas que dependen del ingreso:", min_value=1, step=1)
        
        # 💰 CÁLCULO AUTOMÁTICO DEL INGRESO TOTAL
        ingreso_calculado = (
            form_data['ingreso_padre'] + 
            form_data['ingreso_madre'] + 
            form_data['ingreso_otros'] + 
            form_data['monto_apoyo'] + 
            form_data['monto_apoyo_privado']
        )
        
        st.info(f"💰 **Ingreso mensual total calculado: ${ingreso_calculado:,.2f}**")
        form_data['ingreso_total_mensual'] = ingreso_calculado

    with st.expander("7. Gasto Familiar Mensual (Sin incluir los del solicitante)"):
        st.write("**Pago de servicios**")
        col1, col2, col3, col4 = st.columns(4)
        form_data['gasto_agua'] = col1.number_input("Agua ($)", min_value=0.0, format="%.2f", key="gasto_agua")
        form_data['gasto_luz'] = col2.number_input("Luz ($)", min_value=0.0, format="%.2f", key="gasto_luz")
        form_data['gasto_telefono'] = col3.number_input("Teléfono ($)", min_value=0.0, format="%.2f", key="gasto_tel")
        form_data['gasto_gas'] = col4.number_input("Gas ($)", min_value=0.0, format="%.2f", key="gasto_gas")

        col1, col2, col3, col4 = st.columns(4)
        form_data['gasto_educacion'] = col1.number_input("Educación ($)", min_value=0.0, format="%.2f", key="gasto_edu")
        form_data['gasto_transporte'] = col2.number_input("Transporte ($)", min_value=0.0, format="%.2f", key="gasto_trans")
        form_data['gasto_renta'] = col3.number_input("Renta ($)", min_value=0.0, format="%.2f", key="gasto_renta")
        form_data['gasto_tv_cable'] = col4.number_input("Televisión por cable ($)", min_value=0.0, format="%.2f", key="gasto_tv")
        
        form_data['gasto_internet'] = st.number_input("Internet ($)", min_value=0.0, format="%.2f", key="gasto_internet")

        col1, col2 = st.columns(2)
        form_data['gasto_otros_tipo'] = col1.text_input("Otros (especifique):", key="gasto_tipo")
        form_data['gasto_otros_monto'] = col2.number_input("Monto ($)", min_value=0.0, format="%.2f", key="gasto_monto")

        st.markdown("---")
        st.write("**Otros gastos**")
        col1, col2, col3, col4 = st.columns(4)
        form_data['gasto_alimentacion'] = col1.number_input("Alimentación ($)", min_value=0.0, format="%.2f", key="gasto_alim")
        form_data['gasto_vestido'] = col2.number_input("Vestido ($)", min_value=0.0, format="%.2f", key="gasto_vest")
        form_data['gasto_medico'] = col3.number_input("Servicios médicos o medicamentos ($)", min_value=0.0, format="%.2f", key="gasto_med")
        form_data['gasto_diversion'] = col4.number_input("Diversión ($)", min_value=0.0, format="%.2f", key="gasto_div")
        
        col1, col2 = st.columns(2)
        form_data['gasto_otros_varios_tipo'] = col1.text_input("Otros gastos (especifique):", key="gasto_var_tipo")
        form_data['gasto_otros_varios_monto'] = col2.number_input("Monto ($)", min_value=0.0, format="%.2f", key="gasto_var_monto")
        
        st.markdown("---")
        
        # 💸 CÁLCULO AUTOMÁTICO DEL GASTO TOTAL
        gasto_calculado = (
            # Servicios
            form_data['gasto_agua'] +
            form_data['gasto_luz'] +
            form_data['gasto_telefono'] +
            form_data['gasto_gas'] +
            form_data['gasto_educacion'] +
            form_data['gasto_transporte'] +
            form_data['gasto_renta'] +
            form_data['gasto_tv_cable'] +
            form_data['gasto_internet'] +
            form_data['gasto_otros_monto'] +
            # Otros gastos
            form_data['gasto_alimentacion'] +
            form_data['gasto_vestido'] +
            form_data['gasto_medico'] +
            form_data['gasto_diversion'] +
            form_data['gasto_otros_varios_monto']
        )
        
        st.success(f"💸 **Gasto mensual total calculado: ${gasto_calculado:,.2f}**")
        form_data['gasto_total'] = gasto_calculado
        
        # 📊 ANÁLISIS DE BALANCE (OPCIONAL)
        # Si ya calculaste el ingreso total en la sección anterior, puedes mostrar un análisis
        if 'ingreso_total_mensual' in form_data and form_data['ingreso_total_mensual'] > 0:
            st.markdown("---")
            st.write("### 📊 Análisis Financiero")
            
            ingreso = form_data['ingreso_total_mensual']
            gasto = form_data['gasto_total']
            balance = ingreso - gasto
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("💰 Ingreso Total", f"${ingreso:,.2f}")
            
            with col2:
                st.metric("💸 Gasto Total", f"${gasto:,.2f}")
            
            with col3:
                if balance >= 0:
                    st.metric("✅ Balance", f"${balance:,.2f}", delta="Positivo", delta_color="normal")
                else:
                    st.metric("⚠️ Balance", f"${balance:,.2f}", delta="Negativo", delta_color="inverse")
            
            # Mensaje según el balance
            if balance < 0:
                st.error(f"⚠️ Los gastos exceden los ingresos por ${abs(balance):,.2f}")
            elif balance == 0:
                st.warning("⚖️ Los ingresos y gastos están equilibrados")
            else:
                porcentaje_ahorro = (balance / ingreso) * 100
                st.success(f"✅ Hay un excedente de ${balance:,.2f} ({porcentaje_ahorro:.1f}% del ingreso)")

    with st.expander("8. Datos de Personas que Dependen Económicamente"):
        num_hermanos = st.number_input(
            "Número de hermanos total:", 
            min_value=0, 
            step=1, 
            value=0,  # Valor por defecto
            key="num_hermanos_input"
        )
        
        form_data['num_hermanos'] = num_hermanos

        st.warning("Instrucciones: Llene la siguiente tabla con los datos de las personas que dependen del ingreso familiar antes mencionado. " \
        "Sin incluir los del solicitante y sin incluir al que aporta el ingreso.")

        tabla_num_dependientes = st.number_input(
            "Número de dependientes:", 
            min_value=0, 
            step=1, 
            value=0,  # Valor por defecto
        )
        
        dependientes_data = []
        
        if tabla_num_dependientes == 0:
            st.caption("Sin dependientes registrados.")
        
        for i in range(1, tabla_num_dependientes + 1):
            st.markdown(f"---")
            st.markdown(f"**Dependiente {i}**")
            col1, col2, col3, col4 = st.columns(4)
            
            nombre = col1.text_input("Nombre", key=f"dep_nom_{i}")
            edad = col2.number_input("Edad", min_value=0, step=1, key=f"dep_edad_{i}")
            parentesco = col3.text_input("Parentesco", key=f"dep_par_{i}")
            comprobante = col4.selectbox("Comprobante", ["Comprobante de estudios", "Credencial de elector", "Acta de nacimiento", "Otro"], key=f"dep_comp_{i}")
            
            if nombre:
                dependientes_data.append({
                    "nombre": nombre,
                    "edad": edad,
                    "parentesco": parentesco,
                    "comprobante": comprobante
                })
        
        form_data['dependientes_data'] = dependientes_data

    with st.expander("9. Información Socio-Económica Adicional"):
        form_data['casa_familiar_es'] = st.radio("La casa familiar es:", ["Propia", "Alquilada", "Prestada"], horizontal=True)
        st.write("**Material con el que esta construida la casa**")
        col1, col2, col3 = st.columns(3)
        mat_paredes_opciones = ["Adobe", "Lámina", "Madera", "Concreto", "Otros"]
        mat_paredes_select = col1.selectbox("Paredes", mat_paredes_opciones)
        
        if mat_paredes_select == "Otros":
            form_data['mat_paredes'] = col1.text_input("Especifique paredes:", key="mat_par_otros")
        else:
            form_data['mat_paredes'] = mat_paredes_select
            
        form_data['mat_piso'] = col2.text_input("Material del piso")
        form_data['mat_techo'] = col3.text_input("Material del techo")

        form_data['tipo_vivienda'] = st.radio("**Tipo de vivienda:**", ["Casa sola", "Vecindad", "Departamento", "Condominio"], horizontal=True)

        servicios_pub = st.multiselect("**Servicios públicos:**", [
            "Alumbrado Público", "Pavimentación", "Drenaje", "Otros"
        ])
        form_data['servicios_publicos'] = servicios_pub
        
        if "Otros" in servicios_pub:
            form_data['servicios_publicos_otros'] = st.text_input("Otros servicios (especifica):", key="serv_pub_otros")
        else:
            form_data['servicios_publicos_otros'] = ""
        
        servicios_viv = st.multiselect("**Servicios con los que cuenta la vivienda:**", [
            "Teléfono", "Televisión por cable o Sky", "Agua", "Luz", "Drenaje", "Otros"
        ])
        form_data['servicios_vivienda'] = servicios_viv
        
        if "Otros" in servicios_viv:
            form_data['servicios_vivienda_otros'] = st.text_input("Otros servicios vivienda:", key="serv_viv_otros")
        else:
            form_data['servicios_vivienda_otros'] = ""

        form_data['electrodomesticos'] = st.multiselect("**La casa familiar cuenta con:**", [
            "Calentador de gas", "Aire acondicionado", "Estufa de gas", "Lavadora de ropa", 
            "Refrigerador", "Horno de Microondas", "Televisor", "DVD/Blu-ray", 
            "Equipo de sonido", "Aspiradora", "Computadora de escritorio", "Videocámara", 
            "Podadora", "Laptop", "Videojuegos"
        ])

        form_data['personas_habitan_total'] = st.number_input("No. TOTAL de personas que habitan:", min_value=1, step=1)
        
        st.write("**Espacios con los que cuenta la vivienda:**")
        col1, col2, col3, col4 = st.columns(4)
        form_data['num_cuartos'] = col1.number_input("Cuartos", min_value=0, step=1)
        form_data['num_banios'] = col2.number_input("Baños Totales", min_value=0, step=1)
        form_data['num_banios_completos'] = col3.number_input("Baños Completos", min_value=0, step=1)
        form_data['num_banios_medios'] = col4.number_input("Medios Baños", min_value=0, step=1)
        
        st.write("**Tipo de cocina (indique cantidad):**")
        cocina_final = []
        col1, col2, col3 = st.columns(3)
        
        cant_integral = col1.number_input("Integral", min_value=0, step=1, key="coc_int_num")
        if cant_integral > 0:
            cocina_final.append(f"Integral: {cant_integral}")
            
        cant_trad = col2.number_input("Tradicional", min_value=0, step=1, key="coc_trad_num")
        if cant_trad > 0:
            cocina_final.append(f"Tradicional: {cant_trad}")
            
        cant_rural = col3.number_input("Rural (Fogón)", min_value=0, step=1, key="coc_rural_num")
        if cant_rural > 0:
            cocina_final.append(f"Rural: {cant_rural}")
            
        form_data['tipo_cocina'] = cocina_final
        
        st.markdown("---")
        
        espacios_lista = [
            "Comedor (Aparte de la cocina)", "Sala", "Biblioteca", "Terraza", 
            "Ante-comedor", "Cuarto de Estudio", "Patio", "Cochera", "Cuarto de servicio"
        ]
        
        espacios_finales = []
        cols = st.columns(3)
        
        for i, espacio in enumerate(espacios_lista):
            with cols[i % 3]:
                cantidad = st.number_input(
                    f"{espacio}", 
                    min_value=0, 
                    step=1, 
                    value=0, 
                    key=f"num_esp_{i}"
                )
                
                if cantidad > 0:
                    espacios_finales.append(f"{espacio}: {cantidad}")
        
        otro_espacio = st.text_input("Otro espacio (especifique):", key="espacio_otros")
        if otro_espacio:
            cant_otro = st.number_input(f"Cantidad de '{otro_espacio}'", min_value=0, step=1, key="cant_otro_esp")
            if cant_otro > 0:
                espacios_finales.append(f"{otro_espacio}: {cant_otro}")
        
        form_data['espacios_vivienda'] = espacios_finales
        form_data['espacios_vivienda_cantidad'] = ""  # Campo legacy
        
        form_data['num_focos'] = st.select_slider("Focos:", 
            options=["3 o menos", "4 a 8", "9 a 13", "14 a 18", "19 a 23", "24 o más"])
        
        form_data['tiene_automovil'] = st.radio("¿Cuenta con automóvil?", ["Sí", "No"], index=1, horizontal=True)
        if form_data['tiene_automovil'] == "Sí":
            col1, col2, col3 = st.columns(3)
            form_data['auto_marca'] = col1.text_input("Marca", key="auto_mar")
            form_data['auto_modelo'] = col2.text_input("Modelo", key="auto_mod")
            form_data['auto_anio'] = col3.number_input("Año", min_value=1900, max_value=9999, step=1, value=2020)
        else:
            form_data['auto_marca'] = ""
            form_data['auto_modelo'] = ""
            form_data['auto_anio'] = 0

        st.info("En caso de que la persona de quien depende económicamente sea productor agropecuario," \
        "especifique tipo de cultivo y/o tipo de ganado:")

        col1, col2 = st.columns(2)
        form_data['dep_tiene_rancho'] = str(col1.checkbox("Rancho(s)", key="dep_rancho"))
        form_data['dep_tiene_parcela'] = str(col2.checkbox("Parcela(s)", key="dep_parcela"))
        if form_data['dep_tiene_rancho'] == "Sí" or form_data['dep_tiene_parcela'] == "Sí":
            form_data['implementos_agricolas'] = st.text_input("Implementos agrícolas  (Ejemplo: Tractor, vertedera, arado, rastra, etc.):", key="imp_agro")

        st.write("**Otros bienes, patrimonio familiar**")
        
        col1, col2, col3, col4 = st.columns(4)
        form_data['dep_tiene_ganado'] = str(col1.checkbox("Ganado", key="tiene_ganado"))
        form_data['dep_tiene_terrenos'] = str(col2.checkbox("Terreno(s)", key="tiene_terrenos"))
        form_data['dep_tiene_casas'] = str(col3.checkbox("Casa(s)", key="tiene_casas"))
        form_data['dep_tiene_departamentos'] = str(col4.checkbox("Departamento(s)", key="tiene_deptos"))
        
        #col1, col2 = st.columns(2)
        #form_data['dep_num_terrenos'] = col2.number_input("Núm. terrenos", min_value=0, step=1, key="num_ter")
        
        #col1, col2 = st.columns(2)
        #form_data['dep_num_casas'] = col1.number_input("Núm. casas", min_value=0, step=1, key="num_cas")
        #form_data['dep_num_departamentos'] = col2.number_input("Núm. departamentos", min_value=0, step=1, key="num_deps")

        #col1, col2 = st.columns(2)
        #form_data['dep_tipo_cultivo'] = col1.text_input("Tipo de cultivo", key="cult")
        #form_data['dep_tipo_ganado'] = col2.text_input("Tipo de ganado", key="gan")
        
        col1, col2 = st.columns(2)
        form_data['dep_tiene_negocio'] = col1.text_input("Negocio(s):", key="negocios")
        form_data['dep_tipo_negocio'] = col2.text_input("Tipo de Negocio", key="tipo_neg")

        form_data['dep_otros_bienes_especificar'] = st.text_input("Otros (especifique):", key="otros_bienes")

        st.markdown("---")
        st.write("Servicios de asistencia médica que reciben los integrantes de la familia:")
        col1, col2, col3 = st.columns(3)
        form_data['dep_asistencia_imss'] = str(col1.checkbox("IMSS", key="asist_imss"))
        form_data['dep_asistencia_issste'] = str(col2.checkbox("ISSSTE", key="asist_issste"))
        form_data['dep_asistencia_pemex'] = str(col3.checkbox("PEMEX", key="asist_pemex"))
        
        col1, col2, col3 = st.columns(3)
        form_data['dep_asistencia_ssa'] = str(col1.checkbox("SSA", key="asist_ssa"))
        form_data['dep_asistencia_particulares'] = str(col2.checkbox("Particulares", key="asist_part"))
        form_data['dep_asistencia_otros'] = col3.text_input("Otros (especifique)", key="asist_otros")
        
        st.write("**¿Cuenta con apoyo de alguna dependencia o empresa para realizar sus estudios?**")
        col1, col2 = st.columns(2)
        form_data['apoyo_estudios_economico'] = str(col1.checkbox("Económico"))
        form_data['apoyo_estudios_en_especie'] = str(col2.checkbox("En especie"))
        
        if form_data['apoyo_estudios_en_especie'] == "True":
            form_data['apoyo_estudios_especie_especificar'] = st.text_input("Especifique:", key="esp_esp")
        else:
            form_data['apoyo_estudios_especie_especificar'] = ""

        col1, col2 = st.columns(2)
        form_data['apoyo_estudios_monto'] = col1.number_input("Monto ($)", min_value=0.0, format="%.2f", key="apo_monto")
        form_data['apoyo_estudios_periodo'] = col2.text_input("Periodo de apoyo:", key="apo_per")
        
        form_data['apoyo_estudios_dependencia'] = st.text_input("Dependencia/Empresa:", key="apo_dep")

        
        # Campo faltante
        #form_data['dep_es_productor_agropecuario'] = "Sí" if (form_data['dep_tipo_cultivo'] or form_data['dep_tipo_ganado']) else "No"
        
    st.markdown("---")
    st.subheader("📎 Documentos")

    files_dict = {}
    files_dict['comprobante_ingresos'] = st.file_uploader("Ingresos", accept_multiple_files=True, key="doc1")
    files_dict['recibo_agua'] = st.file_uploader("Agua", key="doc2")
    files_dict['recibo_luz'] = st.file_uploader("Luz", key="doc3")
    files_dict['recibo_telefono'] = st.file_uploader("Teléfono", key="doc4")
    files_dict['recibo_prospera'] = st.file_uploader("Copia del último recibo de apoyos de la familia del programa PROSPERA (en caso de pertenecer al programa).", key="doc5")
    files_dict['comprobante_dependientes'] = st.file_uploader("Dependientes", accept_multiple_files=True, key="doc6")
    files_dict['croquis'] = st.file_uploader("Croquis", accept_multiple_files=True, key="doc7")

    st.markdown("---")
    
    st.info("La informacion registrada en este formato es unica y exclusivamente para el fin del tramite y estadisticas de " \
    "NOVAUNIVERSITAS, sus datos personales estan protegidos y son de indole confidencial de acuerdo al articulo 6, 7 y 10 " \
    "de la Ley de Proteccion de Datos Personales del Estado de Oaxaca.")
    
    confirmacion = st.checkbox("✅ Declaro que los datos aquí asentados son veridicos, estando en conocimiento de que la falsedad " \
    "de los mismos es motivo de perdida temporal o definitiva del derecho a beca.", value=False)
    
    if not confirmacion:
        st.warning("⚠️ Marca la casilla de confirmación")
    
    submitted = st.button("📤 Enviar Estudio", type="primary", use_container_width=True)

    if submitted:
        if not confirmacion:
            st.error("❌ Debes marcar la casilla de confirmación")
            st.stop()
        
        required_fields = {
            'apellido_paterno': 'Apellido Paterno',
            'apellido_materno': 'Apellido Materno', 
            'nombres': 'Nombres',
            'carrera': 'Carrera',
            'edad': 'Edad',
            'sexo': 'Sexo',
            'estado_civil': 'Estado Civil',
            'carrera': 'Carrera',
            'semestre': 'Semestre',
            'grupo': 'Grupo',
            'telefono_celular': 'Teléfono Celular',
            'otro_idioma': 'Otro Idioma',
            'residencia_distinta': 'Residencia Distinta',
            'gastos_manutencion': 'Gastos de manutención',
            'renta_vive_familiares': '¿Vive con familiares?',
            'medio_transporte': 'Medio de transporte',
            'tiene_celular': '¿Tiene celular?',
            'esta_empleado': '¿Se encuentra empleado?',
            'es_jefe_familia': '¿Jefe de familia?',
            'medios_estudio': 'Medios para estudiar',
            'tipo_internet': 'Tipo de internet',
            'medio_faltante': '¿Qué medio le hace falta?',
            'dep_ap_paterno': 'Apellido Paterno de quien depende económicamente',
            'dep_ap_materno': 'Apellido Materno de quien depende económicamente',
            'dep_nombres': 'Nombre(s) de quien depende económicamente',
            'dep_parentesco': 'Parentesco con quien depende económicamente',
            'dep_sexo': 'Sexo de quien depende económicamente',
            'dep_celular': 'Celular de quien depende económicamente',
            'dep_estado_civil': 'Estado Civil de quien depende económicamente',
            'dep_edad': 'Edad de quien depende económicamente',
            'dep_parentesco': 'Parentesco con usted',
            'dep_calle': 'Calle de quien depende económicamente',
            'dep_num': 'Número de quien depende económicamente',
            'dep_colonia': 'Colonia de quien depende económicamente',
            'dep_municipio': 'Municipio de quien depende económicamente',
            'dep_region': 'Región de quien depende económicamente',
            'dep_estado': 'Estado de quien depende económicamente',
            'dep_escolaridad': 'Escolaridad de quien depende económicamente',
            'dep_tipo_trabajo': 'Tipo de trabajo de quien depende económicamente',
            'dep_ocupacion_tipo': 'Ocupación de quien depende económicamente',
            'personas_trabajan': 'Número de personas que trabajan',
            'apoyo_gobierno': '¿Recibe apoyo del Gobierno?',
            'total_dependientes_ingreso': 'Personas que dependen del ingreso',
            'ingreso_total_mensual': 'Ingreso mensual total',
            'gasto_total': 'Gasto mensual total',
            'casa_familiar_es': 'La casa familiar es',
            'mat_piso': 'Material de piso',
            'mat_techo': 'Material de techo',
            'tipo_vivienda': 'Tipo de vivienda',
            'servicios_publicos': 'Servicios públicos',
            'servicios_vivienda': 'Servicios vivienda',
            'electrodomesticos': 'Electrodomésticos',
            'personas_habitan_total': 'Número total de personas que habitan',
            'tiene_automovil': '¿Cuenta con automóvil?',
            'num_focos': 'Número de focos',
            
        }
        
        missing_fields = []
        for field, label in required_fields.items():
            if not form_data.get(field) or str(form_data[field]).strip() == "":
                missing_fields.append(label)
        
        if missing_fields:
            st.error(
                "❌ No se pudo enviar. Campos obligatorios faltantes:\n"
                + "\n".join(f"• {f}" for f in missing_fields)
            )
            return

        files_saved = 0
        total_files = sum(1 if isinstance(f, list) else (1 if f else 0) for f in files_dict.values()) + sum(len(f) if isinstance(f, list) else 0 for f in files_dict.values())
        
        if total_files > 0:
            files_saved = process_uploaded_files(matricula, files_dict)
            st.info(f"📁 {files_saved}/{total_files} archivos guardados")
        
        validated_data = validate_form_data(form_data)
        result = save_socioeconomic_study(matricula, validated_data)

        # Manejo de resultado con o sin error
        if isinstance(result, tuple):  # Si devuelve (False, error_message)
            success, error_msg = result
        else:  # Si devuelve True
            success = result
            error_msg = "Error desconocido"

        if success:
            st.success("✅ ¡Estudio enviado correctamente!")
            st.balloons()
            if st.button("🔙 Volver al Dashboard"):
                st.switch_page("pages/dashboard.py")
        else:
            st.error(f"❌ Error al guardar el estudio")
            with st.expander("🔍 Detalles del error (para depuración)", expanded=True):
                st.code(error_msg, language="text")
                st.warning("Copia este error y envíalo para soporte técnico")
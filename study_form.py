# study_form.py
import streamlit as st
import os
import json
from database import save_socioeconomic_study, save_uploaded_file, get_student_status

def validate_and_convert_numeric(value, field_name):
    """Valida y convierte valores numéricos."""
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
    """Valida y corrige todos los datos del formulario."""
    validated_data = {}
    
    # Campos de texto - limpiar espacios
    text_fields = [
        'solicita_beca_alimentaria', 'apellido_paterno', 'apellido_materno', 'nombres',
        'sexo', 'estado_civil', 'carrera', 'grupo', 'telefono_celular', 'otro_idioma',
        'residencia_distinta', 'calle_residencia', 'num_residencia', 'colonia_residencia',
        'municipio_residencia', 'estado_residencia', 'nombre_propietario', 'parentesco_propietario',
        'gastos_medicos_causa', 'parentesco_con_familiares', 'medio_transporte',
        'vehiculo_marca', 'vehiculo_modelo', 'tiene_celular', 'marca_celular', 'modelo_celular',
        'esta_empleado', 'centro_trabajo', 'domicilio_trabajo', 'es_jefe_familia',
        'tipo_internet', 'medio_faltante', 'dep_ap_paterno', 'dep_ap_materno', 'dep_nombres',
        'dep_sexo', 'dep_estado_civil', 'dep_parentesco', 'dep_tel_fijo', 'dep_tel_celular',
        'dep_calle', 'dep_num', 'dep_colonia', 'dep_municipio', 'dep_estado', 'dep_region',
        'dep_escolaridad', 'dep_tipo_trabajo', 'dep_ocupacion_tipo', 'dep_comerciante_negocio_propio',
        'dep_comerciante_producto', 'dep_jubilado_empresa', 'dep_ocupacion_otro',
        'dep_empresa_nombre', 'dep_empresa_area', 'dep_empresa_cargo',
        'tercero_ap_paterno', 'tercero_ap_materno', 'tercero_nombres', 'tercero_parentesco',
        'tercero_tel_fijo', 'tercero_tel_celular', 'tercero_ocupacion',
        'resp_ap_paterno', 'resp_ap_materno', 'resp_nombres',
        'apoyo_gobierno', 'folio_apoyo', 'casa_familiar_es', 'tipo_vivienda',
        'mat_paredes', 'mat_piso', 'mat_techo', 'num_focos', 'tiene_automovil',
        'auto_marca', 'auto_modelo'
    ]
    
    for field in text_fields:
        value = form_data.get(field, "")
        validated_data[field] = str(value).strip() if value else ""
    
    # Campos numéricos enteros
    integer_fields = [
        'edad', 'semestre', 'personas_comparte_renta', 'personas_habitan_vivienda',
        'vehiculo_anio', 'personas_dependen_ud', 'dep_edad', 'tercero_edad',
        'personas_trabajan', 'total_dependientes_ingreso', 'num_cuartos',
        'num_banios_completos', 'num_banios_medios', 'auto_anio'
    ]
    
    for field in integer_fields:
        value = form_data.get(field, 0)
        validated_data[field] = int(validate_and_convert_numeric(value, field))
    
    # Campos numéricos decimales (dinero)
    decimal_fields = [
        'gastos_manutencion', 'gastos_medicos_monto', 'pago_renta_mensual',
        'ingreso_mensual_empleo', 'ingreso_padre', 'ingreso_madre', 'monto_apoyo',
        'ingreso_total_mensual', 'gasto_agua', 'gasto_luz', 'gasto_telefono',
        'gasto_gas', 'gasto_alimentacion', 'gasto_vestido', 'gasto_medico',
        'gasto_diversion', 'gasto_total'
    ]
    
    for field in decimal_fields:
        value = form_data.get(field, 0)
        validated_data[field] = validate_and_convert_numeric(value, field)
    
    # Campos JSON (listas convertidas a JSON)
    json_fields = [
        'otros_aparatos', 'medios_estudio', 'tipo_apoyo_gobierno',
        'servicios_publicos', 'servicios_vivienda', 'electrodomesticos', 'dependientes_data'
    ]
    
    for field in json_fields:
        value = form_data.get(field, [])
        if isinstance(value, str):
            try:
                # Si ya es JSON, verificar que sea válido
                json.loads(value)
                validated_data[field] = value
            except:
                validated_data[field] = "[]"  # JSON vacío válido
        elif isinstance(value, list):
            validated_data[field] = json.dumps(value)
        else:
            validated_data[field] = "[]"
    
    return validated_data

def save_file_to_disk(uploaded_file, matricula, category):
    """Guarda un archivo al disco y retorna la ruta."""
    # Crear directorio si no existe
    upload_dir = f"uploads/{matricula}"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    # Generar nombre único para evitar conflictos
    file_extension = os.path.splitext(uploaded_file.name)[1]
    safe_filename = f"{category}_{uploaded_file.name}"
    file_path = os.path.join(upload_dir, safe_filename)
    
    # Guardar archivo físicamente
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return file_path

def process_uploaded_files(matricula, files_dict):
    """Procesa y guarda todos los archivos subidos."""
    saved_files = []
    
    for category, files in files_dict.items():
        if files:  # Si hay archivos en esta categoría
            if isinstance(files, list):
                # Múltiples archivos
                for file in files:
                    try:
                        file_path = save_file_to_disk(file, matricula, category)
                        # Guardar en base de datos
                        if save_uploaded_file(matricula, file.name, file.type, file_path):
                            saved_files.append(file.name)
                    except Exception as e:
                        st.error(f"Error guardando {file.name}: {e}")
            else:
                # Un solo archivo
                try:
                    file_path = save_file_to_disk(files, matricula, category)
                    if save_uploaded_file(matricula, files.name, files.type, file_path):
                        saved_files.append(files.name)
                except Exception as e:
                    st.error(f"Error guardando {files.name}: {e}")
    
    return len(saved_files)

def show_socioeconomic_form():
    # Verificar si ya tiene estudio enviado
    matricula = st.session_state['matricula']
    status, feedback = get_student_status(matricula)
    
    # Si ya está enviado y no es rechazado, mostrar estado
    if status in ["En revisión", "Aceptado"]:
        if status == "En revisión":
            st.warning("⏳ Tu estudio está en revisión. No puedes modificarlo mientras esté siendo evaluado.")
        else:
            st.success("✅ Tu estudio ha sido aceptado. No necesitas hacer cambios.")
        
        if st.button("🔙 Volver al Dashboard"):
            st.rerun()
        return
    
    # Si fue rechazado, mostrar feedback
    if status == "No aceptado":
        st.error("❌ Tu estudio fue rechazado. Revisa la retroalimentación y vuelve a enviarlo.")
        if feedback:
            with st.expander("Ver motivos del rechazo", expanded=True):
                st.markdown(feedback)
        st.markdown("---")
    
    st.title("📋 Estudio Socioeconómico")
    st.info("Por favor, llena la siguiente información con datos verídicos.")

    with st.form("socioeconomic_form"):
        # Diccionario para almacenar TODOS los datos
        form_data = {}
        
        # PREGUNTA INICIAL
        st.subheader("Solicitud de Beca Alimentaria")
        form_data['solicita_beca_alimentaria'] = st.radio(
            "¿Solicita Beca Alimentaria?", 
            ["Sí", "No"], 
            horizontal=True, 
            index=1
        )
        
        # 1. DATOS PERSONALES DEL SOLICITANTE
        with st.expander("1. Datos Personales del Solicitante", expanded=True):
            col1, col2, col3 = st.columns(3)
            form_data['apellido_paterno'] = col1.text_input("Apellido Paterno*", help="Campo obligatorio")
            form_data['apellido_materno'] = col2.text_input("Apellido Materno*", help="Campo obligatorio")
            form_data['nombres'] = col3.text_input("Nombre(s)*", help="Campo obligatorio")

            col1, col2, col3 = st.columns(3)
            form_data['edad'] = col1.number_input("Edad*", min_value=17, max_value=100, step=1, value=18)
            form_data['sexo'] = col2.radio("Sexo*", ["M", "F"], horizontal=True)
            form_data['estado_civil'] = col3.selectbox(
                "Estado Civil*",
                ["Soltero(a)", "Casado(a)", "Unión libre", "Divorciado(a)", "Separado(a)", "Viudo(a)"]
            )
            
            col1, col2, col3 = st.columns(3)
            form_data['carrera'] = col1.text_input("Carrera*", help="Campo obligatorio")
            form_data['semestre'] = col2.number_input("Semestre*", min_value=1, max_value=10, step=1, value=1)
            form_data['grupo'] = col3.text_input("Grupo")

            col1, col2 = st.columns(2)
            form_data['telefono_celular'] = col1.text_input("Teléfono celular (con LADA)")
            form_data['otro_idioma'] = col2.text_input("Además del español, ¿Qué otro idioma habla?")

            form_data['residencia_distinta'] = st.radio(
                "Su estancia en la universidad, implica residencia distinta a la familiar:",
                ["Sí", "No"],
                horizontal=True,
                index=1
            )

            st.write("Domicilio donde vivirá mientras estudia:")
            col1, col2, col3 = st.columns(3)
            form_data['calle_residencia'] = col1.text_input("Calle")
            form_data['num_residencia'] = col2.text_input("Número")
            form_data['colonia_residencia'] = col3.text_input("Colonia o Barrio")

            col1, col2 = st.columns(2)
            form_data['municipio_residencia'] = col1.text_input("Municipio")
            form_data['estado_residencia'] = col2.text_input("Estado")

            #form_data['nombre_propietario'] = st.text_input("Nombre de la casa de huésped o del propietario")
            #form_data['parentesco_propietario'] = st.text_input("Parentesco con propietario")

        # 2. GASTOS DE LA PERSONA SOLICITANTE
        with st.expander("2. Gastos de la Persona Solicitante"):
            col1, col2, col3 = st.columns(3)
            form_data['gastos_manutencion'] = col1.number_input("Gastos mensuales totales de manutención ($)", min_value=0.0, format="%.2f", value=0.0)
            form_data['gastos_medicos_causa'] = col2.text_input("Causa de gastos médicos especializados")
            form_data['gastos_medicos_monto'] = col3.number_input("Monto mensual de gastos médicos ($)", min_value=0.0, format="%.2f", value=0.0)

            st.write("Si renta cuarto o casa:")
            col1, col2 = st.columns(2)
            form_data['personas_comparte_renta'] = col1.number_input("¿Con cuántas personas comparte el costo?", min_value=0, step=1, value=0)
            form_data['pago_renta_mensual'] = col2.number_input("¿Cuánto paga de renta mensualmente? ($)", min_value=0.0, format="%.2f", value=0.0)
            
            st.write("Si renta y vive con familiares:")
            col1, col2 = st.columns(2)
            form_data['personas_habitan_vivienda'] = col1.number_input("¿Cuántas personas habitan la vivienda?", min_value=0, step=1, value=0)
            form_data['parentesco_con_familiares'] = col2.text_input("¿Qué parentesco tiene con usted?")

            form_data['medio_transporte'] = st.selectbox("Medio más frecuente para el traslado a la Universidad:", 
                ["Taxi", "Mototaxi", "Bicicleta", "Motocicleta", "Automóvil propio", "A pie", "Otro"])
            
            st.write("En caso de motocicleta o automóvil propio:")
            col1, col2, col3 = st.columns(3)
            form_data['vehiculo_marca'] = col1.text_input("Marca del vehículo")
            form_data['vehiculo_modelo'] = col2.text_input("Modelo")
            form_data['vehiculo_anio'] = col3.number_input("Año", min_value=1980, max_value=2025, step=1, value=2020)
            
            st.write("Aparatos electrónicos para su uso personal:")
            form_data['tiene_celular'] = st.radio("¿Cuenta con celular?", ["Sí", "No"], index=0, horizontal=True)

            if form_data['tiene_celular'] == "Sí":
                col1, col2 = st.columns(2)
                form_data['marca_celular'] = col1.text_input("Marca de Celular")
                form_data['modelo_celular'] = col2.text_input("Modelo de Celular")
            else:
                form_data['marca_celular'] = ""
                form_data['modelo_celular'] = ""
            
            form_data['otros_aparatos'] = st.multiselect("Otros aparatos:", 
                ["Cámara fotográfica", "Reproductor de audio", "Tableta electrónica", "Consola de videojuegos", "Smartwatch"])

            form_data['esta_empleado'] = st.radio("¿Se encuentra empleado actualmente?", ["Sí", "No"], index=1, horizontal=True)
            
            if form_data['esta_empleado'] == "Sí":
                form_data['centro_trabajo'] = st.text_input("Centro de trabajo")
                form_data['ingreso_mensual_empleo'] = st.number_input("Ingreso mensual que percibe ($)", min_value=0.0, step=100.0, format="%.2f", value=0.0)
                form_data['domicilio_trabajo'] = st.text_input("Domicilio y teléfono del centro de trabajo")
            else:
                form_data['centro_trabajo'] = ""
                form_data['ingreso_mensual_empleo'] = 0.0
                form_data['domicilio_trabajo'] = ""

            form_data['es_jefe_familia'] = st.radio("¿Es jefe de familia?", ["Sí", "No"], index=1, horizontal=True)
            if form_data['es_jefe_familia'] == "Sí":
                form_data['personas_dependen_ud'] = st.number_input("¿Cuántas personas dependen económicamente de usted?", min_value=0, step=1, value=0)
            else:
                form_data['personas_dependen_ud'] = 0

        # 3. MEDIOS PARA ESTUDIAR
        with st.expander("3. Medios para Estudiar"):
            form_data['medios_estudio'] = st.multiselect("Marque tantas opciones como sea necesario:",
                ["Computadora de escritorio", "Laptop", "Impresora", "DVD-CD/WR", 
                 "Máquina de escribir", "Calculadora", "Escritorio/mesa de trabajo", 
                 "Enciclopedias", "Libros Especializados"])
            form_data['tipo_internet'] = st.radio("Tipo de Internet:", ["No tengo", "Telefonía", "Banda ancha"], horizontal=True)
            form_data['medio_faltante'] = st.text_area("¿Considera que le hace falta algún medio para mejorar su desempeño académico?")
        
        # 4. DATOS DE QUIEN DEPENDE ECONÓMICAMENTE
        with st.expander("4. Datos de la(s) Persona(s) de Quien(es) Depende Económicamente"):
            st.subheader("a) Datos de quien depende económicamente")
            col1, col2, col3 = st.columns(3)
            form_data['dep_ap_paterno'] = col1.text_input("Apellido Paterno (Dependiente)")
            form_data['dep_ap_materno'] = col2.text_input("Apellido Materno (Dependiente)")
            form_data['dep_nombres'] = col3.text_input("Nombre(s) (Dependiente)")

            col1, col2, col3, col4 = st.columns(4)
            form_data['dep_edad'] = col1.number_input("Edad (Dependiente)", min_value=18, step=1, value=18)
            form_data['dep_sexo'] = col2.radio("Sexo (Dependiente)", ["M", "F"], horizontal=True)
            form_data['dep_estado_civil'] = col3.text_input("Estado Civil (Dependiente)")
            form_data['dep_parentesco'] = col4.text_input("Parentesco")

            col1, col2 = st.columns(2)
            form_data['dep_tel_fijo'] = col1.text_input("Teléfono fijo (LADA)")
            form_data['dep_tel_celular'] = col2.text_input("Celular (Dependiente)")
            
            st.write("Domicilio:")
            col1, col2, col3 = st.columns(3)
            form_data['dep_calle'] = col1.text_input("Calle (Dependiente)")
            form_data['dep_num'] = col2.text_input("No. (Dependiente)")
            form_data['dep_colonia'] = col3.text_input("Colonia o Barrio (Dependiente)")

            col1, col2, col3 = st.columns(3)
            form_data['dep_municipio'] = col1.text_input("Municipio (Dependiente)")
            form_data['dep_estado'] = col2.text_input("Estado (Dependiente)")
            form_data['dep_region'] = col3.text_input("Región (Dependiente)")

            form_data['dep_escolaridad'] = st.selectbox("Grado de escolaridad", 
                ["Ninguna", "Primaria", "Secundaria", "Bachillerato", "Profesional", "Postgrado"])
            form_data['dep_tipo_trabajo'] = st.radio("Tipo de trabajo", ["Temporal", "Permanente"], horizontal=True)

            form_data['dep_ocupacion_tipo'] = st.selectbox("Ocupación principal:",
                ["Empleado de gobierno", "Empleado empresa privada", "Comerciante",
                 "Empleado empresa ejidal o comunal", "Labores del campo o de la pesca",
                 "Jubilado o pensionado", "Otro"])

            form_data['dep_comerciante_negocio_propio'] = str(st.checkbox("Tiene negocio propio"))
            form_data['dep_comerciante_producto'] = st.text_input("Tipo de producto que comercializa")
            form_data['dep_jubilado_empresa'] = st.text_input("Dependencia o empresa que lo jubiló o pensionó")
            form_data['dep_ocupacion_otro'] = st.text_input("Especifique su ocupación:")

            # Datos laborales del dependiente
            form_data['dep_empresa_nombre'] = st.text_input("Nombre de la empresa/dependencia")
            col1, col2 = st.columns(2)
            form_data['dep_empresa_area'] = col1.text_input("Área o Departamento")
            form_data['dep_empresa_cargo'] = col2.text_input("Cargo")

            st.subheader("b) Datos de un tercero que apoya económicamente")
            col1, col2, col3 = st.columns(3)
            form_data['tercero_ap_paterno'] = col1.text_input("Apellido Paterno (Tercero)")
            form_data['tercero_ap_materno'] = col2.text_input("Apellido Materno (Tercero)")
            form_data['tercero_nombres'] = col3.text_input("Nombre(s) (Tercero)")
            
            col1, col2, col3, col4 = st.columns(4)
            form_data['tercero_edad'] = col1.number_input("Edad (Tercero)", min_value=18, step=1, value=18)
            form_data['tercero_parentesco'] = col2.text_input("Parentesco (Tercero)")
            form_data['tercero_tel_fijo'] = col3.text_input("Teléfono fijo (Tercero)")
            form_data['tercero_tel_celular'] = col4.text_input("Celular (Tercero)")
            form_data['tercero_ocupacion'] = st.text_input("Ocupación (Tercero)")

        # 5. DATOS DEL RESPONSABLE (SIMPLIFICADO)
        with st.expander("5. Datos de la Persona Responsable"):
            st.info("Nota: Si la persona responsable es la misma de la que depende económicamente, puede omitir esta sección.")
            
            col1, col2, col3 = st.columns(3)
            form_data['resp_ap_paterno'] = col1.text_input("Apellido Paterno (Responsable)", key="resp_ap_paterno")
            form_data['resp_ap_materno'] = col2.text_input("Apellido Materno (Responsable)", key="resp_ap_materno")
            form_data['resp_nombres'] = col3.text_input("Nombre(s) (Responsable)", key="resp_nombres")

        # 6. INGRESO FAMILIAR MENSUAL
        with st.expander("6. Ingreso Familiar Mensual"):
            form_data['personas_trabajan'] = st.number_input("Número de personas que trabajan", min_value=0, step=1)
            col1, col2 = st.columns(2)
            form_data['ingreso_padre'] = col1.number_input("Ingreso mensual del Padre ($)", min_value=0.0, format="%.2f")
            form_data['ingreso_madre'] = col2.number_input("Ingreso mensual de la Madre ($)", min_value=0.0, format="%.2f")
            
            form_data['apoyo_gobierno'] = st.radio("¿Recibe apoyo de Gobierno?", ["Sí", "No"], index=1, horizontal=True)
            form_data['tipo_apoyo_gobierno'] = json.dumps(st.multiselect("Tipo de apoyo:", ["PROSPERA", "PROCAMPO", "PROGRESA", "OTRO"]))
            form_data['folio_apoyo'] = st.text_input("Número de Folio")
            form_data['monto_apoyo'] = st.number_input("Monto de apoyo ($)", min_value=0.0, format="%.2f")
            
            form_data['total_dependientes_ingreso'] = st.number_input("¿Cuántas personas dependen del ingreso?", min_value=1, step=1)
            form_data['ingreso_total_mensual'] = st.number_input("Ingreso mensual TOTAL ($)", min_value=0.0, format="%.2f")

        # 7. GASTO FAMILIAR MENSUAL
        with st.expander("7. Gasto Familiar Mensual"):
            st.write("Pago mensual de servicios:")
            col1, col2, col3, col4 = st.columns(4)
            form_data['gasto_agua'] = col1.number_input("Agua ($)", min_value=0.0, format="%.2f", key="gasto_agua")
            form_data['gasto_luz'] = col2.number_input("Luz ($)", min_value=0.0, format="%.2f", key="gasto_luz")
            form_data['gasto_telefono'] = col3.number_input("Teléfono ($)", min_value=0.0, format="%.2f", key="gasto_telefono")
            form_data['gasto_gas'] = col4.number_input("Gas ($)", min_value=0.0, format="%.2f", key="gasto_gas")

            st.write("Otros gastos mensuales:")
            col1, col2, col3, col4 = st.columns(4)
            form_data['gasto_alimentacion'] = col1.number_input("Alimentación ($)", min_value=0.0, format="%.2f", key="gasto_alimentacion")
            form_data['gasto_vestido'] = col2.number_input("Vestido ($)", min_value=0.0, format="%.2f", key="gasto_vestido")
            form_data['gasto_medico'] = col3.number_input("Servicios médicos ($)", min_value=0.0, format="%.2f", key="gasto_medico")
            form_data['gasto_diversion'] = col4.number_input("Diversión ($)", min_value=0.0, format="%.2f", key="gasto_diversion")
            
            form_data['gasto_total'] = st.number_input("Gasto Total ($)", min_value=0.0, format="%.2f", key="gasto_total")

        # 8. DATOS DE DEPENDIENTES (SIMPLIFICADO)
        with st.expander("8. Datos de Personas que Dependen del Ingreso"):
            dependientes_data = []
            for i in range(1, 4):  # Hasta 3 dependientes para simplificar
                st.subheader(f"Dependiente {i}")
                col1, col2, col3 = st.columns(3)
                nombre = col1.text_input("Nombre Completo", key=f"dep_nombre_{i}")
                edad = col2.number_input("Edad", min_value=0, step=1, key=f"dep_edad_{i}")
                parentesco = col3.text_input("Parentesco", key=f"dep_parentesco_{i}")
                
                if nombre:  # Solo agregar si hay nombre
                    dependientes_data.append({
                        "nombre": nombre,
                        "edad": edad,
                        "parentesco": parentesco
                    })
            
            form_data['dependientes_data'] = json.dumps(dependientes_data)

        # 9. INFORMACIÓN ADICIONAL
        with st.expander("9. Información Socio-Económica Adicional"):
            form_data['casa_familiar_es'] = st.radio("La casa familiar es:", ["Propia", "Alquilada", "Prestada"], horizontal=True)
            form_data['tipo_vivienda'] = st.radio("Tipo de vivienda:", ["Casa sola", "Vecindad", "Departamento", "Condominio"], horizontal=True)
            
            col1, col2, col3 = st.columns(3)
            form_data['mat_paredes'] = col1.selectbox("Paredes", ["Adobe", "Lámina", "Madera", "Concreto", "Otro"])
            form_data['mat_piso'] = col2.text_input("Material del piso")
            form_data['mat_techo'] = col3.text_input("Material del techo")

            form_data['servicios_publicos'] = json.dumps(st.multiselect("Servicios públicos:", ["Alumbrado Público", "Pavimentación", "Drenaje"]))
            form_data['servicios_vivienda'] = json.dumps(st.multiselect("Servicios de la vivienda:", ["Agua", "Luz", "Drenaje", "Teléfono", "TV por cable"]))

            form_data['electrodomesticos'] = json.dumps(st.multiselect("Electrodomésticos:", [
                "Calentador de gas", "Aire acondicionado", "Estufa de gas", "Lavadora de ropa", "Refrigerador", "Televisor",
                "Horno de Microondas", "DVD/Blu-ray", "Equipo de sonido", "Computadora de escritorio", "Laptop", "Videojuegos"
            ]))

            col1, col2, col3 = st.columns(3)
            form_data['num_cuartos'] = col1.number_input("Número de Cuartos", min_value=0, step=1)
            form_data['num_banios_completos'] = col2.number_input("Baños Completos", min_value=0, step=1)
            form_data['num_banios_medios'] = col3.number_input("Medios Baños", min_value=0, step=1)
            
            form_data['num_focos'] = st.select_slider("Focos en la vivienda", options=["3 o menos", "4 a 8", "9 a 13", "14 a 18", "19 a 23", "24 o más"])
            
            form_data['tiene_automovil'] = st.radio("¿Cuenta con automóvil?", ["Sí", "No"], index=1, horizontal=True)
            if form_data['tiene_automovil'] == "Sí":
                col1, col2, col3 = st.columns(3)
                form_data['auto_marca'] = col1.text_input("Marca del Automóvil")
                form_data['auto_modelo'] = col2.text_input("Modelo del Automóvil")
                form_data['auto_anio'] = col3.number_input("Año del Automóvil", min_value=1980, max_value=2025, step=1, value=2020)
        
        # DOCUMENTACIÓN REQUERIDA
        st.markdown("---")
        st.subheader("📎 Documentación Requerida")
        st.warning("Adjunta en formato PDF o imagen los documentos solicitados. Máximo 5MB por archivo.")

        # Diccionario para archivos
        files_dict = {}
        
        files_dict['comprobante_ingresos'] = st.file_uploader(
            "📄 Comprobante de ingresos (no mayor a 3 meses)", 
            accept_multiple_files=True, 
            key="doc1",
            help="Sube los comprobantes de ingresos de todas las personas que aportan al gasto familiar"
        )
        
        files_dict['recibo_agua'] = st.file_uploader(
            "💧 Comprobante de agua (no mayor a 3 meses)", 
            key="doc2",
            help="Recibo de agua actual"
        )
        
        files_dict['recibo_luz'] = st.file_uploader(
            "⚡ Comprobante de luz (no mayor a 3 meses)", 
            key="doc3",
            help="Recibo de luz actual"
        )
        
        files_dict['recibo_telefono'] = st.file_uploader(
            "📞 Comprobante de teléfono (si cuenta con servicio)", 
            key="doc4",
            help="Solo si cuenta con servicio de telefonía fija"
        )
        
        files_dict['recibo_prospera'] = st.file_uploader(
            "🏛️ Último recibo de PROSPERA (si pertenece al programa)", 
            key="doc5",
            help="Solo si es beneficiario de programas gubernamentales"
        )
        
        files_dict['comprobante_dependientes'] = st.file_uploader(
            "👨‍👩‍👧‍👦 Comprobante de dependientes (actas, constancias)", 
            accept_multiple_files=True, 
            key="doc6",
            help="Actas de nacimiento, constancias de estudio, etc."
        )
        
        files_dict['croquis'] = st.file_uploader(
            "🗺️ Croquis de localización de domicilios", 
            accept_multiple_files=True, 
            key="doc7",
            help="Dibujo o mapa de cómo llegar a su domicilio"
        )

        # BOTÓN DE ENVÍO
        submitted = st.form_submit_button("📤 Enviar mi Estudio Socioeconómico", type="primary")

    # LÓGICA DE ENVÍO (FUERA DEL FORM)
    if submitted:
        # Validar datos obligatorios
        required_fields = {
            'apellido_paterno': 'Apellido Paterno',
            'apellido_materno': 'Apellido Materno', 
            'nombres': 'Nombres',
            'carrera': 'Carrera'
        }
        
        missing_fields = []
        for field, label in required_fields.items():
            if not form_data.get(field) or str(form_data[field]).strip() == "":
                missing_fields.append(label)
        
        if missing_fields:
            st.error(f"❌ Por favor completa los campos obligatorios: {', '.join(missing_fields)}")
            return

        # Validar y limpiar todos los datos
        validated_data = validate_form_data(form_data)
        
        # Procesar archivos
        files_saved = 0
        total_files = 0
        for files in files_dict.values():
            if files:
                if isinstance(files, list):
                    total_files += len(files)
                else:
                    total_files += 1
        
        if total_files > 0:
            files_saved = process_uploaded_files(matricula, files_dict)
            st.info(f"📁 Se guardaron {files_saved} de {total_files} archivo(s) correctamente.")
        
        # Guardar estudio en base de datos
        success = save_socioeconomic_study(matricula, validated_data)
        
        if success:
            st.success("✅ ¡Tu estudio ha sido enviado correctamente para revisión!")
            st.info("📋 Puedes revisar el estado de tu solicitud en el Dashboard.")
            st.balloons()
            
            # Botón para ir al dashboard
            if st.button("🔙 Ir al Dashboard"):
                st.rerun()
        else:
            st.error("❌ Hubo un error al guardar tu estudio. Por favor, inténtalo de nuevo.")
            st.info("💡 Si el problema persiste, contacta al administrador.")
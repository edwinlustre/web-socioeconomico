# database_complete.py - Versión completa con todos los campos
import sqlite3
import bcrypt
import json

def connect_db():
    """Crea una conexión a la base de datos SQLite."""
    conn = sqlite3.connect('university.db')
    return conn

def create_tables():
    """Crea las tablas de la base de datos si no existen."""
    conn = connect_db()
    cursor = conn.cursor()
    
    # Tabla de estudiantes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT
    );
    """)
    
    # Tabla de administradores
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    );
    """)

    # Tabla COMPLETA para estudios socioeconómicos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS socioeconomic_studies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula TEXT UNIQUE NOT NULL,
        status TEXT NOT NULL DEFAULT 'No subido',
        feedback TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        
        -- SECCIÓN 1: DATOS PERSONALES --
        solicita_beca_alimentaria TEXT,
        apellido_paterno TEXT,
        apellido_materno TEXT,
        nombres TEXT,
        edad INTEGER,
        sexo TEXT,
        estado_civil TEXT,
        carrera TEXT,
        semestre INTEGER,
        grupo TEXT,
        telefono_celular TEXT,
        otro_idioma TEXT,
        residencia_distinta TEXT,
        calle_residencia TEXT,
        num_residencia TEXT,
        colonia_residencia TEXT,
        municipio_residencia TEXT,
        estado_residencia TEXT,
        nombre_propietario TEXT,
        parentesco_propietario TEXT,
        
        -- SECCIÓN 2: GASTOS DEL SOLICITANTE --
        gastos_manutencion REAL,
        gastos_medicos_causa TEXT,
        gastos_medicos_monto REAL,
        personas_comparte_renta INTEGER,
        pago_renta_mensual REAL,
        personas_habitan_vivienda INTEGER,
        parentesco_con_familiares TEXT,
        medio_transporte TEXT,
        vehiculo_marca TEXT,
        vehiculo_modelo TEXT,
        vehiculo_anio INTEGER,
        tiene_celular TEXT,
        marca_celular TEXT,
        modelo_celular TEXT,
        otros_aparatos TEXT,
        esta_empleado TEXT,
        centro_trabajo TEXT,
        ingreso_mensual_empleo REAL,
        domicilio_trabajo TEXT,
        es_jefe_familia TEXT,
        personas_dependen_ud INTEGER,
        
        -- SECCIÓN 3: MEDIOS PARA ESTUDIAR --
        medios_estudio TEXT, -- JSON array
        tipo_internet TEXT,
        medio_faltante TEXT,
        
        -- SECCIÓN 4: DEPENDIENTE ECONÓMICO --
        dep_ap_paterno TEXT,
        dep_ap_materno TEXT,
        dep_nombres TEXT,
        dep_edad INTEGER,
        dep_sexo TEXT,
        dep_estado_civil TEXT,
        dep_parentesco TEXT,
        dep_tel_fijo TEXT,
        dep_tel_celular TEXT,
        dep_calle TEXT,
        dep_num TEXT,
        dep_colonia TEXT,
        dep_municipio TEXT,
        dep_estado TEXT,
        dep_region TEXT,
        dep_escolaridad TEXT,
        dep_tipo_trabajo TEXT,
        dep_ocupacion_tipo TEXT,
        dep_comerciante_negocio_propio TEXT,
        dep_comerciante_producto TEXT,
        dep_jubilado_empresa TEXT,
        dep_ocupacion_otro TEXT,
        dep_empresa_nombre TEXT,
        dep_empresa_area TEXT,
        dep_empresa_cargo TEXT,
        dep_empresa_antiguedad TEXT,
        dep_empresa_telefono TEXT,
        dep_empresa_calle TEXT,
        dep_empresa_no TEXT,
        dep_empresa_colonia TEXT,
        dep_empresa_localidad TEXT,
        dep_empresa_municipio TEXT,
        dep_empresa_region TEXT,
        dep_empresa_estado TEXT,
        
        -- TERCERO QUE APOYA --
        tercero_ap_paterno TEXT,
        tercero_ap_materno TEXT,
        tercero_nombres TEXT,
        tercero_edad INTEGER,
        tercero_parentesco TEXT,
        tercero_tel_fijo TEXT,
        tercero_tel_celular TEXT,
        tercero_ocupacion TEXT,
        
        -- SECCIÓN 5: RESPONSABLE --
        resp_ap_paterno TEXT,
        resp_ap_materno TEXT,
        resp_nombres TEXT,
        resp_edad INTEGER,
        resp_sexo TEXT,
        resp_estado_civil TEXT,
        resp_parentesco TEXT,
        resp_tel_fijo TEXT,
        resp_tel_celular TEXT,
        resp_calle TEXT,
        resp_num TEXT,
        resp_colonia TEXT,
        resp_municipio TEXT,
        resp_estado TEXT,
        resp_region TEXT,
        resp_escolaridad TEXT,
        resp_tipo_trabajo TEXT,
        resp_ocupacion_tipo TEXT,
        
        -- SECCIÓN 6: INGRESO FAMILIAR --
        personas_trabajan INTEGER,
        ingreso_padre REAL,
        ingreso_madre REAL,
        espec_otros TEXT,
        ingreso_otros REAL,
        apoyo_gobierno TEXT,
        tipo_apoyo_gobierno TEXT, -- JSON array
        folio_apoyo TEXT,
        monto_apoyo REAL,
        apoyo_privado TEXT,
        otro_apoyo_privado TEXT,
        monto_apoyo_privado REAL,
        total_dependientes_ingreso INTEGER,
        ingreso_total_mensual REAL,
        
        -- SECCIÓN 7: GASTOS FAMILIARES --
        gasto_agua REAL,
        gasto_luz REAL,
        gasto_telefono REAL,
        gasto_gas REAL,
        gasto_educacion REAL,
        gasto_transporte REAL,
        gasto_renta REAL,
        gasto_tv_cable REAL,
        gasto_internet REAL,
        otros_gastos_fijos_input TEXT,
        otros_gastos_fijos_monto REAL,
        gasto_alimentacion REAL,
        gasto_vestido REAL,
        gasto_medico REAL,
        gasto_diversion REAL,
        gasto_otros_input TEXT,
        gasto_otros_monto REAL,
        gasto_total REAL,
        
        -- SECCIÓN 8: DEPENDIENTES --
        dependientes_data TEXT, -- JSON con datos de hasta 5 dependientes
        
        -- SECCIÓN 9: INFORMACIÓN ADICIONAL --
        casa_familiar_es TEXT,
        tipo_vivienda TEXT,
        mat_paredes TEXT,
        mat_piso TEXT,
        mat_techo TEXT,
        servicios_publicos TEXT, -- JSON array
        servicios_vivienda TEXT, -- JSON array
        electrodomesticos TEXT, -- JSON array
        num_cuartos INTEGER,
        num_banios_completos INTEGER,
        num_banios_medios INTEGER,
        num_focos TEXT,
        tiene_automovil TEXT,
        auto_marca TEXT,
        auto_modelo TEXT,
        auto_anio INTEGER,
        
        FOREIGN KEY (matricula) REFERENCES students (matricula)
    );
    """)
    
    # Tabla para archivos subidos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS uploaded_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula TEXT NOT NULL,
        file_name TEXT NOT NULL,
        file_type TEXT NOT NULL,
        file_path TEXT NOT NULL,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (matricula) REFERENCES students (matricula)
    );
    """)
    
    conn.commit()
    conn.close()

def hash_password(password):
    """Hashea una contraseña para almacenarla de forma segura."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(hashed_password, user_password):
    """Verifica una contraseña hasheada."""
    return bcrypt.checkpw(user_password.encode('utf-8'), hashed_password)

# Crear tablas al importar
create_tables()

# Crear admin inicial
def create_initial_admin():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admins WHERE username = 'admin'")
    if not cursor.fetchone():
        hashed_pass = hash_password('admin123')
        cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)", ('admin', hashed_pass))
        conn.commit()
    conn.close()

create_initial_admin()

def get_all_students_with_status():
    conn = connect_db()
    cursor = conn.cursor()
    query = """
    SELECT s.matricula, s.full_name, COALESCE(ss.status, 'No subido'), ss.updated_at
    FROM students s
    LEFT JOIN socioeconomic_studies ss ON s.matricula = ss.matricula
    ORDER BY s.full_name
    """
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    return results

def get_student_status(matricula):
    """Busca el estado y la retroalimentación del estudio de un estudiante."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT status, feedback FROM socioeconomic_studies WHERE matricula = ?", (matricula,))
    result = cursor.fetchone()
    conn.close()
    return result if result else ("No subido", None)
    
def add_student(matricula, full_name, password):
    """Añade un nuevo estudiante a la base de datos."""
    conn = connect_db()
    cursor = conn.cursor()
    hashed_password = hash_password(password)
    
    try:
        cursor.execute(
            "INSERT INTO students (matricula, full_name, password) VALUES (?, ?, ?)",
            (matricula, full_name, hashed_password)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def save_socioeconomic_study(matricula, form_data):
    """Inserta o actualiza un estudio socioeconómico para un estudiante."""
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM socioeconomic_studies WHERE matricula = ?", (matricula,))
    exists = cursor.fetchone()

    # Convertir arrays a JSON
    json_fields = ['medios_estudio', 'tipo_apoyo_gobierno', 'servicios_publicos', 
                   'servicios_vivienda', 'electrodomesticos', 'dependientes_data']
    
    for field in json_fields:
        if field in form_data and isinstance(form_data[field], list):
            form_data[field] = json.dumps(form_data[field])

    columns = ', '.join(form_data.keys())
    placeholders = ', '.join(['?'] * len(form_data))
    values = list(form_data.values())

    if exists:
        update_stmt = ', '.join([f"{col} = ?" for col in form_data.keys()])
        sql = f"UPDATE socioeconomic_studies SET {update_stmt}, status = 'En revisión', updated_at = CURRENT_TIMESTAMP WHERE matricula = ?"
        values.append(matricula)
    else:
        sql = f"INSERT INTO socioeconomic_studies (matricula, status, {columns}) VALUES (?, 'En revisión', {placeholders})"
        values.insert(0, matricula)

    try:
        cursor.execute(sql, values)
        conn.commit()
        return True
    except Exception as e:
        print(f"Error en la base de datos: {e}")
        return False
    finally:
        conn.close()

def update_study_status(matricula, new_status, feedback=None):
    """Actualiza el estado de un estudio socioeconómico."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "UPDATE socioeconomic_studies SET status = ?, feedback = ?, updated_at = CURRENT_TIMESTAMP WHERE matricula = ?",
            (new_status, feedback, matricula)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error actualizando estado: {e}")
        return False
    finally:
        conn.close()

def get_study_data(matricula):
    """Obtiene todos los datos del estudio de un estudiante."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM socioeconomic_studies WHERE matricula = ?", (matricula,))
    result = cursor.fetchone()
    conn.close()
    return result

def save_uploaded_file(matricula, file_name, file_type, file_path):
    """Guarda información de un archivo subido."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO uploaded_files (matricula, file_name, file_type, file_path) VALUES (?, ?, ?, ?)",
            (matricula, file_name, file_type, file_path)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error guardando archivo: {e}")
        return False
    finally:
        conn.close()

def get_student_files(matricula):
    """Obtiene todos los archivos de un estudiante."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM uploaded_files WHERE matricula = ? ORDER BY uploaded_at DESC", (matricula,))
    results = cursor.fetchall()
    conn.close()
    return results
# database.py - VERSIÓN MYSQL CON DICCIONARIOS
import os
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error
import bcrypt
import json

# Cargar variables de entorno desde .env
load_dotenv()

# Configuración de MySQL desde variables de entorno
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'socioeconomico_novauniversitas'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'aula02'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'charset': 'utf8mb4',
    'use_unicode': True
}

def connect_db():
    """Conexión a MySQL que devuelve diccionarios (equivalente a row_factory)"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"❌ Error conectando a MySQL: {e}")
        return None

def create_tables():
    """Crear todas las tablas con sintaxis MySQL"""
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INT AUTO_INCREMENT PRIMARY KEY,
        matricula VARCHAR(50) UNIQUE NOT NULL,
        password VARCHAR(255) NOT NULL,
        full_name VARCHAR(255),
        INDEX idx_matricula (matricula)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        password VARCHAR(255) NOT NULL,
        INDEX idx_username (username)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS socioeconomic_studies (
        id INT AUTO_INCREMENT PRIMARY KEY,
        matricula VARCHAR(50) UNIQUE NOT NULL,
        status VARCHAR(50) NOT NULL DEFAULT 'No subido',
        feedback TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        
        solicita_beca_alimentaria VARCHAR(10),
        
        -- SECCIÓN 1: DATOS PERSONALES --
        apellido_paterno VARCHAR(100),
        apellido_materno VARCHAR(100),
        nombres VARCHAR(150),
        edad INT,
        sexo VARCHAR(20),
        estado_civil VARCHAR(50),
        carrera VARCHAR(150),
        semestre INT,
        grupo VARCHAR(50),
        telefono_celular VARCHAR(20),
        otro_idioma VARCHAR(100),
        residencia_distinta VARCHAR(10),
        calle_residencia VARCHAR(200),
        num_residencia VARCHAR(50),
        colonia_residencia VARCHAR(150),
        municipio_residencia VARCHAR(100),
        estado_residencia VARCHAR(100),
        nombre_propietario VARCHAR(200),
        parentesco_propietario VARCHAR(100),
        
        -- SECCIÓN 2: GASTOS --
        gastos_manutencion DECIMAL(10,2),
        gastos_medicos_causa TEXT,
        gastos_medicos_monto DECIMAL(10,2),
        personas_comparte_renta INT,
        pago_renta_mensual DECIMAL(10,2),
        renta_vive_familiares VARCHAR(10),
        renta_personas_habitan INT,
        renta_parentesco_con_usted VARCHAR(100),
        medio_transporte VARCHAR(100),
        vehiculo_marca VARCHAR(100),
        vehiculo_modelo VARCHAR(100),
        tiene_celular VARCHAR(10),
        modelo_celular VARCHAR(150),
        otros_aparatos TEXT,
        esta_empleado VARCHAR(10),
        centro_trabajo VARCHAR(200),
        ingreso_mensual_empleo DECIMAL(10,2),
        domicilio_trabajo VARCHAR(300),
        es_jefe_familia VARCHAR(10),
        personas_dependen_ud INT,
        
        -- SECCIÓN 3: MEDIOS --
        medios_estudio TEXT,
        tipo_internet TEXT,
        medio_faltante TEXT,
        
        -- SECCIÓN 4a: DEPENDIENTE --
        dep_ap_paterno VARCHAR(100),
        dep_ap_materno VARCHAR(100),
        dep_nombres VARCHAR(150),
        dep_sexo VARCHAR(20),
        dep_celular VARCHAR(20),
        dep_estado_civil VARCHAR(50),
        dep_edad INT,
        dep_tel_fijo VARCHAR(20),
        dep_parentesco VARCHAR(100),
        dep_calle VARCHAR(200),
        dep_num VARCHAR(50),
        dep_colonia VARCHAR(150),
        dep_municipio VARCHAR(100),
        dep_region VARCHAR(100),
        dep_estado VARCHAR(100),
        dep_escolaridad VARCHAR(100),
        dep_tipo_trabajo VARCHAR(100),
        dep_ocupacion_tipo VARCHAR(100),
        dep_ocupacion_especificar VARCHAR(200),
        dep_comerciante_negocio_propio VARCHAR(10),
        dep_comerciante_producto VARCHAR(200),
        dep_jubilado_empresa VARCHAR(200),
        dep_ocupacion_otro VARCHAR(200),
        dep_empresa_nombre VARCHAR(200),
        dep_empresa_area VARCHAR(150),
        dep_empresa_cargo VARCHAR(150),
        dep_empresa_antiguedad VARCHAR(50),
        dep_empresa_telefono VARCHAR(20),
        dep_empresa_calle VARCHAR(200),
        dep_empresa_no VARCHAR(50),
        dep_empresa_colonia VARCHAR(150),
        dep_empresa_localidad VARCHAR(100),
        dep_empresa_municipio VARCHAR(100),
        dep_empresa_region VARCHAR(100),
        dep_empresa_estado VARCHAR(100),
        dep_es_productor_agropecuario VARCHAR(10),
        dep_tipo_cultivo TEXT,
        dep_tipo_ganado TEXT,
        dep_tiene_rancho VARCHAR(10),
        dep_tiene_parcela VARCHAR(10),
        implementos_agricolas TEXT,
        dep_tiene_ganado VARCHAR(10),
        dep_tiene_terrenos VARCHAR(10),
        dep_num_terrenos INT,
        dep_tiene_casas VARCHAR(10),
        dep_num_casas INT,
        dep_tiene_departamentos VARCHAR(10),
        dep_num_departamentos INT,
        dep_tiene_negocio VARCHAR(10),
        dep_tipo_negocio VARCHAR(200),
        dep_otros_bienes_especificar TEXT,
        dep_asistencia_imss VARCHAR(10),
        dep_asistencia_issste VARCHAR(10),
        dep_asistencia_pemex VARCHAR(10),
        dep_asistencia_ssa VARCHAR(10),
        dep_asistencia_particulares VARCHAR(10),
        dep_asistencia_otros VARCHAR(10),
        
        -- SECCIÓN 4b: TERCERO --
        tercero_ap_paterno VARCHAR(100),
        tercero_ap_materno VARCHAR(100),
        tercero_nombres VARCHAR(150),
        tercero_parentesco VARCHAR(100),
        tercero_estado_civil VARCHAR(50),
        tercero_edad INT,
        tercero_tel_fijo VARCHAR(20),
        tercero_celular VARCHAR(20),
        tercero_ocupacion VARCHAR(200),
        
        -- SECCIÓN 5: RESPONSABLE (CAMPOS COMPLETOS) --
        resp_ap_paterno VARCHAR(100),
        resp_ap_materno VARCHAR(100),
        resp_nombres VARCHAR(150),
        resp_parentesco VARCHAR(100),
        resp_estado_civil VARCHAR(50),
        resp_edad INT,
        resp_sex VARCHAR(20),
        resp_tel_fijo VARCHAR(20),
        resp_celular VARCHAR(20),
        resp_calle VARCHAR(200),
        resp_num VARCHAR(50),
        resp_colonia VARCHAR(150),
        resp_municipio VARCHAR(100),
        resp_region VARCHAR(100),
        resp_estado VARCHAR(100),
        resp_escolaridad VARCHAR(100),
        resp_tipo_trabajo VARCHAR(100),
        resp_ocupacion_tipo VARCHAR(100),
        resp_ocupacion_especificar VARCHAR(200),
        resp_comerciante_negocio_propio VARCHAR(10),
        resp_comerciante_producto VARCHAR(200),
        resp_jubilado_empresa VARCHAR(200),
        resp_ocupacion_otro VARCHAR(200),
        resp_empresa_nombre VARCHAR(200),
        resp_empresa_area VARCHAR(150),
        resp_empresa_cargo VARCHAR(150),
        resp_empresa_antiguedad VARCHAR(50),
        resp_empresa_telefono VARCHAR(20),
        resp_empresa_calle VARCHAR(200),
        resp_empresa_no VARCHAR(50),
        resp_empresa_colonia VARCHAR(150),
        resp_empresa_localidad VARCHAR(100),
        resp_empresa_municipio VARCHAR(100),
        resp_empresa_region VARCHAR(100),
        resp_empresa_estado VARCHAR(100),
        
        -- SECCIÓN 6: INGRESOS --
        personas_trabajan INT,
        ingreso_padre DECIMAL(10,2),
        ingreso_madre DECIMAL(10,2),
        espec_otros VARCHAR(200),
        ingreso_otros DECIMAL(10,2),
        apoyo_gobierno VARCHAR(10),
        tipo_apoyo_gobierno TEXT,
        folio_apoyo VARCHAR(100),
        monto_apoyo DECIMAL(10,2),
        apoyo_privado TEXT,
        monto_apoyo_privado DECIMAL(10,2),
        apoyo_estudios_economico VARCHAR(10),
        apoyo_estudios_en_especie VARCHAR(10),
        apoyo_estudios_especie_especificar TEXT,
        apoyo_estudios_monto DECIMAL(10,2),
        apoyo_estudios_periodo VARCHAR(100),
        apoyo_estudios_dependencia VARCHAR(200),
        total_dependientes_ingreso INT,
        ingreso_total_mensual DECIMAL(10,2),
        
        -- SECCIÓN 7: GASTOS --
        gasto_agua DECIMAL(10,2),
        gasto_luz DECIMAL(10,2),
        gasto_telefono DECIMAL(10,2),
        gasto_gas DECIMAL(10,2),
        gasto_educacion DECIMAL(10,2),
        gasto_transporte DECIMAL(10,2),
        gasto_renta DECIMAL(10,2),
        gasto_tv_cable DECIMAL(10,2),
        gasto_internet DECIMAL(10,2),
        gasto_otros_tipo VARCHAR(200),
        gasto_otros_monto DECIMAL(10,2),
        gasto_alimentacion DECIMAL(10,2),
        gasto_vestido DECIMAL(10,2),
        gasto_medico DECIMAL(10,2),
        gasto_diversion DECIMAL(10,2),
        gasto_otros_varios_tipo VARCHAR(200),
        gasto_otros_varios_monto DECIMAL(10,2),
        gasto_total DECIMAL(10,2),
        
        -- SECCIÓN 8: DEPENDIENTES --
        num_hermanos INT,
        dependientes_data TEXT,
        
        -- SECCIÓN 9: VIVIENDA --
        casa_familiar_es VARCHAR(50),
        tipo_vivienda VARCHAR(100),
        mat_paredes VARCHAR(100),
        mat_piso VARCHAR(100),
        mat_techo VARCHAR(100),
        servicios_publicos TEXT,
        servicios_publicos_otros VARCHAR(200),
        servicios_vivienda TEXT,
        servicios_vivienda_otros VARCHAR(200),
        electrodomesticos TEXT,
        personas_habitan_total INT,
        num_cuartos INT,
        num_banios INT,
        num_banios_completos INT,
        num_banios_medios INT,
        tipo_cocina TEXT,
        espacios_vivienda TEXT,
        espacios_vivienda_cantidad VARCHAR(200),
        num_focos VARCHAR(50),
        tiene_automovil VARCHAR(10),
        auto_marca VARCHAR(100),
        auto_modelo VARCHAR(100),
        auto_anio INT,
        
        FOREIGN KEY (matricula) REFERENCES students (matricula) ON DELETE CASCADE,
        INDEX idx_status (status),
        INDEX idx_matricula (matricula)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS uploaded_files (
        id INT AUTO_INCREMENT PRIMARY KEY,
        matricula VARCHAR(50) NOT NULL,
        file_name VARCHAR(255) NOT NULL,
        file_type VARCHAR(100) NOT NULL,
        file_path VARCHAR(500) NOT NULL,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (matricula) REFERENCES students (matricula) ON DELETE CASCADE,
        INDEX idx_matricula (matricula)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    
    conn.commit()
    conn.close()
    print("✅ Tablas creadas exitosamente en MySQL")

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(hashed_password, user_password):
    # Convertir a bytes si viene como string
    if isinstance(hashed_password, str):
        hashed_password = hashed_password.encode('utf-8')
    
    return bcrypt.checkpw(user_password.encode('utf-8'), hashed_password)

# Inicializar tablas
create_tables()

def create_initial_admin():
    conn = connect_db()
    if not conn:
        return
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM admins WHERE username = %s", ('admin',))
    if not cursor.fetchone():
        hashed_pass = hash_password('admin123')
        cursor.execute("INSERT INTO admins (username, password) VALUES (%s, %s)", ('admin', hashed_pass))
        conn.commit()
        print("✅ Admin inicial creado (usuario: admin, contraseña: admin123)")
    conn.close()

create_initial_admin()

def get_all_students_with_status():
    conn = connect_db()
    if not conn:
        return []
    
    cursor = conn.cursor(dictionary=True)
    query = """
    SELECT s.matricula, s.full_name, COALESCE(ss.status, 'No subido') as status, ss.updated_at
    FROM students s
    LEFT JOIN socioeconomic_studies ss ON s.matricula = ss.matricula
    ORDER BY s.full_name
    """
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    
    # Convertir a tuplas para mantener compatibilidad
    return [(row['matricula'], row['full_name'], row['status'], row['updated_at']) for row in results]

def get_student_status(matricula):
    conn = connect_db()
    if not conn:
        return ("No subido", None)
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT status, feedback FROM socioeconomic_studies WHERE matricula = %s", (matricula,))
    result = cursor.fetchone()
    conn.close()
    return (result['status'], result['feedback']) if result else ("No subido", None)
    
def add_student(matricula, full_name, password):
    conn = connect_db()
    if not conn:
        return False
    
    cursor = conn.cursor()
    hashed_password = hash_password(password)
    
    try:
        cursor.execute(
            "INSERT INTO students (matricula, full_name, password) VALUES (%s, %s, %s)",
            (matricula, full_name, hashed_password)
        )
        conn.commit()
        return True
    except Error as e:
        print(f"Error al agregar estudiante: {e}")
        return False
    finally:
        conn.close()

def save_socioeconomic_study(matricula, form_data):
    conn = connect_db()
    if not conn:
        return False, "Error de conexión a la base de datos"
    
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM socioeconomic_studies WHERE matricula = %s", (matricula,))
    exists = cursor.fetchone()

    json_fields = ['medios_estudio', 'tipo_apoyo_gobierno', 'servicios_publicos', 
                   'servicios_vivienda', 'electrodomesticos', 'dependientes_data',
                   'otros_aparatos', 'tipo_cocina', 'espacios_vivienda', 'tipo_internet']
    
    for field in json_fields:
        if field in form_data:
            if isinstance(form_data[field], list):
                form_data[field] = json.dumps(form_data[field])
            elif not isinstance(form_data[field], str):
                form_data[field] = json.dumps([])

    columns = ', '.join(form_data.keys())
    placeholders = ', '.join(['%s'] * len(form_data))
    values = list(form_data.values())

    if exists:
        update_stmt = ', '.join([f"{col} = %s" for col in form_data.keys()])
        sql = f"UPDATE socioeconomic_studies SET {update_stmt}, status = 'En revisión', updated_at = CURRENT_TIMESTAMP WHERE matricula = %s"
        values.append(matricula)
    else:
        sql = f"INSERT INTO socioeconomic_studies (matricula, status, {columns}) VALUES (%s, 'En revisión', {placeholders})"
        values.insert(0, matricula)

    try:
        cursor.execute(sql, values)
        conn.commit()
        return True
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"❌ ERROR EN BASE DE DATOS:")
        print(f"Error: {e}")
        print(f"Tipo de error: {type(e).__name__}")
        print(f"\nTraceback completo:\n{error_details}")
        print(f"\nCampos enviados: {list(form_data.keys())}")
        print(f"Total de campos: {len(form_data)}")
        return False, str(e)
    finally:
        conn.close()

def update_study_status(matricula, new_status, feedback=None):
    conn = connect_db()
    if not conn:
        return False
    
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "UPDATE socioeconomic_studies SET status = %s, feedback = %s, updated_at = CURRENT_TIMESTAMP WHERE matricula = %s",
            (new_status, feedback, matricula)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

def get_study_data(matricula):
    """Devuelve un diccionario con los datos del estudio"""
    conn = connect_db()
    if not conn:
        return None
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM socioeconomic_studies WHERE matricula = %s", (matricula,))
    result = cursor.fetchone()
    conn.close()
    return result

def save_uploaded_file(matricula, file_name, file_type, file_path):
    conn = connect_db()
    if not conn:
        return False
    
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO uploaded_files (matricula, file_name, file_type, file_path) VALUES (%s, %s, %s, %s)",
            (matricula, file_name, file_type, file_path)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

def get_student_files(matricula):
    conn = connect_db()
    if not conn:
        return []
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM uploaded_files WHERE matricula = %s ORDER BY uploaded_at DESC", (matricula,))
    results = cursor.fetchall()
    conn.close()
    
    # Convertir a tuplas para mantener compatibilidad
    return [(row['id'], row['matricula'], row['file_name'], row['file_type'], row['file_path'], row['uploaded_at']) for row in results]

def update_student_password(matricula, new_password):
    conn = connect_db()
    if not conn:
        return False
    
    cursor = conn.cursor()
    hashed_password = hash_password(new_password)
    
    try:
        cursor.execute("UPDATE students SET password = %s WHERE matricula = %s", (hashed_password, matricula))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

def add_admin(username, password):
    conn = connect_db()
    if not conn:
        return False
    
    cursor = conn.cursor()
    hashed_password = hash_password(password)
    
    try:
        cursor.execute("INSERT INTO admins (username, password) VALUES (%s, %s)", (username, hashed_password))
        conn.commit()
        return True
    except Error as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

def delete_admin(username):
    if username == 'admin':
        return False
    
    conn = connect_db()
    if not conn:
        return False
    
    cursor = conn.cursor()
    
    try:
        cursor.execute("DELETE FROM admins WHERE username = %s", (username,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

def get_all_admins():
    conn = connect_db()
    if not conn:
        return []
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT username FROM admins ORDER BY username")
    results = cursor.fetchall()
    conn.close()
    return [row['username'] for row in results]

def update_admin_password(username, new_password):
    conn = connect_db()
    if not conn:
        return False
    
    cursor = conn.cursor()
    hashed_password = hash_password(new_password)
    
    try:
        cursor.execute("UPDATE admins SET password = %s WHERE username = %s", (hashed_password, username))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

def verify_student_password(matricula, password):
    """Verifica si la contraseña del estudiante es correcta."""
    conn = connect_db()
    if not conn:
        return False
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("SELECT password FROM students WHERE matricula = %s", (matricula,))
        result = cursor.fetchone()
        
        if result:
            return check_password(result['password'], password)
        return False
    except Exception as e:
        print(f"Error verificando contraseña: {e}")
        return False
    finally:
        conn.close()

def change_student_password(matricula, current_password, new_password):
    """
    Cambia la contraseña del estudiante después de verificar la contraseña actual.
    Retorna (success: bool, message: str)
    """
    if not verify_student_password(matricula, current_password):
        return False, "La contraseña actual es incorrecta"
    
    conn = connect_db()
    if not conn:
        return False, "Error de conexión a la base de datos"
    
    cursor = conn.cursor()
    hashed_password = hash_password(new_password)
    
    try:
        cursor.execute("UPDATE students SET password = %s WHERE matricula = %s", 
                      (hashed_password, matricula))
        conn.commit()
        return True, "Contraseña actualizada exitosamente"
    except Exception as e:
        print(f"Error actualizando contraseña: {e}")
        return False, f"Error al actualizar la contraseña: {str(e)}"
    finally:
        conn.close()

def get_system_statistics():
    """
    Obtiene todas las estadísticas del sistema.
    Retorna un diccionario con las estadísticas.
    """
    conn = connect_db()
    if not conn:
        return {
            'total_students': 0,
            'pending': 0,
            'accepted': 0,
            'rejected': 0,
            'not_submitted': 0,
            'total_files': 0,
            'students_with_files': 0
        }
    
    cursor = conn.cursor(dictionary=True)
    
    stats = {
        'total_students': 0,
        'pending': 0,
        'accepted': 0,
        'rejected': 0,
        'not_submitted': 0,
        'total_files': 0,
        'students_with_files': 0
    }
    
    try:
        cursor.execute("SELECT COUNT(*) as total FROM students")
        stats['total_students'] = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as pending FROM socioeconomic_studies WHERE status = 'En revisión'")
        stats['pending'] = cursor.fetchone()['pending']
        
        cursor.execute("SELECT COUNT(*) as accepted FROM socioeconomic_studies WHERE status = 'Aceptado'")
        stats['accepted'] = cursor.fetchone()['accepted']
        
        cursor.execute("SELECT COUNT(*) as rejected FROM socioeconomic_studies WHERE status = 'No aceptado'")
        stats['rejected'] = cursor.fetchone()['rejected']
        
        cursor.execute("""
            SELECT COUNT(*) as not_sub FROM students s 
            LEFT JOIN socioeconomic_studies ss ON s.matricula = ss.matricula 
            WHERE ss.matricula IS NULL
        """)
        stats['not_submitted'] = cursor.fetchone()['not_sub']
        
        cursor.execute("SELECT COUNT(*) as files FROM uploaded_files")
        stats['total_files'] = cursor.fetchone()['files']
        
        cursor.execute("SELECT COUNT(DISTINCT matricula) as with_files FROM uploaded_files")
        stats['students_with_files'] = cursor.fetchone()['with_files']
        
    except Exception as e:
        print(f"Error obteniendo estadísticas: {e}")
    finally:
        conn.close()
    
    return stats

def get_all_students_for_export():
    """
    Obtiene todos los estudiantes con sus datos para exportación.
    Retorna una lista de diccionarios con la información relevante.
    """
    conn = connect_db()
    if not conn:
        return []
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT 
                s.matricula, 
                s.full_name, 
                COALESCE(ss.status, 'No subido') as status,
                ss.gastos_manutencion, 
                ss.ingreso_total_mensual, 
                ss.carrera, 
                ss.updated_at
            FROM students s 
            LEFT JOIN socioeconomic_studies ss ON s.matricula = ss.matricula
            ORDER BY s.full_name
        """)
        results = cursor.fetchall()
        return results
        
    except Exception as e:
        print(f"Error obteniendo datos para exportar: {e}")
        return []
    finally:
        conn.close()

def get_cycle_reset_stats():
    """
    Obtiene las estadísticas necesarias para el reinicio de ciclo.
    Retorna un diccionario con los conteos por estado.
    """
    conn = connect_db()
    if not conn:
        return {'accepted': 0, 'pending': 0, 'rejected': 0}
    
    cursor = conn.cursor(dictionary=True)
    
    stats = {
        'accepted': 0,
        'pending': 0,
        'rejected': 0
    }
    
    try:
        cursor.execute("SELECT COUNT(*) as total FROM socioeconomic_studies WHERE status = 'Aceptado'")
        stats['accepted'] = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM socioeconomic_studies WHERE status = 'En revisión'")
        stats['pending'] = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM socioeconomic_studies WHERE status = 'No aceptado'")
        stats['rejected'] = cursor.fetchone()['total']
        
    except Exception as e:
        print(f"Error obteniendo estadísticas de ciclo: {e}")
    finally:
        conn.close()
    
    return stats

def reset_accepted_studies_to_new_cycle():
    """
    Reinicia todos los estudios socioeconómicos aceptados para un nuevo ciclo escolar.
    Cambia el estado de 'Aceptado' a 'No subido'.
    
    Retorna: (cantidad_afectados, mensaje_error)
    """
    conn = connect_db()
    if not conn:
        return 0, "Error de conexión a la base de datos"
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("SELECT COUNT(*) as total FROM socioeconomic_studies WHERE status = 'Aceptado'")
        count = cursor.fetchone()['total']
        
        if count == 0:
            return 0, "No hay estudios aceptados para reiniciar"
        
        cursor.execute("""
            UPDATE socioeconomic_studies 
            SET status = 'No subido', 
                feedback = 'Ciclo escolar reiniciado. Por favor, envía tu nuevo estudio socioeconómico.',
                updated_at = CURRENT_TIMESTAMP
            WHERE status = 'Aceptado'
        """)
        
        conn.commit()
        return count, None
        
    except Exception as e:
        print(f"Error al reiniciar estudios: {e}")
        return 0, f"Error al reiniciar estudios: {str(e)}"
    finally:
        conn.close()
# database.py - VERSIÓN CON DICCIONARIOS (SOLUCIÓN PROFESIONAL)
import sqlite3
import bcrypt
import json

def connect_db():
    conn = sqlite3.connect('university.db')
    conn.row_factory = sqlite3.Row  # ✅ ESTO CONVIERTE RESULTADOS EN DICCIONARIOS
    return conn

def create_tables():
    conn = sqlite3.connect('university.db')  # Sin row_factory para CREATE TABLE
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT
    );
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS socioeconomic_studies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula TEXT UNIQUE NOT NULL,
        status TEXT NOT NULL DEFAULT 'No subido',
        feedback TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        
        solicita_beca_alimentaria TEXT,
        
        -- SECCIÓN 1: DATOS PERSONALES --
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
        
        -- SECCIÓN 2: GASTOS --
        gastos_manutencion REAL,
        gastos_medicos_causa TEXT,
        gastos_medicos_monto REAL,
        personas_comparte_renta INTEGER,
        pago_renta_mensual REAL,
        renta_vive_familiares TEXT,
        renta_personas_habitan INTEGER,
        renta_parentesco_con_usted TEXT,
        medio_transporte TEXT,
        vehiculo_marca TEXT,
        vehiculo_modelo TEXT,
        tiene_celular TEXT,
        modelo_celular TEXT,
        otros_aparatos TEXT,
        esta_empleado TEXT,
        centro_trabajo TEXT,
        ingreso_mensual_empleo REAL,
        domicilio_trabajo TEXT,
        es_jefe_familia TEXT,
        personas_dependen_ud INTEGER,
        
        -- SECCIÓN 3: MEDIOS --
        medios_estudio TEXT,
        tipo_internet TEXT,
        medio_faltante TEXT,
        
        -- SECCIÓN 4a: DEPENDIENTE --
        dep_ap_paterno TEXT,
        dep_ap_materno TEXT,
        dep_nombres TEXT,
        dep_sexo TEXT,
        dep_celular TEXT,
        dep_estado_civil TEXT,
        dep_edad INTEGER,
        dep_tel_fijo TEXT,
        dep_parentesco TEXT,
        dep_calle TEXT,
        dep_num TEXT,
        dep_colonia TEXT,
        dep_municipio TEXT,
        dep_region TEXT,
        dep_estado TEXT,
        dep_escolaridad TEXT,
        dep_tipo_trabajo TEXT,
        dep_ocupacion_tipo TEXT,
        dep_ocupacion_especificar TEXT,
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
        dep_es_productor_agropecuario TEXT,
        dep_tipo_cultivo TEXT,
        dep_tipo_ganado TEXT,
        dep_tiene_rancho TEXT,
        dep_tiene_parcela TEXT,
        implementos_agricolas TEXT,
        dep_tiene_ganado TEXT,
        dep_tiene_terrenos TEXT,
        dep_num_terrenos INTEGER,
        dep_tiene_casas TEXT,
        dep_num_casas INTEGER,
        dep_tiene_departamentos TEXT,
        dep_num_departamentos INTEGER,
        dep_tiene_negocio TEXT,
        dep_tipo_negocio TEXT,
        dep_otros_bienes_especificar TEXT,
        dep_asistencia_imss TEXT,
        dep_asistencia_issste TEXT,
        dep_asistencia_pemex TEXT,
        dep_asistencia_ssa TEXT,
        dep_asistencia_particulares TEXT,
        dep_asistencia_otros TEXT,
        
        -- SECCIÓN 4b: TERCERO --
        tercero_ap_paterno TEXT,
        tercero_ap_materno TEXT,
        tercero_nombres TEXT,
        tercero_parentesco TEXT,
        tercero_estado_civil TEXT,
        tercero_edad INTEGER,
        tercero_tel_fijo TEXT,
        tercero_celular TEXT,
        tercero_ocupacion TEXT,
        
        -- SECCIÓN 5: RESPONSABLE (CAMPOS COMPLETOS) --
        resp_ap_paterno TEXT,
        resp_ap_materno TEXT,
        resp_nombres TEXT,
        resp_parentesco TEXT,
        resp_estado_civil TEXT,
        resp_edad INTEGER,
        resp_sex TEXT,
        resp_tel_fijo TEXT,
        resp_celular TEXT,
        resp_calle TEXT,
        resp_num TEXT,
        resp_colonia TEXT,
        resp_municipio TEXT,
        resp_region TEXT,
        resp_estado TEXT,
        resp_escolaridad TEXT,
        resp_tipo_trabajo TEXT,
        resp_ocupacion_tipo TEXT,
        resp_ocupacion_especificar TEXT,
        resp_comerciante_negocio_propio TEXT,
        resp_comerciante_producto TEXT,
        resp_jubilado_empresa TEXT,
        resp_ocupacion_otro TEXT,
        resp_empresa_nombre TEXT,
        resp_empresa_area TEXT,
        resp_empresa_cargo TEXT,
        resp_empresa_antiguedad TEXT,
        resp_empresa_telefono TEXT,
        resp_empresa_calle TEXT,
        resp_empresa_no TEXT,
        resp_empresa_colonia TEXT,
        resp_empresa_localidad TEXT,
        resp_empresa_municipio TEXT,
        resp_empresa_region TEXT,
        resp_empresa_estado TEXT,
        
        -- SECCIÓN 6: INGRESOS --
        personas_trabajan INTEGER,
        ingreso_padre REAL,
        ingreso_madre REAL,
        espec_otros TEXT,
        ingreso_otros REAL,
        apoyo_gobierno TEXT,
        tipo_apoyo_gobierno TEXT,
        folio_apoyo TEXT,
        monto_apoyo REAL,
        apoyo_privado TEXT,
        monto_apoyo_privado REAL,
        apoyo_estudios_economico TEXT,
        apoyo_estudios_en_especie TEXT,
        apoyo_estudios_especie_especificar TEXT,
        apoyo_estudios_monto REAL,
        apoyo_estudios_periodo TEXT,
        apoyo_estudios_dependencia TEXT,
        total_dependientes_ingreso INTEGER,
        ingreso_total_mensual REAL,
        
        -- SECCIÓN 7: GASTOS --
        gasto_agua REAL,
        gasto_luz REAL,
        gasto_telefono REAL,
        gasto_gas REAL,
        gasto_educacion REAL,
        gasto_transporte REAL,
        gasto_renta REAL,
        gasto_tv_cable REAL,
        gasto_internet REAL,
        gasto_otros_tipo TEXT,
        gasto_otros_monto REAL,
        gasto_alimentacion REAL,
        gasto_vestido REAL,
        gasto_medico REAL,
        gasto_diversion REAL,
        gasto_otros_varios_tipo TEXT,
        gasto_otros_varios_monto REAL,
        gasto_total REAL,
        
        -- SECCIÓN 8: DEPENDIENTES --
        num_hermanos INTEGER,
        dependientes_data TEXT,
        
        -- SECCIÓN 9: VIVIENDA --
        casa_familiar_es TEXT,
        tipo_vivienda TEXT,
        mat_paredes TEXT,
        mat_piso TEXT,
        mat_techo TEXT,
        servicios_publicos TEXT,
        servicios_publicos_otros TEXT,
        servicios_vivienda TEXT,
        servicios_vivienda_otros TEXT,
        electrodomesticos TEXT,
        personas_habitan_total INTEGER,
        num_cuartos INTEGER,
        num_banios INTEGER,
        num_banios_completos INTEGER,
        num_banios_medios INTEGER,
        tipo_cocina TEXT,
        espacios_vivienda TEXT,
        espacios_vivienda_cantidad TEXT,
        num_focos TEXT,
        tiene_automovil TEXT,
        auto_marca TEXT,
        auto_modelo TEXT,
        auto_anio INTEGER,
        
        FOREIGN KEY (matricula) REFERENCES students (matricula)
    );
    """)
    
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
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(hashed_password, user_password):
    return bcrypt.checkpw(user_password.encode('utf-8'), hashed_password)

create_tables()

def create_initial_admin():
    conn = sqlite3.connect('university.db')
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
    results = [tuple(row) for row in cursor.fetchall()]  # Convertir Row a tuple
    conn.close()
    return results

def get_student_status(matricula):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT status, feedback FROM socioeconomic_studies WHERE matricula = ?", (matricula,))
    result = cursor.fetchone()
    conn.close()
    return (result['status'], result['feedback']) if result else ("No subido", None)
    
def add_student(matricula, full_name, password):
    conn = sqlite3.connect('university.db')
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
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM socioeconomic_studies WHERE matricula = ?", (matricula,))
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
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "UPDATE socioeconomic_studies SET status = ?, feedback = ?, updated_at = CURRENT_TIMESTAMP WHERE matricula = ?",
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
    """✅ AHORA DEVUELVE UN DICCIONARIO"""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM socioeconomic_studies WHERE matricula = ?", (matricula,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None  # ✅ CONVERTIR Row A DICT

def save_uploaded_file(matricula, file_name, file_type, file_path):
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO uploaded_files (matricula, file_name, file_type, file_path) VALUES (?, ?, ?, ?)",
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
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM uploaded_files WHERE matricula = ? ORDER BY uploaded_at DESC", (matricula,))
    results = [tuple(row) for row in cursor.fetchall()]
    conn.close()
    return results

def update_student_password(matricula, new_password):
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    hashed_password = hash_password(new_password)
    
    try:
        cursor.execute("UPDATE students SET password = ? WHERE matricula = ?", (hashed_password, matricula))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

def add_admin(username, password):
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    hashed_password = hash_password(password)
    
    try:
        cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)", (username, hashed_password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def delete_admin(username):
    if username == 'admin':
        return False
    
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("DELETE FROM admins WHERE username = ?", (username,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

def get_all_admins():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM admins ORDER BY username")
    results = [row['username'] for row in cursor.fetchall()]
    conn.close()
    return results

def update_admin_password(username, new_password):
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    hashed_password = hash_password(new_password)
    
    try:
        cursor.execute("UPDATE admins SET password = ? WHERE username = ?", (hashed_password, username))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        conn.close()

# Añade estas funciones al final de tu database.py

def verify_student_password(matricula, password):
    """Verifica si la contraseña del estudiante es correcta."""
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT password FROM students WHERE matricula = ?", (matricula,))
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
    # Primero verificar la contraseña actual
    if not verify_student_password(matricula, current_password):
        return False, "La contraseña actual es incorrecta"
    
    # Si la verificación pasa, actualizar la contraseña
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    hashed_password = hash_password(new_password)
    
    try:
        cursor.execute("UPDATE students SET password = ? WHERE matricula = ?", 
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
    cursor = conn.cursor()
    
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
        # Total de estudiantes
        cursor.execute("SELECT COUNT(*) as total FROM students")
        stats['total_students'] = cursor.fetchone()['total']
        
        # Estudios pendientes (en revisión)
        cursor.execute("SELECT COUNT(*) as pending FROM socioeconomic_studies WHERE status = 'En revisión'")
        stats['pending'] = cursor.fetchone()['pending']
        
        # Estudios aceptados
        cursor.execute("SELECT COUNT(*) as accepted FROM socioeconomic_studies WHERE status = 'Aceptado'")
        stats['accepted'] = cursor.fetchone()['accepted']
        
        # Estudios rechazados
        cursor.execute("SELECT COUNT(*) as rejected FROM socioeconomic_studies WHERE status = 'No aceptado'")
        stats['rejected'] = cursor.fetchone()['rejected']
        
        # Estudiantes sin subir
        cursor.execute("""
            SELECT COUNT(*) as not_sub FROM students s 
            LEFT JOIN socioeconomic_studies ss ON s.matricula = ss.matricula 
            WHERE ss.matricula IS NULL
        """)
        stats['not_submitted'] = cursor.fetchone()['not_sub']
        
        # Total de archivos
        cursor.execute("SELECT COUNT(*) as files FROM uploaded_files")
        stats['total_files'] = cursor.fetchone()['files']
        
        # Estudiantes con archivos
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
    cursor = conn.cursor()
    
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
        
        # Convertir a lista de diccionarios
        students_data = []
        for row in results:
            students_data.append({
                'matricula': row['matricula'],
                'full_name': row['full_name'],
                'status': row['status'],
                'gastos_manutencion': row['gastos_manutencion'],
                'ingreso_total_mensual': row['ingreso_total_mensual'],
                'carrera': row['carrera'],
                'updated_at': row['updated_at']
            })
        
        return students_data
        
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
    cursor = conn.cursor()
    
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
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    
    try:
        # Contar cuántos estudios serán afectados
        cursor.execute("SELECT COUNT(*) as total FROM socioeconomic_studies WHERE status = 'Aceptado'")
        count = cursor.fetchone()[0]  # Usar índice 0 porque no hay row_factory aquí
        
        if count == 0:
            return 0, "No hay estudios aceptados para reiniciar"
        
        # Cambiar el estado de todos los estudios aceptados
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
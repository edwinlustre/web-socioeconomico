# fix_database.py - Script para recrear la base de datos
import os
import sqlite3
import bcrypt

def recreate_database():
    """Elimina la BD existente y crea una nueva con la estructura completa."""
    
    # 1. Eliminar BD existente si existe
    if os.path.exists('university.db'):
        print("🗑️ Eliminando base de datos anterior...")
        os.remove('university.db')
        print("✅ Base de datos anterior eliminada")
    
    # 2. Crear nueva BD con estructura completa
    print("🔨 Creando nueva base de datos...")
    
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    
    # Tabla de estudiantes
    cursor.execute("""
    CREATE TABLE students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT
    );
    """)
    
    # Tabla de administradores
    cursor.execute("""
    CREATE TABLE admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    );
    """)

    # Tabla COMPLETA para estudios socioeconómicos
    cursor.execute("""
    CREATE TABLE socioeconomic_studies (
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
        medios_estudio TEXT,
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
        tipo_apoyo_gobierno TEXT,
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
        dependientes_data TEXT,
        
        -- SECCIÓN 9: INFORMACIÓN ADICIONAL --
        casa_familiar_es TEXT,
        tipo_vivienda TEXT,
        mat_paredes TEXT,
        mat_piso TEXT,
        mat_techo TEXT,
        servicios_publicos TEXT,
        servicios_vivienda TEXT,
        electrodomesticos TEXT,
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
    CREATE TABLE uploaded_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula TEXT NOT NULL,
        file_name TEXT NOT NULL,
        file_type TEXT NOT NULL,
        file_path TEXT NOT NULL,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (matricula) REFERENCES students (matricula)
    );
    """)
    
    # Crear admin por defecto
    def hash_password(password):
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    hashed_pass = hash_password('admin123')
    cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)", ('admin', hashed_pass))
    
    conn.commit()
    conn.close()
    
    print("✅ Nueva base de datos creada con estructura completa")
    print("👤 Usuario admin creado: admin / admin123")
    
    return True

if __name__ == "__main__":
    print("🔄 Recreando base de datos...")
    recreate_database()
    print("🎉 ¡Listo! La base de datos ha sido recreada correctamente.")
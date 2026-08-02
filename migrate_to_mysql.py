#!/usr/bin/env python3
# migrate_to_mysql.py - Script de migración automática SQLite → MySQL (VERSIÓN CORREGIDA)
"""
Este script migra todos los datos de tu base de datos SQLite a MySQL.

Uso:
    python migrate_to_mysql.py

Requisitos:
    - Tener MySQL instalado y corriendo
    - Tener la base de datos 'university_db' creada en MySQL
    - Configurar el archivo .env con las credenciales de MySQL
    - Tener el archivo university.db en el mismo directorio
"""

import sqlite3
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
import sys
from datetime import datetime

# Cargar variables de entorno
load_dotenv()

# Configuración MySQL desde .env
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'university_db'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'port': int(os.getenv('DB_PORT', 3306)),
    'charset': 'utf8mb4',
    'use_unicode': True
}

def check_prerequisites():
    """Verificar que todo esté listo para migrar"""
    print("🔍 Verificando prerequisitos...\n")
    
    # Verificar archivo .env
    if not os.path.exists('.env'):
        print("❌ ERROR: No se encontró el archivo .env")
        print("   Crea un archivo .env con las credenciales de MySQL")
        return False
    
    # Verificar archivo SQLite
    if not os.path.exists('university.db'):
        print("❌ ERROR: No se encontró university.db")
        print("   Asegúrate de que el archivo esté en el mismo directorio")
        return False
    
    # Verificar conexión MySQL
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        print(f"✅ Conexión a MySQL exitosa ({DB_CONFIG['host']}:{DB_CONFIG['port']})")
        
        cursor = conn.cursor()
        cursor.execute(f"USE {DB_CONFIG['database']}")
        print(f"✅ Base de datos '{DB_CONFIG['database']}' encontrada")
        
        conn.close()
        return True
        
    except Error as e:
        print(f"❌ ERROR conectando a MySQL: {e}")
        print("\nVerifica:")
        print("  1. MySQL está corriendo")
        print("  2. Las credenciales en .env son correctas")
        print(f"  3. La base de datos '{DB_CONFIG['database']}' existe")
        return False

def clear_mysql_tables():
    """Limpiar tablas MySQL antes de migrar"""
    print("\n🗑️  Limpiando tablas MySQL...")
    
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Deshabilitar foreign key checks temporalmente
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        
        tables = ['uploaded_files', 'socioeconomic_studies', 'admins', 'students']
        for table in tables:
            try:
                cursor.execute(f"TRUNCATE TABLE {table}")
                print(f"  ✓ Tabla {table} limpiada")
            except Error:
                print(f"  ⚠ Tabla {table} no existe (se creará)")
        
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conn.commit()
        conn.close()
        
        return True
        
    except Error as e:
        print(f"❌ Error limpiando tablas: {e}")
        return False

def migrate_table(sqlite_cursor, mysql_cursor, mysql_conn, table_name):
    """
    Migrar una tabla específica
    
    Args:
        sqlite_cursor: Cursor de SQLite
        mysql_cursor: Cursor de MySQL
        mysql_conn: Conexión de MySQL
        table_name: Nombre de la tabla
    """
    try:
        # Obtener datos de SQLite
        sqlite_cursor.execute(f"SELECT * FROM {table_name}")
        rows = sqlite_cursor.fetchall()
        
        if not rows:
            print(f"  ⚠ Tabla '{table_name}' vacía, omitiendo...")
            return 0
        
        # Obtener nombres de columnas
        column_names = [description[0] for description in sqlite_cursor.description]
        
        # Guardar índice de 'id' antes de removerlo
        id_index = None
        if 'id' in column_names:
            id_index = column_names.index('id')
            column_names_clean = [col for col in column_names if col != 'id']
        else:
            column_names_clean = column_names
        
        # Preparar INSERT
        placeholders = ', '.join(['%s'] * len(column_names_clean))
        columns_str = ', '.join(column_names_clean)
        sql = f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})"
        
        # Insertar datos
        count = 0
        for row in rows:
            # Convertir Row a lista
            row_data = list(row)
            
            # Remover 'id' si existe
            if id_index is not None:
                row_data.pop(id_index)
            
            mysql_cursor.execute(sql, row_data)
            count += 1
        
        mysql_conn.commit()
        return count
        
    except Exception as e:
        print(f"  ❌ Error migrando {table_name}: {e}")
        mysql_conn.rollback()
        return 0

def migrate_data():
    """Función principal de migración"""
    print("\n" + "="*60)
    print("🚀 MIGRACIÓN SQLite → MySQL")
    print("="*60)
    
    # Verificar prerequisitos
    if not check_prerequisites():
        return False
    
    # Confirmar limpieza de tablas
    print("\n⚠️  ADVERTENCIA: Se limpiarán todas las tablas en MySQL")
    response = input("¿Deseas continuar? (sí/no): ")
    
    if response.lower() not in ['sí', 'si', 's', 'yes', 'y']:
        print("❌ Migración cancelada por el usuario")
        return False
    
    # Limpiar tablas
    if not clear_mysql_tables():
        return False
    
    print("\n🔄 Iniciando migración de datos...")
    
    # Conectar a ambas bases de datos
    sqlite_conn = sqlite3.connect('university.db')
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()
    
    mysql_conn = mysql.connector.connect(**DB_CONFIG)
    mysql_cursor = mysql_conn.cursor()
    
    try:
        # Migrar cada tabla
        tables = [
            ('students', '📚 Estudiantes'),
            ('admins', '👥 Administradores'),
            ('socioeconomic_studies', '📄 Estudios Socioeconómicos'),
            ('uploaded_files', '📎 Archivos Subidos')
        ]
        
        total_migrated = 0
        results = []
        
        for table_name, display_name in tables:
            print(f"\n{display_name}...")
            count = migrate_table(sqlite_cursor, mysql_cursor, mysql_conn, table_name)
            results.append((display_name, count))
            total_migrated += count
            print(f"  ✅ {count} registros migrados")
        
        # Resumen
        print("\n" + "="*60)
        print("📊 RESUMEN DE MIGRACIÓN")
        print("="*60)
        for name, count in results:
            print(f"{name}: {count} registros")
        print(f"\nTotal migrado: {total_migrated} registros")
        print("="*60)
        
        print("\n🎉 ¡Migración completada exitosamente!")
        print("\n✅ Próximos pasos:")
        print("   1. Prueba tu aplicación con: streamlit run app.py")
        print("   2. Verifica que puedas hacer login")
        print("   3. Guarda backup de university.db por seguridad")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error durante la migración: {e}")
        import traceback
        print(traceback.format_exc())
        mysql_conn.rollback()
        return False
        
    finally:
        sqlite_conn.close()
        mysql_conn.close()

def verify_migration():
    """Verificar que la migración fue exitosa"""
    print("\n🔍 Verificando migración...")
    
    try:
        # Contar registros en SQLite
        sqlite_conn = sqlite3.connect('university.db')
        sqlite_cursor = sqlite_conn.cursor()
        
        sqlite_cursor.execute("SELECT COUNT(*) FROM students")
        sqlite_count = sqlite_cursor.fetchone()[0]
        sqlite_conn.close()
        
        # Contar registros en MySQL
        mysql_conn = mysql.connector.connect(**DB_CONFIG)
        mysql_cursor = mysql_conn.cursor()
        
        mysql_cursor.execute("SELECT COUNT(*) FROM students")
        mysql_count = mysql_cursor.fetchone()[0]
        mysql_conn.close()
        
        if sqlite_count == mysql_count:
            print(f"✅ Verificación exitosa: {mysql_count} estudiantes migrados correctamente")
            return True
        else:
            print(f"⚠️  ADVERTENCIA: SQLite tiene {sqlite_count} estudiantes, MySQL tiene {mysql_count}")
            return False
            
    except Exception as e:
        print(f"❌ Error verificando: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "🔧 SCRIPT DE MIGRACIÓN SQLite → MySQL" + "\n")
    
    # Ejecutar migración
    success = migrate_data()
    
    if success:
        # Verificar migración
        verify_migration()
        
        print("\n" + "="*60)
        print("✨ PROCESO COMPLETADO")
        print("="*60)
        print("\n💡 Recuerda:")
        print("   - Guarda un backup de university.db")
        print("   - Prueba toda la funcionalidad de tu app")
        print("   - El archivo .env NO debe subirse a Git")
        print("\n")
        sys.exit(0)
    else:
        print("\n❌ La migración falló. Revisa los errores anteriores.")
        sys.exit(1)
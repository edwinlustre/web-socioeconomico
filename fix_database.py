import sqlite3

def add_missing_column():
    conn = sqlite3.connect('university.db')
    cursor = conn.cursor()
    
    try:
        # Agregar la columna faltante
        cursor.execute("""
            ALTER TABLE socioeconomic_studies 
            ADD COLUMN resp_sex TEXT
        """)
        conn.commit()
        print("✅ Columna 'resp_sex' agregada exitosamente")
    except sqlite3.OperationalError as e:
        if "duplicate column" in str(e).lower():
            print("ℹ️ La columna ya existe")
        else:
            print(f"❌ Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_missing_column()
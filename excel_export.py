# excel_export.py - Exportación de reportes en Excel con hojas por campus (MYSQL)
import pandas as pd
import json
from io import BytesIO
from database import connect_db
import os
from difflib import SequenceMatcher

def calcular_ingreso_percapita(study_data):
    """
    Calcula el ingreso per cápita sumando todos los ingresos familiares
    y dividiéndolo entre el total de dependientes del ingreso.
    """
    if not study_data:
        return 0.0
    
    # Sumar todos los ingresos
    ingreso_padre = float(study_data.get('ingreso_padre', 0) or 0)
    ingreso_madre = float(study_data.get('ingreso_madre', 0) or 0)
    ingreso_otros = float(study_data.get('ingreso_otros', 0) or 0)
    monto_apoyo = float(study_data.get('monto_apoyo', 0) or 0)
    monto_apoyo_privado = float(study_data.get('monto_apoyo_privado', 0) or 0)
    apoyo_estudios_monto = float(study_data.get('apoyo_estudios_monto', 0) or 0)
    
    ingreso_total = (ingreso_padre + ingreso_madre + ingreso_otros + 
                     monto_apoyo + monto_apoyo_privado + apoyo_estudios_monto)
    
    # Obtener total de dependientes
    total_dependientes = int(study_data.get('total_dependientes_ingreso', 1) or 1)
    
    if total_dependientes == 0:
        total_dependientes = 1  # Evitar división por cero
    
    return round(ingreso_total / total_dependientes, 2)

def calcular_pago_servicios(study_data):
    """
    Calcula el pago total de servicios del hogar.
    """
    if not study_data:
        return 0.0
    
    servicios = [
        'gasto_agua', 'gasto_luz', 'gasto_telefono', 'gasto_gas',
        'gasto_educacion', 'gasto_transporte', 'gasto_renta', 
        'gasto_tv_cable', 'gasto_internet', 'gasto_otros_monto'
    ]
    
    total = sum(float(study_data.get(campo, 0) or 0) for campo in servicios)
    return round(total, 2)

def contar_dependientes_estudiando(study_data):
    """
    Cuenta cuántos dependientes están estudiando (tienen "Comprobante de estudios").
    """
    if not study_data:
        return 0
    
    dependientes_json = study_data.get('dependientes_data', '[]')
    
    try:
        if isinstance(dependientes_json, str):
            dependientes = json.loads(dependientes_json)
        elif isinstance(dependientes_json, list):
            dependientes = dependientes_json
        else:
            return 0
    except (json.JSONDecodeError, TypeError):
        return 0
    
    # Contar los que tienen "Comprobante de estudios"
    count = sum(1 for dep in dependientes 
                if dep.get('comprobante') == 'Comprobante de estudios')
    
    return count

def calcular_nivel_socioeconomico(ingreso_percapita):
    """
    Calcula el nivel socioeconómico basado en el ingreso per cápita.
    
    Tabla 2. Nivel socioeconómico
    Puntos | Salarios | Ingreso mínimo mensual per cápita ($)
    5      | 1        | 0 – 640.74
    4      | 2        | 640.75 – 1281.48
    3      | 3        | 1281.49 – 1922.22
    1      | 4        | 1922.23 – 2562.97
    0      | >4       | Mayor de 2562.97
    """
    if ingreso_percapita <= 640.74:
        return 5
    elif 640.75 <= ingreso_percapita <= 1281.48:
        return 4
    elif 1281.49 <= ingreso_percapita <= 1922.22:
        return 3
    elif 1922.23 <= ingreso_percapita <= 2562.97:
        return 1
    else:  # Mayor de 2562.97
        return 0

def buscar_grado_marginacion(estado, municipio):
    """
    Busca el grado de marginación en el CSV basándose en estado y municipio.
    Maneja búsquedas flexibles (mayúsculas/minúsculas, coincidencias parciales).
    """
    csv_path = "Base_Indice_de_marginacion_municipal_90-15.csv"
    
    # Verificar si el archivo existe
    if not os.path.exists(csv_path):
        return "Archivo CSV no encontrado"
    
    try:
        # Leer el CSV
        df = pd.read_csv(csv_path, encoding='latin-1')
        
        # Verificar que las columnas necesarias existen
        if 'ENT' not in df.columns or 'MUN' not in df.columns or 'GM' not in df.columns:
            return "CSV sin columnas requeridas"
        
        # Normalizar las entradas del usuario
        estado_norm = estado.strip().lower() if estado else ""
        municipio_norm = municipio.strip().lower() if municipio else ""
        
        if not estado_norm or not municipio_norm:
            return "Datos incompletos"
        
        # Normalizar las columnas del DataFrame
        df['ENT_NORM'] = df['ENT'].astype(str).str.strip().str.lower()
        df['MUN_NORM'] = df['MUN'].astype(str).str.strip().str.lower()
        
        # PASO 1: Filtrar por estado (coincidencia exacta o contenida)
        estado_matches = df[
            (df['ENT_NORM'] == estado_norm) | 
            (df['ENT_NORM'].str.contains(estado_norm, na=False, regex=False)) |
            (df['ENT_NORM'].apply(lambda x: estado_norm in x))
        ]
        
        if estado_matches.empty:
            return "Estado no encontrado"
        
        # PASO 2: Buscar municipio dentro de los resultados filtrados por estado
        # Función auxiliar para calcular similitud
        def similitud_texto(texto1, texto2):
            return SequenceMatcher(None, texto1, texto2).ratio()
        
        mejores_matches = []
        
        for idx, row in estado_matches.iterrows():
            mun_csv = row['MUN_NORM']
            
            # Coincidencia exacta
            if mun_csv == municipio_norm:
                return row['GM'] if pd.notna(row['GM']) else "Sin dato"
            
            # Coincidencia parcial (municipio del usuario está contenido en CSV)
            if municipio_norm in mun_csv or mun_csv in municipio_norm:
                similitud = similitud_texto(municipio_norm, mun_csv)
                mejores_matches.append((similitud, row['GM'] if pd.notna(row['GM']) else "Sin dato"))
        
        # Si encontramos coincidencias parciales, devolver la mejor
        if mejores_matches:
            mejores_matches.sort(reverse=True)
            return mejores_matches[0][1]
        
        # PASO 3: Si no hay coincidencias directas, buscar por similitud
        for idx, row in estado_matches.iterrows():
            mun_csv = row['MUN_NORM']
            similitud = similitud_texto(municipio_norm, mun_csv)
            
            # Si la similitud es mayor a 0.6, considerar como coincidencia
            if similitud > 0.6:
                mejores_matches.append((similitud, row['GM'] if pd.notna(row['GM']) else "Sin dato"))
        
        if mejores_matches:
            mejores_matches.sort(reverse=True)
            return mejores_matches[0][1]
        
        return "Municipio no encontrado"
        
    except Exception as e:
        return f"Error: {str(e)}"

def determinar_campus(matricula):
    """
    Determina el campus según los primeros 2 dígitos de la matrícula.
    01 = San Jacinto
    02 = Juxtlahuaca
    03 = Nopala
    """
    if not matricula or len(str(matricula)) < 2:
        return "Desconocido"
    
    prefijo = str(matricula)[:2]
    
    campus_map = {
        '01': 'San Jacinto',
        '02': 'Juxtlahuaca',
        '03': 'Nopala'
    }
    
    return campus_map.get(prefijo, 'Desconocido')

def export_students_excel_report():
    """
    Exporta un reporte Excel con 3 hojas (una por cada campus).
    Incluye todos los cálculos necesarios.
    """
    conn = connect_db()
    if not conn:
        return None
    
    cursor = conn.cursor(dictionary=True)  # ✅ IMPORTANTE: dictionary=True para MySQL
    
    # ✅ CAMBIADO: %s en vez de ?
    cursor.execute("""
        SELECT 
            s.matricula, 
            s.full_name, 
            ss.*
        FROM students s 
        INNER JOIN socioeconomic_studies ss ON s.matricula = ss.matricula
        WHERE ss.status = %s
        ORDER BY s.matricula
    """, ('Aceptado',))  # ✅ Pasar como tupla
    
    results = cursor.fetchall()
    conn.close()
    
    # Diccionario para almacenar datos por campus
    campus_data = {
        'San Jacinto': [],
        'Juxtlahuaca': [],
        'Nopala': []
    }
    
    # Procesar cada estudiante
    for row in results:
        study_data = dict(row) if row else {}
        matricula = study_data.get('matricula', '')
        
        if not matricula:
            continue
        
        # Determinar campus
        campus = determinar_campus(matricula)
        
        if campus == 'Desconocido':
            continue
        
        # Calcular datos necesarios
        ingreso_percapita = calcular_ingreso_percapita(study_data)
        pago_servicios = calcular_pago_servicios(study_data)
        dependientes_estudiando = contar_dependientes_estudiando(study_data)
        nivel_socioeconomico = calcular_nivel_socioeconomico(ingreso_percapita)
        
        # Determinar si el alumno rentará
        residencia_distinta = study_data.get('residencia_distinta', 'No')
        alumno_rentara = "Sí" if residencia_distinta == "Sí" else "No"
        
        # Costo de renta del alumno
        costo_renta = 0.0
        if alumno_rentara == "Sí":
            costo_renta = float(study_data.get('pago_renta_mensual', 0) or 0)
        
        # Material de vivienda
        mat_paredes = study_data.get('mat_paredes', 'No especificado')
        mat_piso = study_data.get('mat_piso', 'No especificado')
        mat_techo = study_data.get('mat_techo', 'No especificado')
        material_vivienda = f"Paredes: {mat_paredes}, Piso: {mat_piso}, Techo: {mat_techo}"
        
        # Buscar grado de marginación
        # PRIORIDAD: Usar datos del Responsable (Sección 5) si están completos
        # Si no, usar datos del Dependiente (Sección 4)
        
        # Verificar si el responsable tiene datos completos
        estado_responsable = study_data.get('resp_estado', '').strip()
        municipio_responsable = study_data.get('resp_municipio', '').strip()
        
        # Verificar si hay datos válidos del responsable
        tiene_datos_responsable = (
            estado_responsable and 
            municipio_responsable and 
            estado_responsable.lower() not in ['', 'no especificado', 'none'] and
            municipio_responsable.lower() not in ['', 'no especificado', 'none']
        )
        
        if tiene_datos_responsable:
            # Usar datos del responsable (Sección 5)
            estado_busqueda = estado_responsable
            municipio_busqueda = municipio_responsable
        else:
            # Usar datos del dependiente económico (Sección 4)
            estado_busqueda = study_data.get('dep_estado', '').strip()
            municipio_busqueda = study_data.get('dep_municipio', '').strip()
        
        grado_marginacion = buscar_grado_marginacion(estado_busqueda, municipio_busqueda)
        
        # Preparar fila de datos
        fila = {
            'Matrícula': matricula,
            'Nombre': study_data.get('full_name', 'No especificado'),
            'Grupo': study_data.get('grupo', 'No especificado'),
            'Carrera': study_data.get('carrera', 'No especificado'),
            'Ingreso per cápita': f"${ingreso_percapita:,.2f}",
            'Nivel socioeconómico de la familia': nivel_socioeconomico,
            'Grado de marginación del municipio': grado_marginacion,
            'Renta o tiene casa propia la familia': study_data.get('casa_familiar_es', 'No especificado'),
            '¿El alumno rentará?': alumno_rentara,
            'Costo de la renta que paga el alumno (si se conoce)': f"${costo_renta:,.2f}" if costo_renta > 0 else "N/A",
            'Material de la vivienda del domicilio familiar': material_vivienda,
            'Total de personas que dependen del ingreso familiar': int(study_data.get('total_dependientes_ingreso', 0) or 0),
            '¿Cuántos Dependientes estudian? Sin incluir al solicitante': dependientes_estudiando,
            'Pago de servicios del hogar': f"${pago_servicios:,.2f}"
        }
        
        # Agregar a la lista del campus correspondiente
        campus_data[campus].append(fila)
    
    # Crear archivo Excel con múltiples hojas
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for campus_nombre, datos in campus_data.items():
            if datos:  # Solo crear hoja si hay datos
                # Crear DataFrame
                df = pd.DataFrame(datos)
                
                # Agregar columna N/C (número de fila)
                df.insert(0, 'N/C', range(1, len(df) + 1))
                
                # Escribir en la hoja correspondiente
                df.to_excel(writer, sheet_name=campus_nombre, index=False)
                
                # Ajustar anchos de columna
                worksheet = writer.sheets[campus_nombre]
                for idx, col in enumerate(df.columns):
                    max_length = max(
                        df[col].astype(str).apply(len).max(),
                        len(str(col))
                    )
                    # Ajustar ancho con un margen
                    column_letter = chr(65 + idx) if idx < 26 else f"A{chr(65 + idx - 26)}"
                    worksheet.column_dimensions[column_letter].width = min(max_length + 2, 50)
    
    output.seek(0)
    return output.getvalue()

def get_export_statistics():
    """
    Obtiene estadísticas de cuántos estudiantes hay por campus.
    """
    conn = connect_db()
    if not conn:
        return {}
    
    cursor = conn.cursor(dictionary=True)  # ✅ dictionary=True
    
    # ✅ CAMBIADO: %s en vez de ?
    cursor.execute("""
        SELECT 
            s.matricula
        FROM students s 
        INNER JOIN socioeconomic_studies ss ON s.matricula = ss.matricula
        WHERE ss.status = %s
    """, ('Aceptado',))
    
    results = cursor.fetchall()
    conn.close()
    
    stats = {
        'San Jacinto': 0,
        'Juxtlahuaca': 0,
        'Nopala': 0,
        'Total': len(results)
    }
    
    for row in results:
        matricula = row['matricula']
        campus = determinar_campus(matricula)
        if campus in stats:
            stats[campus] += 1
    
    return stats
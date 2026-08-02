# pdf_generator.py - Generador de PDFs del Estudio Socioeconómico (CORREGIDO)
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from io import BytesIO
from datetime import datetime
from PyPDF2 import PdfMerger, PdfReader

import json
import os

def safe_str(value, default="No especificado"):
    """Convierte valores a string de forma segura"""
    if value is None or str(value).strip() == "" or str(value) == "None":
        return default
    return str(value)

def safe_float(value, default=0.0):
    """Convierte valores a float de forma segura"""
    if value is None or value == "" or value == "None":
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def safe_json_list(value):
    """Convierte JSON a lista de forma segura"""
    if not value or value == "None":
        return []
    try:
        if isinstance(value, str):
            return json.loads(value)
        elif isinstance(value, list):
            return value
    except (json.JSONDecodeError, TypeError):
        return []
    return []

class PDFHeader:
    """Clase para manejar el encabezado del PDF"""
    def __init__(self, matricula, nombre_completo, fecha_generacion):
        self.matricula = matricula
        self.nombre_completo = nombre_completo
        self.fecha_generacion = fecha_generacion
    
    def __call__(self, canvas, doc):
        canvas.saveState()
        
        # Logo y título
        canvas.setFont('Helvetica-Bold', 16)
        canvas.drawCentredString(4.25*inch, 10.5*inch, "NovaUniversitas")
        
        canvas.setFont('Helvetica', 10)
        canvas.drawCentredString(4.25*inch, 10.25*inch, "COMISIÓN DE BECAS")
        canvas.drawCentredString(4.25*inch, 10.05*inch, "SOLICITUD DE BECA PARA SERVICIOS EDUCATIVOS")
        canvas.drawCentredString(4.25*inch, 9.85*inch, "ESTUDIO SOCIO-ECONÓMICO")
        
        # Información del estudiante
        canvas.setFont('Helvetica', 8)
        canvas.drawRightString(7.5*inch, 9.6*inch, f"Matrícula: {self.matricula}")
        canvas.drawRightString(7.5*inch, 9.45*inch, f"Generado: {self.fecha_generacion}")
        
        # Línea separadora superior
        canvas.setStrokeColor(colors.HexColor("#1f77b4"))
        canvas.setLineWidth(2)
        canvas.line(0.75*inch, 9.3*inch, 7.75*inch, 9.3*inch)
        
        canvas.restoreState()

class PDFFooter:
    """Clase para manejar el pie de página del PDF"""
    def __call__(self, canvas, doc):
        canvas.saveState()
        
        # Línea separadora inferior
        canvas.setStrokeColor(colors.HexColor("#1f77b4"))
        canvas.setLineWidth(1)
        canvas.line(0.75*inch, 0.85*inch, 7.75*inch, 0.85*inch)
        
        # Número de página
        canvas.setFont('Helvetica', 8)
        page_num = f"Página {doc.page}"
        canvas.drawCentredString(4.25*inch, 0.6*inch, page_num)
        
        canvas.restoreState()

def create_section_title(text, styles):
    """Crea un título de sección estilizado"""
    section_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor("#1f77b4"),
        spaceAfter=10,
        spaceBefore=15,
        leftIndent=0,
        borderWidth=0,
        borderColor=colors.HexColor("#1f77b4"),
        borderPadding=5,
        backColor=colors.HexColor("#e8f4f8")
    )
    return Paragraph(text, section_style)

def create_field_table(data_pairs):
    """
    Crea una tabla de campos con etiquetas y valores
    data_pairs: lista de tuplas (etiqueta, valor)
    """
    table_data = []
    
    for i in range(0, len(data_pairs), 2):
        row = []
        
        # Primera columna (etiqueta : valor)
        label1, value1 = data_pairs[i]
        row.append(Paragraph(f"<b>{label1}:</b>", getSampleStyleSheet()['Normal']))
        row.append(Paragraph(str(value1), getSampleStyleSheet()['Normal']))
        
        # Segunda columna si existe
        if i + 1 < len(data_pairs):
            label2, value2 = data_pairs[i + 1]
            row.append(Paragraph(f"<b>{label2}:</b>", getSampleStyleSheet()['Normal']))
            row.append(Paragraph(str(value2), getSampleStyleSheet()['Normal']))
        else:
            row.append("")
            row.append("")
        
        table_data.append(row)
    
    table = Table(table_data, colWidths=[1.2*inch, 1.8*inch, 1.2*inch, 1.8*inch])
    table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor("#2c3e50")),
        ('TEXTCOLOR', (2, 0), (2, -1), colors.HexColor("#2c3e50")),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    return table

def generate_study_pdf(matricula, study_data, nombre_completo):
    """
    Genera el PDF completo del estudio socioeconómico
    
    Args:
        matricula: Matrícula del estudiante
        study_data: Diccionario con todos los datos del estudio
        nombre_completo: Nombre completo del estudiante
    
    Returns:
        BytesIO con el contenido del PDF
    """
    buffer = BytesIO()
    
    # ✅ AJUSTAR MÁRGENES PARA EVITAR SOBREPOSICIÓN
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=2.0*inch,      # ✅ AUMENTADO: deja espacio para el header
        bottomMargin=1.2*inch    # ✅ AUMENTADO: deja espacio para el footer
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    
    # Fecha de generación
    fecha_generacion = datetime.now().strftime("%d/%m/%Y %H:%M")
    
    # Lista de elementos del PDF
    elements = []
    
    # ============================================
    # PORTADA Y DATOS INICIALES
    # ============================================
    
    # Nombre del estudiante destacado
    nombre_style = ParagraphStyle(
        'StudentName',
        parent=styles['Title'],
        fontSize=14,
        textColor=colors.HexColor("#2c3e50"),
        alignment=TA_CENTER,
        spaceAfter=20
    )
    elements.append(Paragraph(f"<b>{nombre_completo}</b>", nombre_style))
    
    center_style = ParagraphStyle('CenterNormal', parent=styles['Normal'], alignment=TA_CENTER)
    elements.append(Paragraph(f"Matrícula: {matricula}", center_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Solicitud de beca
    solicita_beca = safe_str(study_data.get('solicita_beca_alimentaria', 'No'))
    beca_style = ParagraphStyle(
        'BecaStatus',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor("#27ae60") if solicita_beca == "Sí" else colors.HexColor("#e74c3c"),
        alignment=TA_CENTER,
        spaceAfter=20
    )
    elements.append(Paragraph(
        f"<b>Solicita Beca Alimentaria: {solicita_beca}</b>", 
        beca_style
    ))
    
    elements.append(Spacer(1, 0.15*inch))
    
    # ============================================
    # SECCIÓN 1: DATOS PERSONALES
    # ============================================
    elements.append(create_section_title("1. DATOS PERSONALES DEL SOLICITANTE", styles))
    
    datos_personales = [
        ("Apellido Paterno", safe_str(study_data.get('apellido_paterno'))),
        ("Apellido Materno", safe_str(study_data.get('apellido_materno'))),
        ("Nombre(s)", safe_str(study_data.get('nombres'))),
        ("Edad", f"{safe_str(study_data.get('edad'))} años"),
        ("Sexo", safe_str(study_data.get('sexo'))),
        ("Estado Civil", safe_str(study_data.get('estado_civil'))),
        ("Carrera", safe_str(study_data.get('carrera'))),
        ("Semestre", f"{safe_str(study_data.get('semestre'))}°"),
        ("Grupo", safe_str(study_data.get('grupo'))),
        ("Teléfono Celular", safe_str(study_data.get('telefono_celular'))),
        ("Otro Idioma/Dialecto", safe_str(study_data.get('otro_idioma'))),
        ("Residencia Distinta", safe_str(study_data.get('residencia_distinta'))),
    ]
    
    elements.append(create_field_table(datos_personales))
    
    # Domicilio residencia (si aplica)
    if study_data.get('residencia_distinta') == "Sí":
        elements.append(Spacer(1, 0.1*inch))
        elements.append(Paragraph("<b>Domicilio mientras estudia:</b>", styles['Normal']))
        
        domicilio_res = [
            ("Calle", safe_str(study_data.get('calle_residencia'))),
            ("Número", safe_str(study_data.get('num_residencia'))),
            ("Colonia", safe_str(study_data.get('colonia_residencia'))),
            ("Municipio", safe_str(study_data.get('municipio_residencia'))),
            ("Estado", safe_str(study_data.get('estado_residencia'))),
            ("Propietario", safe_str(study_data.get('nombre_propietario'))),
            ("Parentesco", safe_str(study_data.get('parentesco_propietario'))),
        ]
        
        elements.append(create_field_table(domicilio_res))
    
    elements.append(Spacer(1, 0.15*inch))
    
    # ============================================
    # SECCIÓN 2: GASTOS DEL SOLICITANTE
    # ============================================
    elements.append(create_section_title("2. GASTOS DEL SOLICITANTE", styles))
    
    gastos_solicitante = [
        ("Gastos Mensuales Manutención", f"${safe_float(study_data.get('gastos_manutencion')):,.2f}"),
        ("Gastos Médicos (Causa)", safe_str(study_data.get('gastos_medicos_causa'))),
        ("Gastos Médicos (Monto)", f"${safe_float(study_data.get('gastos_medicos_monto')):,.2f}"),
        ("Personas con quien comparte renta", safe_str(study_data.get('personas_comparte_renta', '0'))),
        ("Pago Renta Mensual", f"${safe_float(study_data.get('pago_renta_mensual')):,.2f}"),
        ("Medio de Transporte", safe_str(study_data.get('medio_transporte'))),
        ("Vehículo Marca", safe_str(study_data.get('vehiculo_marca'))),
        ("Vehículo Modelo", safe_str(study_data.get('vehiculo_modelo'))),
        ("Tiene Celular", safe_str(study_data.get('tiene_celular'))),
        ("Modelo Celular", safe_str(study_data.get('modelo_celular'))),
        ("Está Empleado", safe_str(study_data.get('esta_empleado'))),
        ("Centro de Trabajo", safe_str(study_data.get('centro_trabajo'))),
        ("Ingreso Mensual Empleo", f"${safe_float(study_data.get('ingreso_mensual_empleo')):,.2f}"),
        ("Jefe de Familia", safe_str(study_data.get('es_jefe_familia'))),
        ("Personas que dependen", safe_str(study_data.get('personas_dependen_ud', '0'))),
    ]
    
    elements.append(create_field_table(gastos_solicitante))
    
    # Otros aparatos
    otros_aparatos = safe_json_list(study_data.get('otros_aparatos'))
    if otros_aparatos:
        elements.append(Spacer(1, 0.1*inch))
        elements.append(Paragraph("<b>Otros aparatos:</b> " + ", ".join(otros_aparatos), styles['Normal']))
    
    elements.append(PageBreak())
    
    # ============================================
    # SECCIÓN 3: MEDIOS PARA ESTUDIAR
    # ============================================
    elements.append(create_section_title("3. MEDIOS PARA ESTUDIAR", styles))
    
    medios_estudio = safe_json_list(study_data.get('medios_estudio'))
    tipo_internet = safe_json_list(study_data.get('tipo_internet'))
    
    if medios_estudio:
        elements.append(Paragraph("<b>Medios disponibles:</b>", styles['Normal']))
        for medio in medios_estudio:
            elements.append(Paragraph(f"• {medio}", styles['Normal']))
    
    elements.append(Spacer(1, 0.1*inch))
    
    if tipo_internet:
        elements.append(Paragraph("<b>Tipo de Internet:</b>", styles['Normal']))
        for internet in tipo_internet:
            elements.append(Paragraph(f"• {internet}", styles['Normal']))
    
    elements.append(Spacer(1, 0.1*inch))
    medio_faltante = safe_str(study_data.get('medio_faltante'))
    if medio_faltante != "No especificado":
        elements.append(Paragraph(f"<b>Medio que hace falta:</b> {medio_faltante}", styles['Normal']))
    
    elements.append(Spacer(1, 0.15*inch))
    
    # ============================================
    # SECCIÓN 4: DEPENDIENTE ECONÓMICO
    # ============================================
    elements.append(create_section_title("4. DATOS DE QUIEN DEPENDE ECONÓMICAMENTE", styles))
    
    nombre_dep = f"{safe_str(study_data.get('dep_nombres'))} {safe_str(study_data.get('dep_ap_paterno'))} {safe_str(study_data.get('dep_ap_materno'))}"
    
    datos_dependiente = [
        ("Nombre Completo", nombre_dep.strip()),
        ("Sexo", safe_str(study_data.get('dep_sexo'))),
        ("Edad", f"{safe_str(study_data.get('dep_edad'))} años"),
        ("Estado Civil", safe_str(study_data.get('dep_estado_civil'))),
        ("Parentesco", safe_str(study_data.get('dep_parentesco'))),
        ("Celular", safe_str(study_data.get('dep_celular'))),
        ("Teléfono Fijo", safe_str(study_data.get('dep_tel_fijo'))),
        ("Escolaridad", safe_str(study_data.get('dep_escolaridad'))),
        ("Tipo de Trabajo", safe_str(study_data.get('dep_tipo_trabajo'))),
        ("Ocupación", safe_str(study_data.get('dep_ocupacion_tipo'))),
    ]
    
    elements.append(create_field_table(datos_dependiente))
    
    # Domicilio del dependiente
    elements.append(Spacer(1, 0.1*inch))
    elements.append(Paragraph("<b>Domicilio:</b>", styles['Normal']))
    
    domicilio_dep = [
        ("Calle", safe_str(study_data.get('dep_calle'))),
        ("No.", safe_str(study_data.get('dep_num'))),
        ("Colonia", safe_str(study_data.get('dep_colonia'))),
        ("Municipio", safe_str(study_data.get('dep_municipio'))),
        ("Región", safe_str(study_data.get('dep_region'))),
        ("Estado", safe_str(study_data.get('dep_estado'))),
    ]
    
    elements.append(create_field_table(domicilio_dep))
    
    # Datos laborales si trabaja
    if study_data.get('dep_empresa_nombre'):
        elements.append(Spacer(1, 0.1*inch))
        elements.append(Paragraph("<b>Datos laborales:</b>", styles['Normal']))
        
        datos_laborales_dep = [
            ("Empresa", safe_str(study_data.get('dep_empresa_nombre'))),
            ("Área", safe_str(study_data.get('dep_empresa_area'))),
            ("Cargo", safe_str(study_data.get('dep_empresa_cargo'))),
            ("Antigüedad", safe_str(study_data.get('dep_empresa_antiguedad'))),
        ]
        
        elements.append(create_field_table(datos_laborales_dep))
    
    elements.append(PageBreak())
    
    # ============================================
    # SECCIÓN 5: RESPONSABLE
    # ============================================
    nombre_resp = f"{safe_str(study_data.get('resp_nombres'))} {safe_str(study_data.get('resp_ap_paterno'))} {safe_str(study_data.get('resp_ap_materno'))}"
    
    if nombre_resp.strip() != "No especificado No especificado No especificado":
        elements.append(create_section_title("5. DATOS DEL RESPONSABLE", styles))
        
        datos_responsable = [
            ("Nombre Completo", nombre_resp.strip()),
            ("Parentesco", safe_str(study_data.get('resp_parentesco'))),
            ("Edad", f"{safe_str(study_data.get('resp_edad'))} años"),
            ("Estado Civil", safe_str(study_data.get('resp_estado_civil'))),
            ("Teléfono Fijo", safe_str(study_data.get('resp_tel_fijo'))),
            ("Celular", safe_str(study_data.get('resp_celular'))),
            ("Escolaridad", safe_str(study_data.get('resp_escolaridad'))),
            ("Tipo de Trabajo", safe_str(study_data.get('resp_tipo_trabajo'))),
            ("Ocupación", safe_str(study_data.get('resp_ocupacion_tipo'))),
        ]
        
        elements.append(create_field_table(datos_responsable))
        
        # Domicilio del responsable
        elements.append(Spacer(1, 0.1*inch))
        elements.append(Paragraph("<b>Domicilio:</b>", styles['Normal']))
        
        domicilio_resp = [
            ("Calle", safe_str(study_data.get('resp_calle'))),
            ("No.", safe_str(study_data.get('resp_num'))),
            ("Colonia", safe_str(study_data.get('resp_colonia'))),
            ("Municipio", safe_str(study_data.get('resp_municipio'))),
            ("Región", safe_str(study_data.get('resp_region'))),
            ("Estado", safe_str(study_data.get('resp_estado'))),
        ]
        
        elements.append(create_field_table(domicilio_resp))
        
        elements.append(Spacer(1, 0.15*inch))
    
    # ============================================
    # SECCIÓN 6: INGRESOS FAMILIARES
    # ============================================
    elements.append(create_section_title("6. INGRESO FAMILIAR MENSUAL", styles))
    
    ingresos_data = [
        ("Personas que Trabajan", safe_str(study_data.get('personas_trabajan', '0'))),
        ("Ingreso Padre", f"${safe_float(study_data.get('ingreso_padre')):,.2f}"),
        ("Ingreso Madre", f"${safe_float(study_data.get('ingreso_madre')):,.2f}"),
        ("Otros Ingresos", f"${safe_float(study_data.get('ingreso_otros')):,.2f}"),
        ("Apoyo Gobierno", safe_str(study_data.get('apoyo_gobierno'))),
        ("Monto Apoyo Gobierno", f"${safe_float(study_data.get('monto_apoyo')):,.2f}"),
        ("Apoyo Privado", safe_str(study_data.get('apoyo_privado'))),
        ("Monto Apoyo Privado", f"${safe_float(study_data.get('monto_apoyo_privado')):,.2f}"),
        ("Total Dependientes del Ingreso", safe_str(study_data.get('total_dependientes_ingreso', '0'))),
    ]
    
    elements.append(create_field_table(ingresos_data))
    
    # Total ingreso destacado
    ingreso_total = safe_float(study_data.get('ingreso_total_mensual'))
    total_style = ParagraphStyle(
        'TotalStyle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor("#27ae60"),
        alignment=TA_RIGHT,
        spaceAfter=10,
        spaceBefore=10
    )
    elements.append(Paragraph(f"<b>INGRESO TOTAL MENSUAL: ${ingreso_total:,.2f}</b>", total_style))
    
    elements.append(PageBreak())
    
    # ============================================
    # SECCIÓN 7: GASTOS FAMILIARES
    # ============================================
    elements.append(create_section_title("7. GASTO FAMILIAR MENSUAL", styles))
    
    gastos_data = [
        ("Agua", f"${safe_float(study_data.get('gasto_agua')):,.2f}"),
        ("Luz", f"${safe_float(study_data.get('gasto_luz')):,.2f}"),
        ("Teléfono", f"${safe_float(study_data.get('gasto_telefono')):,.2f}"),
        ("Gas", f"${safe_float(study_data.get('gasto_gas')):,.2f}"),
        ("Educación", f"${safe_float(study_data.get('gasto_educacion')):,.2f}"),
        ("Transporte", f"${safe_float(study_data.get('gasto_transporte')):,.2f}"),
        ("Renta", f"${safe_float(study_data.get('gasto_renta')):,.2f}"),
        ("TV Cable", f"${safe_float(study_data.get('gasto_tv_cable')):,.2f}"),
        ("Internet", f"${safe_float(study_data.get('gasto_internet')):,.2f}"),
        ("Alimentación", f"${safe_float(study_data.get('gasto_alimentacion')):,.2f}"),
        ("Vestido", f"${safe_float(study_data.get('gasto_vestido')):,.2f}"),
        ("Médico", f"${safe_float(study_data.get('gasto_medico')):,.2f}"),
        ("Diversión", f"${safe_float(study_data.get('gasto_diversion')):,.2f}"),
    ]
    
    elements.append(create_field_table(gastos_data))
    
    # Total gasto destacado
    gasto_total = safe_float(study_data.get('gasto_total'))
    gasto_style = ParagraphStyle(
        'GastoStyle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor("#e74c3c"),
        alignment=TA_RIGHT,
        spaceAfter=10,
        spaceBefore=10
    )
    elements.append(Paragraph(f"<b>GASTO TOTAL MENSUAL: ${gasto_total:,.2f}</b>", gasto_style))
    
    elements.append(Spacer(1, 0.15*inch))
    
    # ============================================
    # SECCIÓN 8: DEPENDIENTES QUE ESTUDIAN
    # ============================================
    elements.append(create_section_title("8. DEPENDIENTES ECONÓMICOS", styles))
    
    num_hermanos = int(safe_str(study_data.get('num_hermanos', '0')))
    elements.append(Paragraph(f"<b>Número total de hermanos/dependientes:</b> {num_hermanos}", styles['Normal']))
    
    dependientes = safe_json_list(study_data.get('dependientes_data'))
    
    if dependientes:
        elements.append(Spacer(1, 0.1*inch))
        
        # Crear tabla de dependientes
        dep_table_data = [['Nombre', 'Edad', 'Parentesco', 'Comprobante']]
        
        for dep in dependientes:
            dep_table_data.append([
                safe_str(dep.get('nombre', 'N/A')),
                safe_str(dep.get('edad', 'N/A')),
                safe_str(dep.get('parentesco', 'N/A')),
                safe_str(dep.get('comprobante', 'N/A')),
            ])
        
        dep_table = Table(dep_table_data, colWidths=[2*inch, 1*inch, 1.5*inch, 1.5*inch])
        dep_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1f77b4")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        elements.append(dep_table)
    
    elements.append(PageBreak())
    
    # ============================================
    # SECCIÓN 9: INFORMACIÓN DE VIVIENDA
    # ============================================
    elements.append(create_section_title("9. INFORMACIÓN DE LA VIVIENDA FAMILIAR", styles))
    
    vivienda_data = [
        ("La casa es", safe_str(study_data.get('casa_familiar_es'))),
        ("Tipo de Vivienda", safe_str(study_data.get('tipo_vivienda'))),
        ("Material Paredes", safe_str(study_data.get('mat_paredes'))),
        ("Material Piso", safe_str(study_data.get('mat_piso'))),
        ("Material Techo", safe_str(study_data.get('mat_techo'))),
        ("Personas que Habitan", safe_str(study_data.get('personas_habitan_total', '0'))),
        ("Número de Cuartos", safe_str(study_data.get('num_cuartos', '0'))),
        ("Baños Totales", safe_str(study_data.get('num_banios', '0'))),
        ("Número de Focos", safe_str(study_data.get('num_focos'))),
        ("Tiene Automóvil", safe_str(study_data.get('tiene_automovil'))),
    ]
    
    elements.append(create_field_table(vivienda_data))
    
    # Servicios públicos
    elements.append(Spacer(1, 0.1*inch))
    servicios_pub = safe_json_list(study_data.get('servicios_publicos'))
    if servicios_pub:
        elements.append(Paragraph("<b>Servicios públicos:</b>", styles['Normal']))
        for servicio in servicios_pub:
            elements.append(Paragraph(f"• {servicio}", styles['Normal']))
    
    # Servicios de vivienda
    elements.append(Spacer(1, 0.1*inch))
    servicios_viv = safe_json_list(study_data.get('servicios_vivienda'))
    if servicios_viv:
        elements.append(Paragraph("<b>Servicios de la vivienda:</b>", styles['Normal']))
        for servicio in servicios_viv:
            elements.append(Paragraph(f"• {servicio}", styles['Normal']))
    
    # Electrodomésticos
    elements.append(Spacer(1, 0.1*inch))
    electro = safe_json_list(study_data.get('electrodomesticos'))
    if electro:
        elements.append(Paragraph("<b>Electrodomésticos:</b>", styles['Normal']))
        electro_text = ", ".join(electro)
        elements.append(Paragraph(electro_text, styles['Normal']))
    
    # Automóvil (si tiene)
    if study_data.get('tiene_automovil') == "Sí":
        elements.append(Spacer(1, 0.1*inch))
        auto_data = [
            ("Marca", safe_str(study_data.get('auto_marca'))),
            ("Modelo", safe_str(study_data.get('auto_modelo'))),
            ("Año", safe_str(study_data.get('auto_anio'))),
        ]
        elements.append(Paragraph("<b>Datos del automóvil:</b>", styles['Normal']))
        elements.append(create_field_table(auto_data))
    
    elements.append(PageBreak())
    
    # ============================================
    # RESUMEN FINANCIERO
    # ============================================
    elements.append(create_section_title("RESUMEN FINANCIERO", styles))
    
    ingreso_total_calc = safe_float(study_data.get('ingreso_total_mensual'))
    gasto_total_calc = safe_float(study_data.get('gasto_total'))
    balance = ingreso_total_calc - gasto_total_calc
    
    personas_habitan = int(safe_str(study_data.get('personas_habitan_total', '1')))
    if personas_habitan == 0:
        personas_habitan = 1
    ingreso_percapita = ingreso_total_calc / personas_habitan
    
    # Crear tabla de resumen
    resumen_data = [
        ['CONCEPTO', 'MONTO'],
        ['Ingreso Mensual Total', f"${ingreso_total_calc:,.2f}"],
        ['Gasto Mensual Total', f"${gasto_total_calc:,.2f}"],
        ['Balance', f"${balance:,.2f}"],
        ['Personas en el Hogar', str(personas_habitan)],
        ['Ingreso Per Cápita', f"${ingreso_percapita:,.2f}"],
    ]
    
    resumen_table = Table(resumen_data, colWidths=[3*inch, 3*inch])
    resumen_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#34495e")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.lightgrey, colors.white]),
    ]))
    
    elements.append(resumen_table)
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Nota de balance
    if balance >= 0:
        balance_note = f"<b>NOTA:</b> La familia presenta un SUPERÁVIT de ${abs(balance):,.2f} mensuales."
    else:
        balance_note = f"<b>NOTA:</b> La familia presenta un DÉFICIT de ${abs(balance):,.2f} mensuales."
    
    elements.append(Paragraph(balance_note, styles['Normal']))
    
    elements.append(Spacer(1, 0.3*inch))
    
    # ============================================
    # PIE DE DOCUMENTO
    # ============================================
    
    declaracion_style = ParagraphStyle(
        'Declaracion',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_JUSTIFY,
        textColor=colors.HexColor("#7f8c8d"),
        spaceAfter=20
    )
    
    declaracion_text = """
    <b>DECLARACIÓN:</b> Declaro que los datos aquí asentados son verídicos, estando en conocimiento 
    de que la falsedad de los mismos es motivo de pérdida temporal o definitiva del derecho a beca.
    """
    
    elements.append(Paragraph(declaracion_text, declaracion_style))
    
    # Información de generación
    elements.append(Spacer(1, 0.2*inch))
    
    info_generacion = f"""
    <i>Documento generado electrónicamente el {fecha_generacion}<br/>
    Estado del estudio: <b>{safe_str(study_data.get('status', 'N/A'))}</b></i>
    """
    
    info_style = ParagraphStyle(
        'InfoStyle',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    
    elements.append(Paragraph(info_generacion, info_style))
    
    # ============================================
    # CONSTRUIR PDF
    # ============================================

    # Función combinada de header y footer
    def add_page_elements(canvas, doc):
        PDFHeader(matricula, nombre_completo, fecha_generacion)(canvas, doc)
        PDFFooter()(canvas, doc)

    doc.build(
        elements,
        onFirstPage=add_page_elements,
        onLaterPages=add_page_elements
    )

    buffer.seek(0)

    # ============================================
    # ANEXAR ARCHIVOS PDF SUBIDOS POR EL ESTUDIANTE
    # ============================================
    from database import get_student_files

    files = get_student_files(matricula)
    pdf_files = [f for f in files if f[3] == 'application/pdf' and os.path.exists(f[4])]

    if pdf_files:
        try:
            # Crear un merger para combinar PDFs
            merger = PdfMerger()
            
            # Agregar el PDF principal generado
            merger.append(buffer)
            
            # Agregar cada PDF subido por el estudiante
            for pdf_file in pdf_files:
                file_path = pdf_file[4]  # Ruta del archivo
                try:
                    merger.append(file_path)
                except Exception as e:
                    print(f"Error al anexar {pdf_file[2]}: {e}")
                    continue
            
            # Crear nuevo buffer con todos los PDFs combinados
            final_buffer = BytesIO()
            merger.write(final_buffer)
            merger.close()
            
            final_buffer.seek(0)
            return final_buffer
            
        except Exception as e:
            print(f"Error al combinar PDFs: {e}")
            # Si falla la combinación, devolver solo el PDF principal
            buffer.seek(0)
            return buffer
    else:
        # Si no hay PDFs adjuntos, devolver el PDF principal
        return buffer
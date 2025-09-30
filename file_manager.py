# file_manager.py
import os
import streamlit as st
from database import save_uploaded_file
import mimetypes

def create_upload_directory(matricula):
    """Crea el directorio de uploads para un estudiante."""
    upload_dir = f"uploads/{matricula}"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    return upload_dir

def save_uploaded_files(matricula, uploaded_files, file_category):
    """Guarda archivos subidos y registra en la base de datos."""
    if not uploaded_files:
        return True
    
    upload_dir = create_upload_directory(matricula)
    
    try:
        for uploaded_file in uploaded_files:
            # Generar nombre único para evitar conflictos
            file_name = f"{file_category}_{uploaded_file.name}"
            file_path = os.path.join(upload_dir, file_name)
            
            # Guardar archivo físicamente
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            # Determinar tipo de archivo
            file_type = mimetypes.guess_type(uploaded_file.name)[0] or "application/octet-stream"
            
            # Registrar en base de datos
            save_uploaded_file(matricula, file_name, file_type, file_path)
        
        return True
    
    except Exception as e:
        st.error(f"Error al guardar archivos: {e}")
        return False

def validate_file_upload(uploaded_file, max_size_mb=5, allowed_extensions=None):
    """Valida un archivo subido."""
    if allowed_extensions is None:
        allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png', '.doc', '.docx']
    
    # Verificar tamaño
    if uploaded_file.size > max_size_mb * 1024 * 1024:
        return False, f"El archivo es muy grande. Máximo permitido: {max_size_mb}MB"
    
    # Verificar extensión
    file_extension = os.path.splitext(uploaded_file.name)[1].lower()
    if file_extension not in allowed_extensions:
        return False, f"Tipo de archivo no permitido. Permitidos: {', '.join(allowed_extensions)}"
    
    return True, "Archivo válido"

def handle_document_uploads(matricula):
    """Maneja la sección completa de documentos requeridos."""
    st.subheader("Documentación Requerida")
    st.warning("Adjunta en formato PDF o imagen los documentos que se solicitan. Máximo 5MB por archivo.")
    
    documents_uploaded = {}
    
    # Lista de documentos requeridos según el formulario
    required_docs = {
        "comprobante_ingresos": "Comprobante de ingresos económicos mensuales (no mayor a 3 meses)",
        "recibo_agua": "Comprobante de agua (no mayor a 3 meses)",
        "recibo_luz": "Comprobante de luz (no mayor a 3 meses)", 
        "recibo_telefono": "Comprobante de teléfono (si cuenta con servicio)",
        "recibo_prospera": "Último recibo de apoyos PROSPERA (si pertenece al programa)",
        "comprobante_dependientes": "Comprobante de dependientes económicos (actas, constancias)",
        "croquis": "Croquis de localización de domicilios"
    }
    
    for doc_key, doc_description in required_docs.items():
        uploaded_files = st.file_uploader(
            doc_description,
            accept_multiple_files=True,
            key=f"doc_{doc_key}",
            help="Formatos permitidos: PDF, JPG, PNG, DOC, DOCX"
        )
        
        if uploaded_files:
            valid_files = []
            for file in uploaded_files:
                is_valid, message = validate_file_upload(file)
                if is_valid:
                    valid_files.append(file)
                else:
                    st.error(f"Error en '{file.name}': {message}")
            
            if valid_files:
                documents_uploaded[doc_key] = valid_files
                st.success(f"✓ {len(valid_files)} archivo(s) válido(s) para: {doc_description}")
    
    return documents_uploaded

def process_all_uploads(matricula, documents_uploaded):
    """Procesa todos los archivos subidos de una vez."""
    total_files = 0
    successful_uploads = 0
    
    for category, files in documents_uploaded.items():
        total_files += len(files)
        if save_uploaded_files(matricula, files, category):
            successful_uploads += len(files)
    
    return successful_uploads, total_files

def get_file_icon(file_path):
    """Retorna un icono basado en la extensión del archivo."""
    extension = os.path.splitext(file_path)[1].lower()
    
    icons = {
        '.pdf': '📄',
        '.doc': '📝', '.docx': '📝',
        '.jpg': '🖼️', '.jpeg': '🖼️', '.png': '🖼️',
        '.zip': '📦',
        '.txt': '📃'
    }
    
    return icons.get(extension, '📎')

def clean_old_files(days_old=30):
    """Limpia archivos antiguos del directorio de uploads (función de mantenimiento)."""
    import time
    import glob
    
    current_time = time.time()
    uploads_dir = "uploads"
    
    if not os.path.exists(uploads_dir):
        return
    
    deleted_count = 0
    for file_path in glob.glob(f"{uploads_dir}/**/*", recursive=True):
        if os.path.isfile(file_path):
            file_age = current_time - os.path.getmtime(file_path)
            if file_age > (days_old * 24 * 60 * 60):  # Convert days to seconds
                try:
                    os.remove(file_path)
                    deleted_count += 1
                except:
                    pass  # Si no se puede borrar, continuar
    
    return deleted_count
"""Utilidades para validación segura de archivos"""
import logging
from typing import Optional
from fastapi import UploadFile, HTTPException, status

logger = logging.getLogger(__name__)

# Magic bytes para diferentes tipos de imagen
IMAGE_SIGNATURES = {
    b'\xff\xd8\xff': 'image/jpeg',
    b'\x89\x50\x4e\x47\x0d\x0a\x1a\x0a': 'image/png',
    b'GIF87a': 'image/gif',
    b'GIF89a': 'image/gif',
    b'RIFF': 'image/webp',  # WebP tiene RIFF al inicio, pero necesita más validación
}

# Tamaño máximo de archivo (5MB)
MAX_FILE_SIZE = 5 * 1024 * 1024

# Tipos MIME permitidos
ALLOWED_MIME_TYPES = [
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/gif",
    "image/webp"
]


def validate_file_signature(file_content: bytes, expected_mime: str) -> bool:
    """
    Validar que el contenido del archivo coincida con su tipo MIME declarado
    usando magic bytes (firma del archivo)
    """
    if not file_content:
        return False
    
    # Verificar magic bytes para JPEG
    if expected_mime in ["image/jpeg", "image/jpg"]:
        return file_content.startswith(b'\xff\xd8\xff')
    
    # Verificar magic bytes para PNG
    if expected_mime == "image/png":
        return file_content.startswith(b'\x89\x50\x4e\x47\x0d\x0a\x1a\x0a')
    
    # Verificar magic bytes para GIF
    if expected_mime == "image/gif":
        return file_content.startswith(b'GIF87a') or file_content.startswith(b'GIF89a')
    
    # Verificar magic bytes para WebP
    if expected_mime == "image/webp":
        # WebP tiene RIFF al inicio y WEBP más adelante
        return file_content.startswith(b'RIFF') and b'WEBP' in file_content[:20]
    
    return False


async def validate_uploaded_file(
    file: UploadFile,
    max_size: int = MAX_FILE_SIZE,
    allowed_types: Optional[list] = None
) -> bytes:
    """
    Validar un archivo subido de forma segura
    
    Args:
        file: Archivo subido
        max_size: Tamaño máximo permitido en bytes
        allowed_types: Lista de tipos MIME permitidos
    
    Returns:
        bytes: Contenido del archivo validado
    
    Raises:
        HTTPException: Si el archivo no pasa las validaciones
    """
    if allowed_types is None:
        allowed_types = ALLOWED_MIME_TYPES
    
    # 1. Validar que se proporcionó un archivo
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se proporcionó ningún archivo"
        )
    
    # 2. Validar tipo MIME declarado
    if not file.content_type or file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo de archivo no permitido. Tipos permitidos: {', '.join(allowed_types)}"
        )
    
    # 3. Leer contenido del archivo (con límite de tamaño)
    # Leer en chunks para evitar cargar archivos grandes en memoria
    file_content = b""
    chunk_size = 1024 * 1024  # 1MB chunks
    
    while True:
        chunk = await file.read(chunk_size)
        if not chunk:
            break
        
        file_content += chunk
        
        # Validar tamaño antes de leer más
        if len(file_content) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El archivo excede el tamaño máximo permitido de {max_size / (1024 * 1024):.1f}MB"
            )
    
    # 4. Validar que el archivo no esté vacío
    if len(file_content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo está vacío"
        )
    
    # 5. Validar tamaño final
    if len(file_content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El archivo excede el tamaño máximo permitido de {max_size / (1024 * 1024):.1f}MB"
        )
    
    # 6. Validar firma del archivo (magic bytes)
    if not validate_file_signature(file_content, file.content_type):
        logger.warning(
            f"Intento de subir archivo con tipo MIME incorrecto: "
            f"declarado={file.content_type}, real={file_content[:10]}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El tipo de archivo no coincide con su contenido. El archivo puede estar corrupto o ser malicioso."
        )
    
    # 7. Validar extensión del nombre de archivo (validación adicional)
    filename_lower = file.filename.lower()
    valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
    if not any(filename_lower.endswith(ext) for ext in valid_extensions):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Extensión de archivo no permitida. Extensiones permitidas: {', '.join(valid_extensions)}"
        )
    
    return file_content


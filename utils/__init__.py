"""
Módulo utils - Utilidades para Data Getter

Este paquete contiene las utilidades comunes del proyecto:
- downloader.py: Funciones para descargar y guardar datasets
- logger.py: Registro de metadatos en archivo JSON
"""

try:
    from .downloader import DatasetDownloader
except ImportError as e:
    print(f"⚠️  Warning: No se pudo importar DatasetDownloader: {e}")
    DatasetDownloader = None

try:
    from .logger import DatasetLogger
except ImportError as e:
    print(f"⚠️  Warning: No se pudo importar DatasetLogger: {e}")
    DatasetLogger = None

__all__ = ['DatasetDownloader', 'DatasetLogger']

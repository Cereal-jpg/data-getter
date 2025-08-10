"""
Módulo de descarga para Data Getter.

Este módulo proporciona funcionalidades para descargar y guardar datasets
desde diferentes fuentes, evitando duplicados y manejando errores.
"""

import os
import hashlib
import requests
from typing import Dict, Any, Optional
from urllib.parse import urlparse
import tempfile
import shutil


class DatasetDownloader:
    """Clase para descargar y gestionar datasets."""
    
    def __init__(self, config=None):
        """
        Inicializa el descargador de datasets.
        
        Args:
            config: Objeto de configuración (opcional, para compatibilidad)
        """
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Data-Getter/1.0 (Dataset Download Tool)'
        })
    
    def download_dataset(self, dataset_info: Dict[str, Any]) -> bool:
        """
        Descarga un dataset basado en su información.
        
        Args:
            dataset_info (Dict[str, Any]): Información del dataset con URL y metadatos
            
        Returns:
            bool: True si se descargó, False si ya existía o hubo error
        """
        try:
            source = dataset_info.get('source', 'unknown')
            title = dataset_info.get('title', 'dataset')
            
            # Crear directorio para el dataset
            safe_title = self._sanitize_filename(title)
            dataset_dir = self._get_dataset_directory(safe_title, source)
            
            # Verificar si ya existe
            if self._dataset_exists(dataset_dir):
                print(f"⏭️  Dataset ya existe: {safe_title}")
                return False
            
            # Crear directorio
            os.makedirs(dataset_dir, exist_ok=True)
            
            # Descargar según la fuente
            success = False
            
            if source == 'kaggle':
                success = self._download_kaggle_dataset(dataset_info, dataset_dir)
            elif source == 'github':
                success = self._download_github_dataset(dataset_info, dataset_dir)
            elif source == 'uci':
                success = self._download_uci_dataset(dataset_info, dataset_dir)
            else:
                success = self._download_generic_dataset(dataset_info, dataset_dir)
            
            if success:
                # Guardar metadatos del dataset
                self._save_dataset_metadata(dataset_info, dataset_dir)
                return True
            else:
                # Limpiar directorio si la descarga falló
                if os.path.exists(dataset_dir) and not os.listdir(dataset_dir):
                    os.rmdir(dataset_dir)
                return False
                
        except Exception as e:
            print(f"❌ Error descargando dataset: {str(e)}")
            return False
    
    def _download_kaggle_dataset(self, dataset_info: Dict[str, Any], dataset_dir: str) -> bool:
        """Descarga un dataset de Kaggle."""
        try:
            # Para Kaggle, necesitamos usar la API específica
            from sources.kaggle_api import KaggleSearcher
            from config import Config
            
            config = Config()
            kaggle_searcher = KaggleSearcher(config)
            
            if not kaggle_searcher.is_available():
                print("❌ Kaggle API no disponible")
                return False
            
            dataset_ref = dataset_info.get('ref')
            if not dataset_ref:
                print("❌ No se encontró referencia del dataset de Kaggle")
                return False
            
            return kaggle_searcher.download_dataset(dataset_ref, dataset_dir)
            
        except Exception as e:
            print(f"❌ Error descargando de Kaggle: {str(e)}")
            return False
    
    def _download_github_dataset(self, dataset_info: Dict[str, Any], dataset_dir: str) -> bool:
        """Descarga un dataset de GitHub."""
        try:
            download_url = dataset_info.get('download_url')
            if not download_url:
                print("❌ No se encontró URL de descarga para GitHub")
                return False
            
            # Obtener nombre del archivo
            filename = os.path.basename(urlparse(download_url).path)
            if not filename or '.' not in filename:
                filename = f"dataset.{dataset_info.get('format', 'csv')}"
            
            file_path = os.path.join(dataset_dir, filename)
            
            # Descargar archivo
            return self._download_file(download_url, file_path)
            
        except Exception as e:
            print(f"❌ Error descargando de GitHub: {str(e)}")
            return False
    
    def _download_uci_dataset(self, dataset_info: Dict[str, Any], dataset_dir: str) -> bool:
        """Descarga un dataset de UCI."""
        try:
            from sources.uci_scraper import UCISearcher
            
            uci_searcher = UCISearcher()
            return uci_searcher.download_dataset(dataset_info, dataset_dir)
            
        except Exception as e:
            print(f"❌ Error descargando de UCI: {str(e)}")
            return False
    
    def _download_generic_dataset(self, dataset_info: Dict[str, Any], dataset_dir: str) -> bool:
        """Descarga un dataset desde una URL genérica."""
        try:
            url = dataset_info.get('url') or dataset_info.get('download_url')
            if not url:
                print("❌ No se encontró URL para descarga genérica")
                return False
            
            # Intentar determinar el nombre del archivo
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            
            if not filename or '.' not in filename:
                # Usar formato del dataset si está disponible
                file_format = dataset_info.get('format', 'data')
                filename = f"dataset.{file_format}"
            
            file_path = os.path.join(dataset_dir, filename)
            
            return self._download_file(url, file_path)
            
        except Exception as e:
            print(f"❌ Error en descarga genérica: {str(e)}")
            return False
    
    def _download_file(self, url: str, file_path: str, max_size_mb: int = 500) -> bool:
        """
        Descarga un archivo desde una URL.
        
        Args:
            url (str): URL del archivo
            file_path (str): Ruta local donde guardar
            max_size_mb (int): Tamaño máximo en MB
            
        Returns:
            bool: True si se descargó correctamente
        """
        try:
            print(f"📥 Descargando archivo: {os.path.basename(file_path)}")
            
            response = self.session.get(url, stream=True, timeout=300)
            response.raise_for_status()
            
            # Verificar tamaño del archivo
            content_length = response.headers.get('content-length')
            if content_length:
                file_size_mb = int(content_length) / (1024 * 1024)
                if file_size_mb > max_size_mb:
                    print(f"❌ Archivo demasiado grande: {file_size_mb:.1f} MB (máximo: {max_size_mb} MB)")
                    return False
                print(f"📊 Tamaño del archivo: {file_size_mb:.1f} MB")
            
            # Descargar a archivo temporal primero
            with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                downloaded_size = 0
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        temp_file.write(chunk)
                        downloaded_size += len(chunk)
                        
                        # Verificar tamaño durante la descarga
                        if downloaded_size > max_size_mb * 1024 * 1024:
                            print(f"❌ Descarga cancelada: archivo demasiado grande")
                            os.unlink(temp_file.name)
                            return False
                
                temp_file_path = temp_file.name
            
            # Mover archivo temporal al destino final
            shutil.move(temp_file_path, file_path)
            
            file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
            print(f"✅ Archivo descargado: {file_size_mb:.1f} MB")
            
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error de red descargando archivo: {str(e)}")
            return False
        except Exception as e:
            print(f"❌ Error descargando archivo: {str(e)}")
            return False
    
    def _get_dataset_directory(self, title: str, source: str) -> str:
        """
        Obtiene el directorio donde guardar un dataset.
        
        Args:
            title (str): Título del dataset
            source (str): Fuente del dataset
            
        Returns:
            str: Ruta del directorio del dataset
        """
        from config import Config
        
        # Usar directorio de configuración o valor por defecto
        from config import Config
        base_dir = self.config.DATASETS_DIR if self.config else Config.DATASETS_DIR
        dataset_dirname = f"{source}_{title}"
        
        return os.path.join(base_dir, dataset_dirname)
    
    def _dataset_exists(self, dataset_dir: str) -> bool:
        """
        Verifica si un dataset ya existe.
        
        Args:
            dataset_dir (str): Directorio del dataset
            
        Returns:
            bool: True si existe y no está vacío
        """
        if not os.path.exists(dataset_dir):
            return False
        
        # Verificar si el directorio tiene archivos
        try:
            return len(os.listdir(dataset_dir)) > 0
        except OSError:
            return False
    
    def _sanitize_filename(self, filename: str) -> str:
        """
        Sanitiza un nombre de archivo para el sistema de archivos.
        
        Args:
            filename (str): Nombre original
            
        Returns:
            str: Nombre sanitizado
        """
        # Remover caracteres problemáticos
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # Remover espacios múltiples y reemplazar por guiones bajos
        filename = '_'.join(filename.split())
        
        # Limitar longitud
        if len(filename) > 100:
            filename = filename[:100]
        
        return filename
    
    def _save_dataset_metadata(self, dataset_info: Dict[str, Any], dataset_dir: str) -> None:
        """
        Guarda metadatos del dataset en el directorio.
        
        Args:
            dataset_info (Dict[str, Any]): Información del dataset
            dataset_dir (str): Directorio del dataset
        """
        try:
            import json
            
            metadata_path = os.path.join(dataset_dir, 'metadata.json')
            
            # Agregar información adicional
            metadata = dataset_info.copy()
            metadata['download_date'] = self._get_current_timestamp()
            metadata['local_path'] = dataset_dir
            
            # Obtener tamaño real del directorio
            total_size = self._get_directory_size(dataset_dir)
            metadata['downloaded_size_bytes'] = total_size
            metadata['downloaded_size'] = self._format_size(total_size)
            
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False, default=str)
                
        except Exception as e:
            print(f"⚠️  Error guardando metadatos: {str(e)}")
    
    def _get_directory_size(self, directory: str) -> int:
        """Calcula el tamaño total de un directorio."""
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    file_path = os.path.join(dirpath, filename)
                    try:
                        total_size += os.path.getsize(file_path)
                    except OSError:
                        pass
        except OSError:
            pass
        return total_size
    
    def _format_size(self, size_bytes: int) -> str:
        """Formatea un tamaño en bytes a representación legible."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"
    
    def _get_current_timestamp(self) -> str:
        """Obtiene el timestamp actual en formato ISO."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_downloaded_datasets(self) -> list:
        """
        Obtiene la lista de datasets ya descargados.
        
        Returns:
            list: Lista de datasets descargados con sus metadatos
        """
        from config import Config
        
        downloaded = []
        from config import Config
        datasets_dir = self.config.DATASETS_DIR if self.config else Config.DATASETS_DIR
        
        if not os.path.exists(datasets_dir):
            return downloaded
        
        try:
            for item in os.listdir(datasets_dir):
                item_path = os.path.join(datasets_dir, item)
                if os.path.isdir(item_path):
                    metadata_path = os.path.join(item_path, 'metadata.json')
                    if os.path.exists(metadata_path):
                        try:
                            import json
                            with open(metadata_path, 'r', encoding='utf-8') as f:
                                metadata = json.load(f)
                                downloaded.append(metadata)
                        except Exception:
                            # Si no se puede leer metadata, crear info básica
                            downloaded.append({
                                'title': item,
                                'local_path': item_path,
                                'source': 'unknown'
                            })
        except OSError:
            pass
        
        return downloaded

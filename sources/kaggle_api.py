"""
Módulo para búsqueda de datasets en Kaggle usando la API oficial.

Este módulo utiliza la librería oficial de Kaggle para buscar y obtener
información sobre datasets disponibles en la plataforma.
"""

import os
import tempfile
from typing import List, Dict, Any, Optional

# Importar Kaggle API de forma condicional para evitar errores de autenticación automática
try:
    from kaggle.api.kaggle_api_extended import KaggleApi
    KAGGLE_AVAILABLE = True
except ImportError:
    KaggleApi = None
    KAGGLE_AVAILABLE = False
except Exception as e:
    # Kaggle puede fallar si no está configurado, pero el módulo existe
    KaggleApi = None
    KAGGLE_AVAILABLE = False


class KaggleSearcher:
    """Clase para buscar datasets en Kaggle usando la API oficial."""
    
    def __init__(self, config):
        """
        Inicializa el buscador de Kaggle.
        
        Args:
            config: Objeto de configuración con credenciales de Kaggle
        """
        self.config = config
        self.api = None
        self._initialize_api()
    
    def _initialize_api(self) -> None:
        """Inicializa la API de Kaggle con las credenciales configuradas."""
        if not KAGGLE_AVAILABLE:
            print("⚠️  Kaggle API no está disponible (módulo no instalado o error de configuración)")
            return
        
        kaggle_config = self.config.get_kaggle_config()
        
        if not kaggle_config:
            print("⚠️  Kaggle API no configurada. Algunos datasets no estarán disponibles.")
            return
        
        try:
            # Configurar credenciales temporalmente
            os.environ['KAGGLE_USERNAME'] = kaggle_config['username']
            os.environ['KAGGLE_KEY'] = kaggle_config['key']
            
            # Inicializar API
            self.api = KaggleApi()
            self.api.authenticate()
            
            print("✅ Kaggle API inicializada correctamente")
            
        except Exception as e:
            print(f"❌ Error al inicializar Kaggle API: {str(e)}")
            self.api = None
    
    def search(self, query: str, max_results: int = None) -> List[Dict[str, Any]]:
        """
        Busca datasets en Kaggle relacionados con el término de búsqueda.
        
        Args:
            query (str): Término de búsqueda
            max_results (int, optional): Número máximo de resultados
            
        Returns:
            List[Dict[str, Any]]: Lista de datasets encontrados
        """
        if not self.api:
            print("⚠️  Kaggle API no disponible")
            return []
        
        try:
            # Usar el límite configurado si no se especifica uno
            if max_results is None:
                max_results = self.config.MAX_RESULTS_PER_SOURCE
            
            # Primero intentar búsqueda con término específico
            datasets = self.api.dataset_list(
                search=query,
                max_size=max_results,
                sort_by='hottest'
            )
            
            # Si no encuentra resultados con búsqueda específica, obtener populares y filtrar
            if not datasets:
                print(f"🔍 Búsqueda específica de '{query}' no dio resultados, buscando en populares...")
                all_datasets = self.api.dataset_list(
                    max_size=min(100, max_results * 5),  # Obtener más para filtrar
                    sort_by='hottest'
                )
                
                # Filtrar datasets que contengan el término de búsqueda
                query_lower = query.lower()
                datasets = []
                for dataset in all_datasets:
                    searchable_text = " ".join([
                        (dataset.title or "").lower(),
                        (dataset.subtitle or "").lower(),
                        (dataset.description or "").lower()
                    ])
                    
                    if query_lower in searchable_text:
                        datasets.append(dataset)
                        if len(datasets) >= max_results:
                            break
            
            results = []
            for dataset in datasets:
                dataset_info = {
                    'title': dataset.title,
                    'description': dataset.subtitle or dataset.description or '',
                    'url': f"https://www.kaggle.com/datasets/{dataset.ref}",
                    'source': 'kaggle',
                    'size': self._format_size(dataset.total_bytes),
                    'license': dataset.license_name,
                    'created_date': None,  # No disponible directamente
                    'last_updated': dataset.last_updated.isoformat() if dataset.last_updated else None,
                    'download_count': dataset.download_count,
                    'vote_count': dataset.vote_count,
                    'tags': dataset.tags if hasattr(dataset, 'tags') else [],
                    'owner': dataset.owner_name,
                    'file_count': len(dataset.files) if hasattr(dataset, 'files') else 0,
                    'ref': dataset.ref,  # Referencia para descarga
                    'format': 'multiple'  # Kaggle datasets pueden tener múltiples formatos
                }
                results.append(dataset_info)
            
            return results
            
        except Exception as e:
            print(f"❌ Error al buscar en Kaggle: {str(e)}")
            return []
    
    def get_download_info(self, dataset_ref: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene información de descarga para un dataset específico.
        
        Args:
            dataset_ref (str): Referencia del dataset (owner/dataset-name)
            
        Returns:
            Optional[Dict[str, Any]]: Información de descarga o None si hay error
        """
        if not self.api:
            return None
        
        try:
            # Obtener información detallada del dataset
            dataset = self.api.dataset_view(dataset_ref)
            
            # Obtener lista de archivos
            files = self.api.dataset_list_files(dataset_ref)
            
            download_info = {
                'ref': dataset_ref,
                'title': dataset.title,
                'total_size': dataset.totalBytes,
                'files': []
            }
            
            for file_info in files:
                file_data = {
                    'name': file_info.name,
                    'size': file_info.totalBytes,
                    'creation_date': file_info.creationDate.isoformat() if file_info.creationDate else None
                }
                download_info['files'].append(file_data)
            
            return download_info
            
        except Exception as e:
            print(f"❌ Error al obtener información de descarga: {str(e)}")
            return None
    
    def download_dataset(self, dataset_ref: str, download_path: str) -> bool:
        """
        Descarga un dataset de Kaggle.
        
        Args:
            dataset_ref (str): Referencia del dataset (owner/dataset-name)
            download_path (str): Ruta donde descargar el dataset
            
        Returns:
            bool: True si la descarga fue exitosa, False en caso contrario
        """
        if not self.api:
            print("❌ Kaggle API no disponible para descarga")
            return False
        
        try:
            print(f"📥 Descargando dataset de Kaggle: {dataset_ref}")
            
            # Crear directorio de destino
            os.makedirs(download_path, exist_ok=True)
            
            # Descargar directamente al directorio de destino
            self.api.dataset_download_files(
                dataset_ref,
                path=download_path,
                unzip=True,
                quiet=False
            )
            
            # Verificar que se descargaron archivos
            if os.path.exists(download_path) and os.listdir(download_path):
                print(f"✅ Dataset descargado exitosamente en {download_path}")
                return True
            else:
                print(f"❌ No se encontraron archivos descargados")
                return False
                
        except Exception as e:
            print(f"❌ Error al descargar dataset de Kaggle: {str(e)}")
            # Intentar método alternativo con descarga simple
            try:
                print("🔄 Intentando método de descarga alternativo...")
                self.api.dataset_download_file(
                    dataset_ref,
                    file_name=None,  # Descargar como ZIP
                    path=download_path
                )
                
                # Buscar archivo ZIP descargado y extraerlo
                zip_files = [f for f in os.listdir(download_path) if f.endswith('.zip')]
                if zip_files:
                    import zipfile
                    zip_path = os.path.join(download_path, zip_files[0])
                    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                        zip_ref.extractall(download_path)
                    os.remove(zip_path)  # Eliminar ZIP después de extraer
                    print(f"✅ Dataset extraído exitosamente")
                    return True
                else:
                    print(f"❌ No se encontró archivo ZIP descargado")
                    return False
                    
            except Exception as e2:
                print(f"❌ Error en método alternativo: {str(e2)}")
                return False
    
    def _format_size(self, size_bytes: int) -> str:
        """
        Formatea el tamaño en bytes a una representación legible.
        
        Args:
            size_bytes (int): Tamaño en bytes
            
        Returns:
            str: Tamaño formateado (ej: "1.2 MB")
        """
        if size_bytes is None:
            return "Desconocido"
        
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        
        return f"{size_bytes:.1f} PB"
    
    def is_available(self) -> bool:
        """
        Verifica si la API de Kaggle está disponible y configurada.
        
        Returns:
            bool: True si está disponible, False en caso contrario
        """
        return self.api is not None

"""
Módulo de logging para Data Getter.

Este módulo maneja el registro de metadatos de datasets descargados
en un archivo JSON, permitiendo llevar un historial de descargas.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional


class DatasetLogger:
    """Clase para registrar y gestionar logs de datasets descargados."""
    
    def __init__(self):
        """Inicializa el logger de datasets."""
        from config import Config
        self.log_file = Config.LOG_FILE
        self._ensure_log_file_exists()
    
    def _ensure_log_file_exists(self) -> None:
        """Crea el archivo de log si no existe."""
        if not os.path.exists(self.log_file):
            self._create_empty_log()
    
    def _create_empty_log(self) -> None:
        """Crea un archivo de log vacío con estructura inicial."""
        initial_data = {
            "metadata": {
                "created_date": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
                "version": "1.0",
                "total_datasets": 0,
                "sources": []
            },
            "datasets": []
        }
        
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(initial_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Error creando archivo de log: {str(e)}")
    
    def log_dataset(self, dataset_info: Dict[str, Any]) -> bool:
        """
        Registra un dataset en el log.
        
        Args:
            dataset_info (Dict[str, Any]): Información del dataset a registrar
            
        Returns:
            bool: True si se registró correctamente, False en caso contrario
        """
        try:
            # Leer log actual
            log_data = self._read_log()
            if log_data is None:
                return False
            
            # Preparar entrada del dataset
            log_entry = self._prepare_log_entry(dataset_info)
            
            # Verificar si ya existe (evitar duplicados)
            if not self._is_duplicate(log_entry, log_data['datasets']):
                # Agregar al log
                log_data['datasets'].append(log_entry)
                
                # Actualizar metadatos
                self._update_metadata(log_data, log_entry)
                
                # Guardar log actualizado
                return self._write_log(log_data)
            else:
                print(f"⚠️  Dataset ya está registrado: {dataset_info.get('title', 'Sin título')}")
                return True
                
        except Exception as e:
            print(f"❌ Error registrando dataset: {str(e)}")
            return False
    
    def _read_log(self) -> Optional[Dict[str, Any]]:
        """
        Lee el archivo de log actual.
        
        Returns:
            Optional[Dict[str, Any]]: Datos del log o None si hay error
        """
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  Archivo de log no encontrado, creando uno nuevo")
            self._create_empty_log()
            return self._read_log()
        except json.JSONDecodeError as e:
            print(f"❌ Error leyendo log JSON: {str(e)}")
            return None
        except Exception as e:
            print(f"❌ Error leyendo archivo de log: {str(e)}")
            return None
    
    def _write_log(self, log_data: Dict[str, Any]) -> bool:
        """
        Escribe datos al archivo de log.
        
        Args:
            log_data (Dict[str, Any]): Datos a escribir
            
        Returns:
            bool: True si se escribió correctamente
        """
        try:
            # Crear backup del archivo anterior
            self._create_backup()
            
            # Escribir nuevo archivo
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, indent=2, ensure_ascii=False, default=str)
            
            return True
            
        except Exception as e:
            print(f"❌ Error escribiendo archivo de log: {str(e)}")
            return False
    
    def _prepare_log_entry(self, dataset_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepara una entrada de log para un dataset.
        
        Args:
            dataset_info (Dict[str, Any]): Información del dataset
            
        Returns:
            Dict[str, Any]: Entrada de log preparada
        """
        current_time = datetime.now().isoformat()
        
        log_entry = {
            "id": self._generate_dataset_id(dataset_info),
            "title": dataset_info.get('title', 'Sin título'),
            "description": dataset_info.get('description', ''),
            "source": dataset_info.get('source', 'unknown'),
            "url": dataset_info.get('url', ''),
            "download_url": dataset_info.get('download_url', ''),
            "format": dataset_info.get('format', 'unknown'),
            "size": dataset_info.get('size', 'Desconocido'),
            "download_date": current_time,
            "created_date": dataset_info.get('created_date'),
            "last_updated": dataset_info.get('last_updated'),
            "local_path": dataset_info.get('local_path', ''),
            "tags": dataset_info.get('tags', []),
            "license": dataset_info.get('license', ''),
            "owner": dataset_info.get('owner', ''),
            "download_count": dataset_info.get('download_count', 0),
            "vote_count": dataset_info.get('vote_count', 0),
            "repository": dataset_info.get('repository', {}),
            "additional_metadata": {
                key: value for key, value in dataset_info.items() 
                if key not in [
                    'title', 'description', 'source', 'url', 'download_url', 
                    'format', 'size', 'created_date', 'last_updated', 'local_path',
                    'tags', 'license', 'owner', 'download_count', 'vote_count', 'repository'
                ]
            }
        }
        
        return log_entry
    
    def _generate_dataset_id(self, dataset_info: Dict[str, Any]) -> str:
        """
        Genera un ID único para un dataset.
        
        Args:
            dataset_info (Dict[str, Any]): Información del dataset
            
        Returns:
            str: ID único del dataset
        """
        import hashlib
        
        # Usar título, fuente y URL para generar ID único
        id_string = f"{dataset_info.get('title', '')}-{dataset_info.get('source', '')}-{dataset_info.get('url', '')}"
        
        return hashlib.md5(id_string.encode('utf-8')).hexdigest()[:12]
    
    def _is_duplicate(self, new_entry: Dict[str, Any], existing_entries: List[Dict[str, Any]]) -> bool:
        """
        Verifica si un dataset ya está registrado.
        
        Args:
            new_entry (Dict[str, Any]): Nueva entrada a verificar
            existing_entries (List[Dict[str, Any]]): Entradas existentes
            
        Returns:
            bool: True si es duplicado, False en caso contrario
        """
        new_id = new_entry['id']
        
        for entry in existing_entries:
            if entry.get('id') == new_id:
                return True
        
        return False
    
    def _update_metadata(self, log_data: Dict[str, Any], new_entry: Dict[str, Any]) -> None:
        """
        Actualiza los metadatos del log.
        
        Args:
            log_data (Dict[str, Any]): Datos del log
            new_entry (Dict[str, Any]): Nueva entrada agregada
        """
        metadata = log_data.get('metadata', {})
        
        # Actualizar contadores
        metadata['total_datasets'] = len(log_data['datasets'])
        metadata['last_updated'] = datetime.now().isoformat()
        
        # Actualizar lista de fuentes
        source = new_entry.get('source')
        if source and source not in metadata.get('sources', []):
            if 'sources' not in metadata:
                metadata['sources'] = []
            metadata['sources'].append(source)
        
        log_data['metadata'] = metadata
    
    def _create_backup(self) -> None:
        """Crea una copia de seguridad del archivo de log actual."""
        if os.path.exists(self.log_file):
            try:
                import shutil
                backup_path = f"{self.log_file}.backup"
                shutil.copy2(self.log_file, backup_path)
            except Exception as e:
                print(f"⚠️  Error creando backup: {str(e)}")
    
    def get_all_datasets(self) -> List[Dict[str, Any]]:
        """
        Obtiene todos los datasets registrados.
        
        Returns:
            List[Dict[str, Any]]: Lista de todos los datasets registrados
        """
        log_data = self._read_log()
        if log_data:
            return log_data.get('datasets', [])
        return []
    
    def get_datasets_by_source(self, source: str) -> List[Dict[str, Any]]:
        """
        Obtiene datasets filtrados por fuente.
        
        Args:
            source (str): Fuente a filtrar (kaggle, github, uci)
            
        Returns:
            List[Dict[str, Any]]: Datasets de la fuente especificada
        """
        all_datasets = self.get_all_datasets()
        return [dataset for dataset in all_datasets if dataset.get('source') == source]
    
    def search_datasets(self, query: str) -> List[Dict[str, Any]]:
        """
        Busca datasets en el log por término de búsqueda.
        
        Args:
            query (str): Término de búsqueda
            
        Returns:
            List[Dict[str, Any]]: Datasets que coinciden con la búsqueda
        """
        all_datasets = self.get_all_datasets()
        query_lower = query.lower()
        
        matching_datasets = []
        
        for dataset in all_datasets:
            # Buscar en título, descripción y tags
            searchable_text = " ".join([
                dataset.get('title', '').lower(),
                dataset.get('description', '').lower(),
                " ".join(dataset.get('tags', [])).lower()
            ])
            
            if query_lower in searchable_text:
                matching_datasets.append(dataset)
        
        return matching_datasets
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas del log de datasets.
        
        Returns:
            Dict[str, Any]: Estadísticas del log
        """
        log_data = self._read_log()
        if not log_data:
            return {}
        
        datasets = log_data.get('datasets', [])
        metadata = log_data.get('metadata', {})
        
        # Contadores por fuente
        source_counts = {}
        format_counts = {}
        
        for dataset in datasets:
            source = dataset.get('source', 'unknown')
            source_counts[source] = source_counts.get(source, 0) + 1
            
            format_type = dataset.get('format', 'unknown')
            format_counts[format_type] = format_counts.get(format_type, 0) + 1
        
        # Fechas
        download_dates = [d.get('download_date') for d in datasets if d.get('download_date')]
        first_download = min(download_dates) if download_dates else None
        last_download = max(download_dates) if download_dates else None
        
        statistics = {
            'total_datasets': len(datasets),
            'sources': source_counts,
            'formats': format_counts,
            'first_download': first_download,
            'last_download': last_download,
            'log_created': metadata.get('created_date'),
            'last_updated': metadata.get('last_updated')
        }
        
        return statistics
    
    def print_statistics(self) -> None:
        """Imprime estadísticas del log de forma legible."""
        stats = self.get_statistics()
        
        if not stats:
            print("📊 No hay estadísticas disponibles")
            return
        
        print("📊 Estadísticas de Datasets Descargados")
        print("=" * 40)
        print(f"Total de datasets: {stats['total_datasets']}")
        
        print("\n📁 Por fuente:")
        for source, count in stats.get('sources', {}).items():
            print(f"  {source}: {count}")
        
        print("\n📄 Por formato:")
        for format_type, count in stats.get('formats', {}).items():
            print(f"  {format_type}: {count}")
        
        if stats.get('first_download'):
            print(f"\n📅 Primera descarga: {stats['first_download'][:10]}")
        if stats.get('last_download'):
            print(f"📅 Última descarga: {stats['last_download'][:10]}")
    
    def export_to_csv(self, output_file: str = None) -> bool:
        """
        Exporta el log a formato CSV.
        
        Args:
            output_file (str, optional): Archivo de salida. Si no se especifica, 
                                       se usa datasets_log.csv
            
        Returns:
            bool: True si se exportó correctamente
        """
        try:
            import csv
            
            if output_file is None:
                output_file = self.log_file.replace('.json', '.csv')
            
            datasets = self.get_all_datasets()
            
            if not datasets:
                print("⚠️  No hay datasets para exportar")
                return False
            
            # Definir campos del CSV
            fieldnames = [
                'id', 'title', 'description', 'source', 'url', 'format',
                'size', 'download_date', 'created_date', 'last_updated',
                'local_path', 'license', 'owner'
            ]
            
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for dataset in datasets:
                    # Filtrar solo los campos que queremos en el CSV
                    csv_row = {field: dataset.get(field, '') for field in fieldnames}
                    writer.writerow(csv_row)
            
            print(f"✅ Log exportado a CSV: {output_file}")
            return True
            
        except Exception as e:
            print(f"❌ Error exportando a CSV: {str(e)}")
            return False

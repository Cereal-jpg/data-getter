"""
Módulo para búsqueda de datasets en GitHub usando la Search API.

Este módulo utiliza la API de GitHub para buscar repositorios y archivos
que contengan datasets en formatos específicos (.csv, .json, .parquet, etc.).
"""

import requests
import time
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin


class GitHubSearcher:
    """Clase para buscar datasets en GitHub usando la Search API."""
    
    def __init__(self, config):
        """
        Inicializa el buscador de GitHub.
        
        Args:
            config: Objeto de configuración con token de GitHub (opcional)
        """
        self.config = config
        self.github_config = config.get_github_config()
        self.session = requests.Session()
        
        # Configurar headers
        self.session.headers.update({
            'User-Agent': config.USER_AGENT,
            'Accept': 'application/vnd.github.v3+json'
        })
        
        # Agregar token si está disponible
        if self.github_config['token']:
            self.session.headers['Authorization'] = f"token {self.github_config['token']}"
        
        self.base_url = self.github_config['base_url']
        self.rate_limit_remaining = 60  # Límite por defecto sin autenticación
        self.rate_limit_reset = 0
    
    def search(self, query: str, max_results: int = None) -> List[Dict[str, Any]]:
        """
        Busca datasets en GitHub relacionados con el término de búsqueda.
        
        Args:
            query (str): Término de búsqueda
            max_results (int, optional): Número máximo de resultados
            
        Returns:
            List[Dict[str, Any]]: Lista de datasets encontrados
        """
        if max_results is None:
            max_results = self.config.MAX_RESULTS_PER_SOURCE
        
        all_results = []
        
        # Usar repository search en lugar de code search para evitar problemas de autenticación
        try:
            results = self._search_repositories(query, max_results)
            all_results.extend(results)
            
            # Verificar límite de rate limit
            if self.rate_limit_remaining <= 1:
                print("⚠️  Alcanzado límite de rate limit de GitHub. Esperando...")
                self._wait_for_rate_limit_reset()
            
        except Exception as e:
            print(f"❌ Error al buscar repositorios en GitHub: {str(e)}")
        
        # Limitar resultados al máximo solicitado
        return all_results[:max_results]
    
    def _search_repositories(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """
        Busca repositorios que contengan datasets relacionados con el query.
        
        Args:
            query (str): Término de búsqueda
            max_results (int): Máximo número de resultados
            
        Returns:
            List[Dict[str, Any]]: Lista de repositorios encontrados
        """
        results = []
        page = 1
        per_page = min(100, max_results)  # GitHub permite máximo 100 por página
        
        while len(results) < max_results:
            # Construir query de búsqueda más simple y efectiva
            search_query = f"{query} dataset"
            
            params = {
                'q': search_query,
                'sort': 'stars',
                'order': 'desc',
                'page': page,
                'per_page': per_page
            }
            
            try:
                response = self.session.get(
                    urljoin(self.base_url, '/search/repositories'),
                    params=params,
                    timeout=30
                )
                
                # Actualizar información de rate limit
                self._update_rate_limit_info(response.headers)
                
                if response.status_code == 403 and 'rate limit' in response.text.lower():
                    print("⚠️  Rate limit alcanzado en GitHub")
                    break
                
                response.raise_for_status()
                data = response.json()
                
                if not data.get('items'):
                    break
                
                # Procesar resultados
                for item in data['items']:
                    if len(results) >= max_results:
                        break
                    
                    repo_info = self._process_repository_item(item)
                    if repo_info:
                        results.append(repo_info)
                
                # Si no hay más páginas, salir
                if len(data['items']) < per_page:
                    break
                
                page += 1
                
                # Pequeña pausa para evitar rate limiting
                time.sleep(0.1)
                
            except requests.exceptions.RequestException as e:
                print(f"❌ Error en request a GitHub: {str(e)}")
                break
            except Exception as e:
                print(f"❌ Error procesando respuesta de GitHub: {str(e)}")
                break
        
        return results
    
    def _search_files(self, query: str, extension: str, max_results: int) -> List[Dict[str, Any]]:
        """
        Busca archivos específicos por extensión en GitHub.
        
        Args:
            query (str): Término de búsqueda
            extension (str): Extensión de archivo (ej: .csv)
            max_results (int): Máximo número de resultados
            
        Returns:
            List[Dict[str, Any]]: Lista de archivos encontrados
        """
        results = []
        page = 1
        per_page = min(100, max_results)  # GitHub permite máximo 100 por página
        
        while len(results) < max_results:
            # Construir query de búsqueda
            search_query = f"{query} extension:{extension[1:]} size:>1000"  # Archivos > 1KB
            
            params = {
                'q': search_query,
                'sort': 'indexed',
                'order': 'desc',
                'page': page,
                'per_page': per_page
            }
            
            try:
                response = self.session.get(
                    urljoin(self.base_url, '/search/code'),
                    params=params,
                    timeout=30
                )
                
                # Actualizar información de rate limit
                self._update_rate_limit_info(response.headers)
                
                if response.status_code == 403 and 'rate limit' in response.text.lower():
                    print("⚠️  Rate limit alcanzado en GitHub")
                    break
                
                response.raise_for_status()
                data = response.json()
                
                if not data.get('items'):
                    break
                
                # Procesar resultados
                for item in data['items']:
                    if len(results) >= max_results:
                        break
                    
                    file_info = self._process_file_item(item, extension)
                    if file_info:
                        results.append(file_info)
                
                # Si no hay más páginas, salir
                if len(data['items']) < per_page:
                    break
                
                page += 1
                
                # Pequeña pausa para evitar rate limiting
                time.sleep(0.1)
                
            except requests.exceptions.RequestException as e:
                print(f"❌ Error en request a GitHub: {str(e)}")
                break
            except Exception as e:
                print(f"❌ Error procesando respuesta de GitHub: {str(e)}")
                break
        
        return results
    
    def _process_repository_item(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Procesa un item de repositorio de los resultados de búsqueda.
        
        Args:
            item (Dict[str, Any]): Item de la API de GitHub
            
        Returns:
            Optional[Dict[str, Any]]: Información del repositorio procesada
        """
        try:
            # Construir URL de descarga (típicamente como ZIP)
            download_url = f"{item.get('html_url', '')}/archive/refs/heads/{item.get('default_branch', 'main')}.zip"
            
            repo_info = {
                'title': f"{item.get('name', 'Repository')} - {item.get('full_name', '')}",
                'description': item.get('description', '') or f"Repositorio con datasets",
                'url': item.get('html_url', ''),
                'download_url': download_url,
                'source': 'github',
                'size': self._format_repo_size(item.get('size', 0)),
                'format': 'repository',  # Es un repositorio completo
                'repository': {
                    'name': item.get('full_name', ''),
                    'stars': item.get('stargazers_count', 0),
                    'language': item.get('language', ''),
                    'updated_at': item.get('updated_at', ''),
                    'owner': item.get('owner', {}).get('login', ''),
                    'topics': item.get('topics', [])
                },
                'created_date': item.get('created_at', ''),
                'last_updated': item.get('updated_at', ''),
                'owner': item.get('owner', {}).get('login', ''),
                'license': item.get('license', {}).get('name', '') if item.get('license') else ''
            }
            
            return repo_info
            
        except Exception as e:
            print(f"❌ Error procesando repositorio de GitHub: {str(e)}")
            return None
    
    def _format_repo_size(self, size_kb: int) -> str:
        """
        Formatea el tamaño del repositorio de KB a una representación legible.
        
        Args:
            size_kb (int): Tamaño en KB
            
        Returns:
            str: Tamaño formateado
        """
        if size_kb == 0:
            return "Desconocido"
        
        size_bytes = size_kb * 1024
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        
        return f"{size_bytes:.1f} PB"
        """
        Procesa un item de archivo de los resultados de búsqueda.
        
        Args:
            item (Dict[str, Any]): Item de la API de GitHub
            extension (str): Extensión del archivo
            
        Returns:
            Optional[Dict[str, Any]]: Información del archivo procesada
        """
        try:
            repository = item.get('repository', {})
            
            # Construir URL de descarga raw
            download_url = item.get('html_url', '').replace('github.com', 'raw.githubusercontent.com').replace('/blob/', '/')
            
            file_info = {
                'title': f"{item.get('name', 'Dataset')} - {repository.get('name', 'Repository')}",
                'description': repository.get('description', '') or f"Dataset en formato {extension}",
                'url': item.get('html_url', ''),
                'download_url': download_url,
                'source': 'github',
                'size': self._get_file_size(item),
                'format': extension[1:],  # Sin el punto
                'repository': {
                    'name': repository.get('full_name', ''),
                    'stars': repository.get('stargazers_count', 0),
                    'language': repository.get('language', ''),
                    'updated_at': repository.get('updated_at', ''),
                    'owner': repository.get('owner', {}).get('login', '')
                },
                'file_path': item.get('path', ''),
                'created_date': repository.get('created_at', ''),
                'last_updated': repository.get('updated_at', '')
            }
            
            return file_info
            
        except Exception as e:
            print(f"❌ Error procesando item de GitHub: {str(e)}")
            return None
    
    def _get_file_size(self, item: Dict[str, Any]) -> str:
        """
        Intenta obtener el tamaño del archivo (GitHub no siempre lo proporciona en búsquedas).
        
        Args:
            item (Dict[str, Any]): Item de la API de GitHub
            
        Returns:
            str: Tamaño del archivo o "Desconocido"
        """
        # GitHub Search API no incluye tamaño de archivo directamente
        # Podríamos hacer una request adicional, pero para evitar rate limiting
        # devolvemos "Desconocido" por ahora
        return "Desconocido"
    
    def _update_rate_limit_info(self, headers: Dict[str, str]) -> None:
        """
        Actualiza la información de rate limit basada en los headers de respuesta.
        
        Args:
            headers (Dict[str, str]): Headers de la respuesta HTTP
        """
        try:
            self.rate_limit_remaining = int(headers.get('X-RateLimit-Remaining', 60))
            self.rate_limit_reset = int(headers.get('X-RateLimit-Reset', 0))
        except (ValueError, TypeError):
            pass
    
    def _wait_for_rate_limit_reset(self) -> None:
        """Espera hasta que se resetee el rate limit."""
        if self.rate_limit_reset > 0:
            current_time = int(time.time())
            wait_time = max(0, self.rate_limit_reset - current_time)
            
            if wait_time > 0:
                print(f"⏳ Esperando {wait_time} segundos para reset de rate limit...")
                time.sleep(wait_time + 1)  # +1 segundo de margen
    
    def get_file_content_info(self, file_url: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene información adicional sobre un archivo específico.
        
        Args:
            file_url (str): URL del archivo en GitHub
            
        Returns:
            Optional[Dict[str, Any]]: Información del archivo o None si hay error
        """
        try:
            # Convertir URL de HTML a API URL
            api_url = file_url.replace('github.com', 'api.github.com/repos').replace('/blob/', '/contents/')
            
            response = self.session.get(api_url, timeout=30)
            self._update_rate_limit_info(response.headers)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'name': data.get('name'),
                    'size': data.get('size'),
                    'download_url': data.get('download_url'),
                    'sha': data.get('sha'),
                    'encoding': data.get('encoding')
                }
        
        except Exception as e:
            print(f"❌ Error obteniendo información del archivo: {str(e)}")
        
        return None
    
    def download_file(self, download_url: str, local_path: str) -> bool:
        """
        Descarga un archivo desde GitHub.
        
        Args:
            download_url (str): URL de descarga del archivo
            local_path (str): Ruta local donde guardar el archivo
            
        Returns:
            bool: True si la descarga fue exitosa, False en caso contrario
        """
        try:
            response = self.session.get(download_url, stream=True, timeout=self.config.DOWNLOAD_TIMEOUT)
            response.raise_for_status()
            
            # Verificar tamaño del archivo
            content_length = response.headers.get('content-length')
            if content_length:
                file_size_mb = int(content_length) / (1024 * 1024)
                if file_size_mb > self.config.MAX_FILE_SIZE_MB:
                    print(f"❌ Archivo demasiado grande: {file_size_mb:.1f} MB")
                    return False
            
            # Guardar archivo
            with open(local_path, 'wb') as file:
                for chunk in response.iter_content(chunk_size=8192):
                    file.write(chunk)
            
            return True
            
        except Exception as e:
            print(f"❌ Error descargando archivo: {str(e)}")
            return False
    
    def is_available(self) -> bool:
        """
        Verifica si GitHub API está disponible.
        
        Returns:
            bool: True si está disponible, False en caso contrario
        """
        try:
            response = self.session.get(urljoin(self.base_url, '/rate_limit'), timeout=10)
            return response.status_code == 200
        except:
            return False

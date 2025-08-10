"""
Configuración del proyecto Data Getter

Este archivo contiene la configuración global del proyecto, incluyendo
claves API, URLs de endpoints y parámetros de configuración.

Para usar las APIs de Kaggle y GitHub, configura las siguientes variables:
- KAGGLE_USERNAME y KAGGLE_KEY para Kaggle API
- GITHUB_TOKEN para GitHub API (opcional pero recomendado para mayor límite de requests)
"""

import os
from typing import Optional


class Config:
    """Clase de configuración centralizada para el proyecto Data Getter."""
    
    # Configuración de directorios
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    # Directorio por defecto para datasets (puede ser cambiado por el usuario)
    DEFAULT_DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
    # Usar variable de entorno o directorio por defecto
    DATASETS_DIR = os.path.expanduser(os.getenv('DATA_GETTER_DOWNLOAD_DIR', DEFAULT_DATASETS_DIR))
    LOG_FILE = os.path.join(BASE_DIR, "datasets_log.json")
    
    # Configuración de Kaggle API
    # Opción 1: Variables de entorno (recomendado)
    KAGGLE_USERNAME = os.getenv('KAGGLE_USERNAME')
    KAGGLE_KEY = os.getenv('KAGGLE_KEY')
    
    # Configuración de GitHub API
    # Token opcional pero recomendado para mayor límite de requests
    GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
    # GITHUB_TOKEN = "tu_token_github"  # Alternativa sin variable de entorno
    
    # URLs y endpoints
    GITHUB_API_BASE = "https://api.github.com"
    UCI_ML_REPO_URL = "https://archive.ics.uci.edu/ml/datasets.php"
    
    # Configuración de búsqueda
    MAX_RESULTS_PER_SOURCE = 20  # Máximo número de resultados por fuente
    DOWNLOAD_TIMEOUT = 300  # Timeout para descargas en segundos (5 minutos)
    MAX_FILE_SIZE_MB = 500  # Tamaño máximo de archivo a descargar (MB)
    
    # Formatos de archivo soportados para búsqueda en GitHub
    SUPPORTED_FILE_EXTENSIONS = ['.csv', '.json', '.parquet', '.xlsx', '.tsv']
    
    # Configuración de logging
    LOG_LEVEL = "INFO"
    
    # User Agent para requests web
    USER_AGENT = "Data-Getter/1.0 (Dataset Search Tool)"
    
    @classmethod
    def validate_config(cls) -> dict:
        """
        Valida la configuración y retorna el estado de cada servicio.
        
        Returns:
            dict: Estado de configuración de cada servicio
        """
        status = {
            'kaggle': cls.KAGGLE_USERNAME is not None and cls.KAGGLE_KEY is not None,
            'github': True,  # GitHub funciona sin token pero con límites
            'github_authenticated': cls.GITHUB_TOKEN is not None,
            'uci': True,  # UCI no requiere autenticación
            'directories': os.path.exists(cls.DATASETS_DIR)
        }
        
        return status
    
    @classmethod
    def get_kaggle_config(cls) -> Optional[dict]:
        """
        Retorna la configuración de Kaggle si está disponible.
        
        Returns:
            Optional[dict]: Configuración de Kaggle o None si no está configurada
        """
        if cls.KAGGLE_USERNAME and cls.KAGGLE_KEY:
            return {
                'username': cls.KAGGLE_USERNAME,
                'key': cls.KAGGLE_KEY
            }
        return None
    
    @classmethod
    def get_github_config(cls) -> dict:
        """
        Retorna la configuración de GitHub.
        
        Returns:
            dict: Configuración de GitHub
        """
        return {
            'token': cls.GITHUB_TOKEN,
            'base_url': cls.GITHUB_API_BASE,
            'authenticated': cls.GITHUB_TOKEN is not None
        }
    
    @classmethod
    def ensure_directories(cls) -> None:
        """Crea los directorios necesarios si no existen."""
        os.makedirs(cls.DATASETS_DIR, exist_ok=True)
    
    @classmethod
    def set_download_directory(cls, new_dir: str) -> bool:
        """
        Cambia el directorio de descarga de datasets.
        
        Args:
            new_dir (str): Nueva ruta para descargar datasets
            
        Returns:
            bool: True si el cambio fue exitoso, False si hubo error
        """
        try:
            # Expandir ~ y variables de entorno
            expanded_dir = os.path.expanduser(new_dir)
            
            # Crear el directorio si no existe
            os.makedirs(expanded_dir, exist_ok=True)
            
            # Verificar que el directorio sea escribible
            test_file = os.path.join(expanded_dir, '.test_write')
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            
            # Actualizar la configuración
            cls.DATASETS_DIR = expanded_dir
            print(f"✅ Directorio de descarga cambiado a: {expanded_dir}")
            return True
            
        except Exception as e:
            print(f"❌ Error al configurar directorio {new_dir}: {str(e)}")
            return False
    
    @classmethod
    def get_download_directory(cls) -> str:
        """
        Retorna el directorio actual de descarga.
        
        Returns:
            str: Ruta del directorio de descarga
        """
        return cls.DATASETS_DIR
    
    @classmethod
    def print_config_status(cls) -> None:
        """Imprime el estado actual de la configuración."""
        status = cls.validate_config()
        
        print("\n" + "="*60)
        print("⚙️  ESTADO DETALLADO DE LA CONFIGURACIÓN")
        print("="*60)
        
        # Estado de las APIs
        print("\n🔌 APIs CONFIGURADAS:")
        print(f"   Kaggle API: {'✅ Configurada' if status['kaggle'] else '❌ No configurada'}")
        if status['kaggle']:
            print(f"      Usuario: {cls.KAGGLE_USERNAME}")
            print(f"      Clave: {'*' * 8}{cls.KAGGLE_KEY[-4:] if cls.KAGGLE_KEY else 'No configurada'}")
        
        print(f"   GitHub API: {'✅ Con token' if status['github_authenticated'] else '⚠️  Sin token (límites aplicables)'}")
        if status['github_authenticated']:
            print(f"      Token: {'*' * 8}{cls.GITHUB_TOKEN[-4:] if cls.GITHUB_TOKEN else 'No configurado'}")
            print(f"      Límites: Sin restricciones de rate")
        else:
            print(f"      Límites: 60 requests por hora")
            
        print(f"   UCI Repository: {'✅ Disponible' if status['uci'] else '❌ No disponible'}")
        
        # Configuración de directorios
        print(f"\n📁 CONFIGURACIÓN DE ARCHIVOS:")
        print(f"   Directorio de descarga: {'✅ Existe' if status['directories'] else '❌ No existe'}")
        print(f"      � Ubicación: {cls.DATASETS_DIR}")
        print(f"      📊 Espacio disponible: {cls._get_free_space(cls.DATASETS_DIR)}")
        print(f"   Log de datasets: {cls.LOG_FILE}")
        
        # Configuración de búsqueda
        print(f"\n🔍 CONFIGURACIÓN DE BÚSQUEDA:")
        print(f"   Resultados máximos por fuente: {cls.MAX_RESULTS_PER_SOURCE}")
        print(f"   Timeout de descarga: {cls.DOWNLOAD_TIMEOUT} segundos")
        print(f"   Tamaño máximo de archivo: {cls.MAX_FILE_SIZE_MB} MB")
        print(f"   Formatos soportados: {', '.join(cls.SUPPORTED_FILE_EXTENSIONS)}")
        
        # Consejos de configuración
        if not status['kaggle']:
            print(f"\n💡 PARA CONFIGURAR KAGGLE API:")
            print(f"   1. Crea una cuenta en kaggle.com")
            print(f"   2. Ve a Account → API → Create New Token")
            print(f"   3. Descarga kaggle.json y colócalo en ~/.kaggle/")
            print(f"   4. O configura variables de entorno:")
            print(f"      export KAGGLE_USERNAME='tu_usuario'")
            print(f"      export KAGGLE_KEY='tu_api_key'")
        
        if not status['github_authenticated']:
            print(f"\n💡 PARA CONFIGURAR GITHUB API (OPCIONAL):")
            print(f"   1. Ve a GitHub → Settings → Developer settings → Personal access tokens")
            print(f"   2. Crea un token con permisos de lectura pública")
            print(f"   3. Configura la variable de entorno:")
            print(f"      export GITHUB_TOKEN='tu_token'")
        
        print(f"\n💡 PARA CAMBIAR DIRECTORIO DE DESCARGA:")
        print(f"   • Usa la opción 2 en el menú principal")
        print(f"   • O configura: export DATA_GETTER_DOWNLOAD_DIR='~/tu_directorio'")
        
        print("="*60)
        input("📌 Presiona Enter para volver al menú principal...")
        
    @classmethod
    def _get_free_space(cls, path: str) -> str:
        """Obtiene el espacio libre en el directorio especificado."""
        try:
            import shutil
            total, used, free = shutil.disk_usage(path)
            free_gb = free // (1024**3)
            return f"{free_gb} GB libres"
        except Exception:
            return "No disponible"


# Crear directorios al importar el módulo
Config.ensure_directories()

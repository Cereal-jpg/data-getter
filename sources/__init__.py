"""
Módulo sources - Fuentes de datos para Data Getter

Este paquete contiene las implementaciones para buscar datasets en diferentes fuentes:
- kaggle_api.py: Búsqueda en Kaggle usando la API oficial
- github_api.py: Búsqueda en GitHub usando la Search API
- uci_scraper.py: Web scraping del UCI Machine Learning Repository
"""

# Importaciones robustas que manejan errores de dependencias
try:
    from .kaggle_api import KaggleSearcher
except ImportError as e:
    print(f"⚠️  Warning: No se pudo importar KaggleSearcher: {e}")
    KaggleSearcher = None

try:
    from .github_api import GitHubSearcher
except ImportError as e:
    print(f"⚠️  Warning: No se pudo importar GitHubSearcher: {e}")
    GitHubSearcher = None

try:
    from .uci_scraper import UCISearcher
except ImportError as e:
    print(f"⚠️  Warning: No se pudo importar UCISearcher: {e}")
    UCISearcher = None

__all__ = ['KaggleSearcher', 'GitHubSearcher', 'UCISearcher']

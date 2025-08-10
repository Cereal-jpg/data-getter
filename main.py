#!/usr/bin/env python3
"""
Data Getter - Herramienta para buscar y descargar datasets

Este script permite buscar y descargar datasets relacionados con un tema específico
desde múltiples fuentes de datos:
- Kaggle API
- GitHub Search API (filtrando archivos .csv, .json, .parquet)
- UCI Machine Learning Repository

Uso:
    python main.py

El programa solicitará al usuario un tema o palabra clave para buscar datasets
relacionados. Los datasets se descargarán en la carpeta 'datasets/' y se
mantendrá un registro en 'datasets_log.json'.

Requisitos:
    - Python 3.10+
    - Internet connection
    - Claves API configuradas en config.py (opcional para Kaggle y GitHub)

Autor: Data Getter Project
Fecha: 2025
"""

import sys
import os
from typing import List, Dict, Any

# Agregar el directorio actual al path para importar módulos locales
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from config import Config
    from sources.kaggle_api import KaggleSearcher
    from sources.github_api import GitHubSearcher
    from sources.uci_scraper import UCISearcher
    from utils.logger import DatasetLogger
    from utils.downloader import DatasetDownloader
except ImportError as e:
    print(f"❌ Error importando módulos: {e}")
    print("Asegúrate de haber instalado todas las dependencias con: pip install -r requirements.txt")
    sys.exit(1)


class DataGetter:
    """Clase principal para coordinar la búsqueda y descarga de datasets."""
    
    def __init__(self):
        """Inicializa el DataGetter con todas las fuentes de datos disponibles."""
        self.config = Config()
        self.logger = DatasetLogger()
        self.downloader = DatasetDownloader()
        
        # Inicializar fuentes de datos disponibles
        self.searchers = {}
        
        # Intentar inicializar Kaggle
        try:
            if KaggleSearcher is not None:
                self.searchers['kaggle'] = KaggleSearcher(self.config)
            else:
                print("⚠️  Kaggle searcher no disponible")
        except Exception as e:
            print(f"⚠️  Error inicializando Kaggle: {e}")
        
        # Intentar inicializar GitHub
        try:
            if GitHubSearcher is not None:
                self.searchers['github'] = GitHubSearcher(self.config)
            else:
                print("⚠️  GitHub searcher no disponible")
        except Exception as e:
            print(f"⚠️  Error inicializando GitHub: {e}")
        
        # Intentar inicializar UCI
        try:
            if UCISearcher is not None:
                self.searchers['uci'] = UCISearcher()
            else:
                print("⚠️  UCI searcher no disponible")
        except Exception as e:
            print(f"⚠️  Error inicializando UCI: {e}")
        
        if not self.searchers:
            raise Exception("No se pudo inicializar ninguna fuente de datos")
        
    def search_datasets(self, query: str) -> Dict[str, List[Dict[str, Any]]]:
        """
        Busca datasets en todas las fuentes disponibles.
        
        Args:
            query (str): Término de búsqueda
            
        Returns:
            Dict[str, List[Dict[str, Any]]]: Resultados por fuente
        """
        results = {}
        
        print(f"\n🔍 Buscando datasets relacionados con: '{query}'\n")
        
        for source_name, searcher in self.searchers.items():
            try:
                print(f"Buscando en {source_name.upper()}...")
                source_results = searcher.search(query)
                results[source_name] = source_results
                print(f"✅ Encontrados {len(source_results)} datasets en {source_name}")
                
            except Exception as e:
                print(f"❌ Error al buscar en {source_name}: {str(e)}")
                results[source_name] = []
                
        return results
    
    def display_results(self, results: Dict[str, List[Dict[str, Any]]]) -> None:
        """
        Muestra los resultados de búsqueda al usuario.
        
        Args:
            results (Dict[str, List[Dict[str, Any]]]): Resultados por fuente
        """
        total_datasets = sum(len(datasets) for datasets in results.values())
        
        if total_datasets == 0:
            print("\n❌ No se encontraron datasets para el término de búsqueda.")
            return
            
        print(f"\n📊 Se encontraron {total_datasets} datasets en total:\n")
        
        for source_name, datasets in results.items():
            if datasets:
                print(f"--- {source_name.upper()} ({len(datasets)} datasets) ---")
                for i, dataset in enumerate(datasets[:5], 1):  # Mostrar solo los primeros 5
                    print(f"{i}. {dataset.get('title', 'Sin título')}")
                    print(f"   Fuente: {dataset.get('source', source_name)}")
                    if 'size' in dataset:
                        print(f"   Tamaño: {dataset['size']}")
                    print(f"   URL: {dataset.get('url', 'N/A')}")
                    # Agregar más detalles para GitHub
                    if source_name == 'github' and 'repository' in dataset:
                        repo_info = dataset['repository']
                        print(f"   ⭐ Stars: {repo_info.get('stars', 0)} | Lenguaje: {repo_info.get('language', 'N/A')}")
                        print(f"   👤 Autor: {repo_info.get('owner', 'N/A')}")
                    print()
                    
                if len(datasets) > 5:
                    print(f"   ... y {len(datasets) - 5} más\n")
                    
        # Ofrecer ver todos los resultados si hay muchos
        if total_datasets > 10:
            self._offer_detailed_view(results)
                    
    def _offer_detailed_view(self, results: Dict[str, List[Dict[str, Any]]]) -> None:
        """
        Ofrece al usuario ver todos los resultados detalladamente.
        
        Args:
            results (Dict[str, List[Dict[str, Any]]]): Resultados por fuente
        """
        while True:
            print("🔍 ¿Deseas ver todos los resultados detalladamente antes de descargar?")
            print("1. Sí, mostrar todos los resultados")
            print("2. No, continuar con las opciones de descarga")
            
            choice = input("\nElije una opción (1-2): ").strip()
            
            if choice == "1":
                self._show_detailed_results(results)
                break
            elif choice == "2":
                break
            else:
                print("❌ Opción inválida. Intenta de nuevo.")
                
    def _show_detailed_results(self, results: Dict[str, List[Dict[str, Any]]]) -> None:
        """
        Muestra todos los resultados con detalles completos.
        
        Args:
            results (Dict[str, List[Dict[str, Any]]]): Resultados por fuente
        """
        print("\n" + "="*80)
        print("📋 VISTA DETALLADA DE TODOS LOS RESULTADOS")
        print("="*80)
        
        for source_name, datasets in results.items():
            if not datasets:
                continue
                
            print(f"\n🔸 {source_name.upper()} - {len(datasets)} datasets:")
            print("-" * 50)
            
            for i, dataset in enumerate(datasets, 1):
                print(f"\n📄 [{i}] {dataset.get('title', 'Sin título')}")
                print(f"   📂 Fuente: {dataset.get('source', source_name)}")
                
                # Información básica
                if 'size' in dataset:
                    print(f"   📊 Tamaño: {dataset['size']}")
                if 'format' in dataset:
                    print(f"   📋 Formato: {dataset['format']}")
                    
                # Información específica de GitHub
                if source_name == 'github' and 'repository' in dataset:
                    repo_info = dataset['repository']
                    print(f"   ⭐ Stars: {repo_info.get('stars', 0):,}")
                    print(f"   🔤 Lenguaje: {repo_info.get('language', 'N/A')}")
                    print(f"   👤 Autor: {repo_info.get('owner', 'N/A')}")
                    print(f"   📅 Actualizado: {repo_info.get('updated_at', 'N/A')[:10]}")
                    
                # Información específica de Kaggle
                if source_name == 'kaggle' and 'dataset_info' in dataset:
                    kaggle_info = dataset['dataset_info']
                    if 'vote_count' in kaggle_info:
                        print(f"   👍 Votos: {kaggle_info['vote_count']}")
                    if 'download_count' in kaggle_info:
                        print(f"   ⬇️  Descargas: {kaggle_info['download_count']}")
                    if 'license_name' in kaggle_info:
                        print(f"   📜 Licencia: {kaggle_info['license_name']}")
                
                # Descripción
                description = dataset.get('description', '')
                if description:
                    desc_short = description[:100] + "..." if len(description) > 100 else description
                    print(f"   📝 Descripción: {desc_short}")
                    
                # URL de descarga
                print(f"   🔗 URL: {dataset.get('url', 'N/A')}")
                
                if 'download_url' in dataset and dataset['download_url'] != dataset.get('url'):
                    print(f"   ⬇️  Descarga: {dataset['download_url']}")
        
        print("\n" + "="*80)
        input("📌 Presiona Enter para continuar...")
        
    def download_datasets(self, results: Dict[str, List[Dict[str, Any]]]) -> None:
        """
        Permite al usuario seleccionar y descargar datasets.
        
        Args:
            results (Dict[str, List[Dict[str, Any]]]): Resultados por fuente
        """
        while True:
            print("\n📥 Opciones de descarga:")
            print("1. Descargar todos los datasets encontrados")
            print("2. Seleccionar datasets específicos por fuente")
            print("3. Ver vista detallada de todos los resultados")
            print("4. Salir sin descargar")
            
            choice = input("\nElije una opción (1-4): ").strip()
            
            if choice == "1":
                self._confirm_and_download_all(results)
                break
            elif choice == "2":
                self._download_selected_datasets(results)
                break
            elif choice == "3":
                self._show_detailed_results(results)
                # Después de mostrar detalles, volver al menú
                continue
            elif choice == "4":
                print("👋 Saliendo sin descargar datasets.")
                break
            else:
                print("❌ Opción inválida. Intenta de nuevo.")
                
    def _confirm_and_download_all(self, results: Dict[str, List[Dict[str, Any]]]) -> None:
        """
        Confirma y descarga todos los datasets con vista previa.
        
        Args:
            results (Dict[str, List[Dict[str, Any]]]): Resultados por fuente
        """
        total_datasets = sum(len(datasets) for datasets in results.values())
        
        print(f"\n⚠️  Estás a punto de descargar {total_datasets} datasets:")
        for source_name, datasets in results.items():
            if datasets:
                print(f"   • {source_name.upper()}: {len(datasets)} datasets")
        
        print(f"\n📁 Los archivos se guardarán en: {self.config.DATASETS_DIR}")
        
        while True:
            confirm = input("\n¿Confirmas la descarga? (s/n): ").strip().lower()
            if confirm in ['s', 'si', 'sí', 'y', 'yes']:
                self._download_all_datasets(results)
                break
            elif confirm in ['n', 'no']:
                print("❌ Descarga cancelada.")
                break
            else:
                print("❌ Respuesta inválida. Usa 's' para sí o 'n' para no.")
                
    def _download_all_datasets(self, results: Dict[str, List[Dict[str, Any]]]) -> None:
        """Descarga todos los datasets encontrados."""
        total_downloaded = 0
        
        for source_name, datasets in results.items():
            if datasets:
                print(f"\n📥 Descargando datasets de {source_name.upper()}...")
                for dataset in datasets:
                    try:
                        if self.downloader.download_dataset(dataset):
                            self.logger.log_dataset(dataset)
                            total_downloaded += 1
                            print(f"✅ Descargado: {dataset.get('title', 'Dataset')}")
                        else:
                            print(f"⏭️  Omitido (ya existe): {dataset.get('title', 'Dataset')}")
                    except Exception as e:
                        print(f"❌ Error al descargar {dataset.get('title', 'Dataset')}: {str(e)}")
                        
        print(f"\n🎉 Descarga completada! Total descargados: {total_downloaded}")
        
    def _download_selected_datasets(self, results: Dict[str, List[Dict[str, Any]]]) -> None:
        """Permite seleccionar datasets específicos para descargar."""
        for source_name, datasets in results.items():
            if not datasets:
                continue
                
            print(f"\n📋 Datasets disponibles en {source_name.upper()}:")
            for i, dataset in enumerate(datasets, 1):
                print(f"{i}. {dataset.get('title', 'Sin título')}")
                
            indices_input = input(f"\nIngresa los números de los datasets a descargar (ej: 1,3,5) o 'skip' para omitir {source_name}: ")
            
            if indices_input.lower() == 'skip':
                continue
                
            try:
                indices = [int(x.strip()) - 1 for x in indices_input.split(',')]
                for idx in indices:
                    if 0 <= idx < len(datasets):
                        dataset = datasets[idx]
                        try:
                            if self.downloader.download_dataset(dataset):
                                self.logger.log_dataset(dataset)
                                print(f"✅ Descargado: {dataset.get('title', 'Dataset')}")
                            else:
                                print(f"⏭️  Omitido (ya existe): {dataset.get('title', 'Dataset')}")
                        except Exception as e:
                            print(f"❌ Error al descargar: {str(e)}")
                    else:
                        print(f"❌ Índice inválido: {idx + 1}")
            except ValueError:
                print("❌ Formato inválido. Usa números separados por comas.")
                
    def run(self) -> None:
        """Ejecuta el proceso principal de búsqueda y descarga de datasets."""
        print("=" * 60)
        print("  🔍 DATA GETTER - Buscador de Datasets  🔍")
        print("=" * 60)
        print("\nBienvenido al buscador de datasets!")
        print("Este programa buscará datasets en Kaggle, GitHub y UCI Repository.")
        print(f"📁 Directorio de descarga actual: {self.config.DATASETS_DIR}")
        
        while True:
            try:
                print("\n" + "="*50)
                print("📋 MENÚ PRINCIPAL")
                print("="*50)
                print("1. 🔍 Buscar datasets")
                print("2. 📁 Configurar directorio de descarga")
                print("3. ⚙️  Ver estado de configuración")
                print("4. 🚪 Salir")
                
                choice = input("\nElije una opción (1-4): ").strip()
                
                if choice == "1":
                    self._search_workflow()
                elif choice == "2":
                    self._configure_download_directory()
                elif choice == "3":
                    self.config.print_config_status()
                elif choice == "4":
                    break
                else:
                    print("❌ Opción inválida. Intenta de nuevo.")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Programa interrumpido por el usuario. ¡Hasta luego!")
                break
            except Exception as e:
                print(f"\n❌ Error inesperado: {str(e)}")
                print("Intenta de nuevo.")
                
        print("\n🎉 ¡Gracias por usar Data Getter!")
    
    def _search_workflow(self) -> None:
        """Ejecuta el flujo de búsqueda de datasets."""
        while True:
            try:
                # Solicitar término de búsqueda al usuario
                query = input("\n🔍 Ingresa un tema o palabra clave para buscar datasets: ").strip()
                
                if not query:
                    print("❌ Por favor ingresa un término de búsqueda válido.")
                    continue
                    
                # Buscar datasets
                results = self.search_datasets(query)
                
                # Mostrar resultados
                self.display_results(results)
                
                # Si hay resultados, ofrecer descarga
                total_results = sum(len(datasets) for datasets in results.values())
                if total_results > 0:
                    self.download_datasets(results)
                
                # Preguntar si desea hacer otra búsqueda
                another_search = input("\n🔄 ¿Deseas realizar otra búsqueda? (s/n): ").strip().lower()
                if another_search not in ['s', 'sí', 'si', 'y', 'yes']:
                    break
                    
            except KeyboardInterrupt:
                print("\n\n🔍 Volviendo al menú principal...")
                break
            except Exception as e:
                print(f"\n❌ Error en búsqueda: {str(e)}")
                print("Intenta de nuevo.")
    
    def _configure_download_directory(self) -> None:
        """Permite al usuario configurar el directorio de descarga."""
        print("\n" + "="*50)
        print("📁 CONFIGURACIÓN DE DIRECTORIO DE DESCARGA")
        print("="*50)
        print(f"📂 Directorio actual: {self.config.DATASETS_DIR}")
        
        print("\n💡 Opciones de directorio:")
        print("1. ~/Descargas/datasets")
        print("2. ~/Escritorio/datasets") 
        print("3. Personalizado")
        print("4. Volver al menú principal")
        
        choice = input("\nElije una opción (1-4): ").strip()
        
        if choice == "1":
            new_dir = "~/Descargas/datasets"
        elif choice == "2":
            new_dir = "~/Escritorio/datasets"
        elif choice == "3":
            new_dir = input("\n📁 Ingresa la ruta del directorio (ej: ~/mi_directorio/datasets): ").strip()
            if not new_dir:
                print("❌ Ruta inválida.")
                return
        elif choice == "4":
            return
        else:
            print("❌ Opción inválida.")
            return
        
        # Configurar el nuevo directorio
        if self.config.set_download_directory(new_dir):
            # Reinicializar el downloader con el nuevo directorio
            self.downloader = DatasetDownloader(self.config)
            print(f"🎉 Directorio configurado exitosamente!")
            print(f"📂 Los nuevos datasets se descargarán en: {self.config.DATASETS_DIR}")
        else:
            print("❌ No se pudo configurar el directorio. Usando el anterior.")


def main():
    """Función principal del programa."""
    try:
        data_getter = DataGetter()
        data_getter.run()
    except Exception as e:
        print(f"❌ Error crítico al inicializar el programa: {str(e)}")
        print("Verifica que todas las dependencias estén instaladas y la configuración sea correcta.")
        sys.exit(1)


if __name__ == "__main__":
    main()

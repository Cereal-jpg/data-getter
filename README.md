# 🔍📊 Data Getter v1.0

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub release](https://img.shields.io/badge/version-1.0.0-green.svg)](https://github.com/tu-usuario/data-getter/releases)

**Data Getter** es una herramienta completa de línea de comandos que te permite buscar y descargar datasets desde múltiples fuentes de datos de manera automatizada e inteligente.

## 🌟 Características Principales

- 🔍 **Búsqueda Multi-fuente**: Kaggle, GitHub y UCI Machine Learning Repository
- 📁 **Configuración Flexible**: Directorio de descarga personalizable
- 🎯 **Vista Detallada**: Información completa de datasets antes de descargar
- 🛡️ **Descarga Robusta**: Manejo de errores y métodos alternativos
- 📊 **Interfaz Intuitiva**: Menú interactivo con opciones claras
- 🔐 **Configuración Segura**: Variables de entorno para credenciales

## 🚀 Instalación Rápida

### Prerrequisitos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Conexión a Internet

### 1. Clonar el Repositorio
```bash
git clone https://github.com/tu-usuario/data-getter.git
cd data-getter
```

### 2. Crear Entorno Virtual
```bash
python -m venv .venv
source .venv/bin/activate  # En Linux/Mac
# o
.venv\\Scripts\\activate  # En Windows
```

### 3. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 4. Ejecutar
```bash
# Método recomendado
./run.sh

# O método manual
python main.py
```

## ⚙️ Configuración de APIs

### 🔑 Kaggle API (Recomendado)
1. Crear cuenta en [kaggle.com](https://kaggle.com)
2. Ir a Account → API → Create New Token
3. Descargar `kaggle.json` y colocarlo en `~/.kaggle/`

### 🔑 GitHub API (Opcional)
1. Ir a GitHub → Settings → Developer settings → Personal access tokens
2. Crear token con permisos de lectura pública
3. Configurar variable de entorno:
   ```bash
   export GITHUB_TOKEN="tu_token_aqui"
   ```

## 🎯 Uso

### Método Automático (Recomendado)
```bash
./run.sh
```

### Método Manual
```bash
# Activar entorno virtual
source .venv/bin/activate

# Configurar variables (opcional)
export KAGGLE_USERNAME="tu_usuario"
export KAGGLE_KEY="tu_api_key"
export GITHUB_TOKEN="tu_token"

# Ejecutar
python main.py
```

## 📋 Menú Principal

1. 🔍 **Buscar datasets** - Busca en todas las fuentes disponibles
2. 📁 **Configurar directorio** - Cambia dónde se descargan los archivos
3. ⚙️ **Ver configuración** - Estado detallado de APIs y configuración
4. 🚪 **Salir** - Termina el programa

## 🔍 Fuentes de Datos

| Fuente | Descripción | Autenticación |
|--------|-------------|---------------|
| **Kaggle** | Datasets curados y competiciones | API Token requerido |
| **GitHub** | Repositorios con datos públicos | Token opcional (recomendado) |
| **UCI** | Machine Learning Repository | Sin autenticación |

## 📁 Estructura del Proyecto

```
data-getter/
├── main.py                 # 🎯 Punto de entrada principal
├── config.py               # ⚙️ Configuración centralizada
├── requirements.txt        # 📦 Dependencias
├── run.sh                  # 🚀 Script de ejecución automático
├── activate.sh             # 🐍 Script de activación del entorno
├── sources/                # 🔍 Módulos de búsqueda
│   ├── kaggle_api.py       # 🏆 Integración con Kaggle
│   ├── github_api.py       # 🐙 Búsqueda en GitHub
│   └── uci_scraper.py      # 🎓 UCI ML Repository
├── utils/                  # 🛠️ Utilidades
│   ├── downloader.py       # ⬇️ Gestor de descargas
│   └── logger.py           # 📝 Logging en JSON
└── datasets/               # 📂 Datasets descargados (creado automáticamente)
```

## 🎨 Ejemplos de Uso

### Buscar Datasets de Música
```bash
# El programa te pedirá el término de búsqueda
Término: spotify
# Encuentra datasets de Spotify, música, análisis de audio, etc.
```

### Buscar Datasets de Películas
```bash
Término: netflix
# Encuentra datasets de Netflix, recomendaciones, análisis de contenido, etc.
```

### Configurar Directorio Personalizado
```bash
# Opción 2 del menú → Directorio personalizado
# Ejemplo: ~/mis_proyectos/datasets
```

## 📊 Información de Datasets

Para cada dataset encontrado, se muestra:

- 📄 **Título y descripción**
- 📊 **Tamaño del archivo**
- ⭐ **Popularidad** (stars en GitHub)
- 👤 **Autor/Propietario**
- 🔤 **Lenguaje de programación**
- 📅 **Fecha de actualización**
- 🔗 **URL de origen**

## 🛠️ Características Avanzadas

### Vista Detallada Completa
- Información exhaustiva de todos los datasets
- Filtrado por fuente
- Confirmación antes de descarga masiva

### Configuración Flexible
- Directorio de descarga configurable
- Variables de entorno para credenciales
- Configuración de límites y timeouts

### Descarga Inteligente
- Detección de duplicados
- Múltiples métodos de descarga
- Extracción automática de archivos

## 🔧 Solución de Problemas

### Kaggle API no funciona
```bash
# Verificar configuración
ls ~/.kaggle/kaggle.json
# Debe existir el archivo

# Verificar permisos
chmod 600 ~/.kaggle/kaggle.json
```

### GitHub API con límites
```bash
# Configurar token para mayor límite
export GITHUB_TOKEN="tu_token"
./run.sh
```

### Problemas de permisos
```bash
# Hacer ejecutables los scripts
chmod +x run.sh activate.sh
```

## 📈 Roadmap

- [ ] Integración con más fuentes (Hugging Face, OpenML)
- [ ] Interfaz web opcional
- [ ] Filtros avanzados de búsqueda
- [ ] Cache de resultados
- [ ] Análisis automático de datasets

## 🤝 Contribuir

1. Fork del proyecto
2. Crear branch para nueva característica (`git checkout -b feature/nueva-caracteristica`)
3. Commit de cambios (`git commit -am 'Agregar nueva característica'`)
4. Push al branch (`git push origin feature/nueva-caracteristica`)
5. Crear Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## 🙏 Agradecimientos

- [Kaggle](https://kaggle.com) por su excelente API de datasets
- [GitHub](https://github.com) por alojar millones de repositorios con datos
- [UCI ML Repository](https://archive.ics.uci.edu/ml/) por su histórica colección de datasets

## 📞 Soporte

- 🐛 **Issues**: [GitHub Issues](https://github.com/tu-usuario/data-getter/issues)
- 📧 **Email**: tu-email@ejemplo.com
- 📚 **Documentación**: Ver archivos en `/docs/`

---

**¡Hecho con ❤️ para la comunidad de Data Science!** 🚀📊✨

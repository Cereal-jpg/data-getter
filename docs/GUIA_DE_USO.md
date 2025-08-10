# Data Getter 🔍📊

**Data Getter** es una herramienta completa en Python que permite buscar y descargar datasets desde múltiples fuentes de datos (Kaggle, GitHub, UCI Repository).

## 🌟 Características

- **Búsqueda multi-fuente**: Busca en Kaggle, GitHub y UCI Machine Learning Repository
- **APIs configuradas**: Kaggle API y GitHub API ya están configurados y listos
- **Descarga automatizada**: Descarga datasets evitando duplicados
- **Registro completo**: Mantiene un log JSON con metadatos de todos los datasets
- **Filtrado inteligente**: Solo archivos de datos relevantes (.csv, .json, .parquet, etc.)
- **Manejo de errores robusto**: Continúa funcionando aunque falle una fuente
- **Scripts automáticos**: Herramientas para facilitar la ejecución

## 🚀 Uso del Programa

### ✨ Método Rápido (Recomendado)
```bash
cd /home/angel/Documentos/Data-Getter/project
./run.sh
```
Este script automático:
- ✅ Activa el entorno virtual correcto
- ✅ Configura las credenciales de Kaggle automáticamente  
- ✅ Ejecuta el programa con todas las APIs habilitadas

### 🔧 Método Manual
Si prefieres más control:

1. **Activar entorno virtual**:
   ```bash
   cd /home/angel/Documentos/Data-Getter/project
   source activate.sh
   ```

2. **Ejecutar el programa**:
   ```bash
   python main.py
   ```

3. **Desactivar entorno** (cuando termines):
   ```bash
   deactivate
   ```

### ⚡ Método Directo
```bash
cd /home/angel/Documentos/Data-Getter/project
/home/angel/Documentos/Data-Getter/.venv/bin/python main.py
```

## 📊 Estado de las APIs

- ✅ **Kaggle API**: Configurada y funcionando (requiere `~/.kaggle/kaggle.json`)
- ✅ **GitHub API**: Configurada con token personal (sin límites de rate)
- ✅ **UCI Repository**: Funcionando con datasets predefinidos

## 🎯 Ejemplos de Búsqueda

El programa puede buscar datasets sobre cualquier tema:

- `spotify` → Encuentra datasets de música de Spotify
- `netflix` → Encuentra datasets de películas y series
- `covid` → Encuentra datasets sobre COVID-19
- `sales` → Encuentra datasets de ventas
- `crypto` → Encuentra datasets de criptomonedas
- `housing` → Encuentra datasets inmobiliarios

## 📥 Opciones de Descarga

El programa ofrece 3 opciones al encontrar datasets:

1. **Descargar todos** → Descarga todos los datasets encontrados
2. **Seleccionar por fuente** → Eliges qué fuente (Kaggle, GitHub, UCI)
3. **Salir sin descargar** → Solo ver resultados sin descargar

## 📁 Estructura del Proyecto

```
project/
├── main.py                 # ⭐ Punto de entrada principal
├── run.sh                  # 🚀 Script de ejecución automático
├── activate.sh             # 🐍 Script de activación del entorno virtual
├── config.py               # ⚙️ Configuración y claves API
├── requirements.txt        # 📦 Dependencias del proyecto
├── sources/                # 🔍 Módulos para cada fuente de datos
│   ├── kaggle_api.py       # Kaggle API
│   ├── github_api.py       # GitHub API  
│   └── uci_scraper.py      # UCI Repository
├── utils/                  # 🛠️ Utilidades
│   ├── downloader.py       # Descarga de archivos
│   └── logger.py           # Logging en JSON
└── datasets/               # 📂 Datasets descargados
```

## 🔧 Solución de Problemas

### Problema: "Kaggle API no está disponible"
**Solución**: Usa el script automático `./run.sh` que configura todo automáticamente.

### Problema: "Permission denied" al ejecutar scripts
**Solución**: 
```bash
chmod +x run.sh activate.sh
```

### Problema: No encuentra datasets
**Solución**: 
- Prueba con términos más generales ("data", "dataset", "analysis")
- Algunos temas específicos pueden tener pocos datasets públicos

## 💡 Consejos de Uso

1. **Usa el script automático** `./run.sh` para evitar problemas de configuración
2. **Términos de búsqueda efectivos**: "music", "movie", "sales", "health", "finance"
3. **Los resultados varían** según la disponibilidad de datasets públicos
4. **GitHub encuentra repositorios** completos que pueden contener múltiples datasets
5. **Kaggle encuentra datasets** específicos y curados

## ✅ Verificación de Funcionamiento

Para verificar que todo funciona correctamente:

```bash
cd /home/angel/Documentos/Data-Getter/project
./run.sh
# Busca: "covid" o "music" (temas con muchos datasets disponibles)
```

Deberías ver:
- ✅ Kaggle API inicializada correctamente
- ✅ Resultados de Kaggle (datasets específicos)
- ✅ Resultados de GitHub (repositorios)
- ✅ Resultados de UCI (si aplica)

## 🎉 ¡Listo para Usar!

Tu **Data Getter** está completamente configurado y listo para encontrar datasets sobre cualquier tema que necesites. ¡Disfruta explorando datos! 🚀📊

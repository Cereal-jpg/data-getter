# Data Getter - Guía de Inicio Rápido

## 🚀 Inicio Rápido (5 minutos)

### 1. Instalación Express
```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar (opcional)
python setup.py
```

### 2. Uso Básico
```bash
# Ejecutar Data Getter
python main.py

# Ejemplos programáticos
python examples.py
```

### 3. Configuración Mínima (Opcional)
```bash
# Kaggle (para acceso completo)
export KAGGLE_USERNAME="tu_usuario"
export KAGGLE_KEY="tu_api_key"

# GitHub (para más requests)
export GITHUB_TOKEN="tu_token"
```

## 📋 Comandos Útiles

```bash
# Verificar instalación
python -c "from config import Config; Config.print_config_status()"

# Ver estadísticas
python -c "from utils.logger import DatasetLogger; DatasetLogger().print_statistics()"

# Exportar log
python -c "from utils.logger import DatasetLogger; DatasetLogger().export_to_csv()"
```

## 📁 Estructura Simple

```
project/
├── main.py          # 👈 EJECUTA ESTO
├── config.py        # Configuración
├── sources/         # Buscadores (Kaggle, GitHub, UCI)
├── utils/           # Descarga y logging
└── datasets/        # Aquí se guardan los datasets
```

## 🔧 Solución Rápida de Problemas

**Error de módulos:**
```bash
pip install -r requirements.txt
```

**Error de Kaggle:**
```bash
export KAGGLE_USERNAME="tu_usuario"
export KAGGLE_KEY="tu_api_key"
```

**Sin resultados:**
- Verifica conexión a Internet
- Prueba términos de búsqueda más específicos
- Algunos servicios pueden estar temporalmente no disponibles

## 💡 Consejos

- **Primera vez**: Ejecuta `python setup.py` para configuración guiada
- **Búsquedas**: Usa términos en inglés para mejores resultados  
- **Descarga**: Los datasets se guardan en `datasets/`
- **Log**: Revisa `datasets_log.json` para historial completo

## 🎯 Ejemplo de Uso

```bash
python main.py
# Ingresa: "climate data"
# Selecciona: Opción 1 (descargar todos)
# ¡Listo! Revisa la carpeta datasets/
```

---
**¿Problemas?** Revisa README.md para documentación completa.

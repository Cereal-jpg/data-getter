#!/bin/bash

# Script para ejecutar Data Getter con el entorno virtual correcto
# Uso: ./run.sh

# Colores para output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Iniciando Data Getter...${NC}"

# Directorio del proyecto
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="/home/angel/Documentos/Data-Getter/.venv"

# Verificar que el entorno virtual existe
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}❌ Entorno virtual no encontrado en: $VENV_DIR${NC}"
    echo "Por favor, ejecuta primero la instalación del proyecto."
    exit 1
fi

# Verificar que Python del entorno virtual existe
if [ ! -f "$VENV_DIR/bin/python" ]; then
    echo -e "${YELLOW}❌ Python no encontrado en el entorno virtual${NC}"
    exit 1
fi

# Cambiar al directorio del proyecto
cd "$PROJECT_DIR"

# Exportar variables de entorno de Kaggle si el archivo existe
if [ -f "$HOME/.kaggle/kaggle.json" ]; then
    echo -e "${GREEN}✅ Configurando credenciales de Kaggle...${NC}"
    export KAGGLE_USERNAME=$(python -c "import json; print(json.load(open('$HOME/.kaggle/kaggle.json'))['username'])")
    export KAGGLE_KEY=$(python -c "import json; print(json.load(open('$HOME/.kaggle/kaggle.json'))['key'])")
fi

# Ejecutar el programa con el Python del entorno virtual
echo -e "${GREEN}🔍 Ejecutando Data Getter...${NC}"
"$VENV_DIR/bin/python" main.py

echo -e "${GREEN}✅ Data Getter finalizado.${NC}"

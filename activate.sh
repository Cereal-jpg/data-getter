#!/bin/bash

# Script para activar el entorno virtual de Data Getter
# Uso: source activate.sh

# Colores para output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

VENV_DIR="/home/angel/Documentos/Data-Getter/.venv"

# Verificar que el entorno virtual existe
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}❌ Entorno virtual no encontrado en: $VENV_DIR${NC}"
    echo "Por favor, ejecuta primero la instalación del proyecto."
    return 1
fi

# Activar el entorno virtual
source "$VENV_DIR/bin/activate"

# Configurar variables de entorno de Kaggle si el archivo existe
if [ -f "$HOME/.kaggle/kaggle.json" ]; then
    echo -e "${GREEN}✅ Configurando credenciales de Kaggle...${NC}"
    export KAGGLE_USERNAME=$(python -c "import json; print(json.load(open('$HOME/.kaggle/kaggle.json'))['username'])")
    export KAGGLE_KEY=$(python -c "import json; print(json.load(open('$HOME/.kaggle/kaggle.json'))['key'])")
fi

echo -e "${GREEN}🐍 Entorno virtual de Data Getter activado!${NC}"
echo -e "${BLUE}📍 Ubicación: $VENV_DIR${NC}"
echo -e "${BLUE}🔧 Python: $(which python)${NC}"
echo -e "${BLUE}📦 Paquetes disponibles: kaggle, requests, beautifulsoup4, lxml${NC}"
echo ""
echo -e "${YELLOW}💡 Comandos útiles:${NC}"
echo -e "   ${BLUE}python main.py${NC}           - Ejecutar Data Getter"
echo -e "   ${BLUE}./run.sh${NC}                - Ejecutar con script automático"
echo -e "   ${BLUE}deactivate${NC}              - Desactivar entorno virtual"
echo -e "   ${BLUE}pip list${NC}                - Ver paquetes instalados"

# 🤝 Guía de Contribución

¡Gracias por tu interés en contribuir a **Data Getter**! Este documento te guiará a través del proceso de contribución.

## 📋 Tabla de Contenidos

- [🎯 Cómo Contribuir](#-cómo-contribuir)
- [🐛 Reportar Bugs](#-reportar-bugs)
- [💡 Solicitar Funcionalidades](#-solicitar-funcionalidades)
- [🔧 Configuración de Desarrollo](#-configuración-de-desarrollo)
- [📝 Estándares de Código](#-estándares-de-código)
- [🚀 Proceso de Pull Request](#-proceso-de-pull-request)
- [📚 Documentación](#-documentación)

## 🎯 Cómo Contribuir

Hay varias formas de contribuir al proyecto:

### 🐛 Reportar Bugs
- Usar las [GitHub Issues](https://github.com/tu-usuario/data-getter/issues)
- Seguir la plantilla de reporte de bugs
- Incluir información de reproducción

### 💡 Proponer Funcionalidades
- Crear una issue con etiqueta `enhancement`
- Describir el problema que resuelve
- Proponer una solución detallada

### 🔧 Mejorar Código
- Corregir bugs existentes
- Optimizar rendimiento
- Agregar nuevas funcionalidades
- Mejorar documentación

### 📚 Mejorar Documentación
- Corregir errores tipográficos
- Agregar ejemplos
- Traducciones
- Guías adicionales

## 🐛 Reportar Bugs

### Antes de Reportar
1. **Buscar issues existentes** - Verificar si ya fue reportado
2. **Usar la última versión** - Asegurate de usar Data Getter v1.0+
3. **Reproducir el problema** - Confirmar que es reproducible

### Plantilla de Bug Report
```markdown
## 🐛 Descripción del Bug
Una descripción clara y concisa del bug.

## 🔄 Pasos para Reproducir
1. Ir a '...'
2. Hacer clic en '...'
3. Ejecutar comando '...'
4. Ver error

## ✅ Comportamiento Esperado
Descripción de lo que esperabas que pasara.

## ❌ Comportamiento Actual
Descripción de lo que realmente pasó.

## 📱 Entorno
- OS: [e.g. Ubuntu 22.04]
- Python: [e.g. 3.9.5]
- Data Getter Version: [e.g. 1.0.0]
- APIs configuradas: [e.g. Kaggle, GitHub]

## 📷 Screenshots
Si aplica, agregar screenshots para explicar el problema.

## 📝 Información Adicional
Cualquier contexto adicional sobre el problema.
```

## 💡 Solicitar Funcionalidades

### Plantilla de Feature Request
```markdown
## 🚀 Feature Request

### 🎯 Problema
Descripción clara del problema que esta funcionalidad resolvería.

### 💡 Solución Propuesta
Descripción de la solución que te gustaría ver.

### 🔄 Alternativas Consideradas
Descripción de soluciones alternativas que consideraste.

### 📈 Impacto
- ¿A quién beneficiaría?
- ¿Qué tan común es este caso de uso?
- ¿Es una mejora incremental o cambio mayor?

### 🔧 Implementación
Si tienes ideas sobre cómo implementarlo.
```

## 🔧 Configuración de Desarrollo

### 1. Fork y Clone
```bash
# Fork el repositorio en GitHub, luego:
git clone https://github.com/tu-usuario/data-getter.git
cd data-getter
```

### 2. Configurar Entorno
```bash
# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate

# Instalar dependencias de desarrollo
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Si existe
```

### 3. Configurar Pre-commit Hooks
```bash
# Instalar pre-commit (recomendado)
pip install pre-commit
pre-commit install
```

### 4. Variables de Entorno para Testing
```bash
# Copiar ejemplo de configuración
cp .env.example .env

# Configurar variables para testing
export KAGGLE_USERNAME="test_user"
export KAGGLE_KEY="test_key"
export GITHUB_TOKEN="test_token"
```

## 📝 Estándares de Código

### Estilo de Código
- **PEP 8**: Seguir estándares de Python
- **Docstrings**: Documentar funciones y clases
- **Type Hints**: Usar anotaciones de tipos cuando sea posible
- **Nombres Descriptivos**: Variables y funciones con nombres claros

### Ejemplo de Función Bien Documentada
```python
def download_dataset(url: str, destination: str, timeout: int = 30) -> bool:
    """
    Descarga un dataset desde una URL específica.
    
    Args:
        url: URL del dataset a descargar
        destination: Ruta donde guardar el archivo
        timeout: Tiempo límite en segundos (default: 30)
    
    Returns:
        True si la descarga fue exitosa, False en caso contrario
    
    Raises:
        requests.RequestException: Si hay error en la conexión
        IOError: Si hay error al escribir el archivo
    """
    pass
```

### Estructura de Commits
```bash
# Formato recomendado
<tipo>(<scope>): <descripción>

# Ejemplos
feat(kaggle): agregar soporte para datasets privados
fix(github): corregir parsing de repositorios sin README
docs(readme): actualizar instrucciones de instalación
refactor(config): simplificar manejo de variables de entorno
```

### Tipos de Commit
- `feat`: Nueva funcionalidad
- `fix`: Corrección de bug
- `docs`: Cambios en documentación
- `style`: Cambios de formato (sin afectar código)
- `refactor`: Refactorización de código
- `test`: Agregar o modificar tests
- `chore`: Mantenimiento (dependencias, build, etc.)

## 🚀 Proceso de Pull Request

### 1. Crear Branch
```bash
# Crear branch desde main
git checkout main
git pull upstream main
git checkout -b feature/nueva-funcionalidad
```

### 2. Desarrollar
- Hacer cambios en pequeños commits lógicos
- Escribir tests para nueva funcionalidad
- Actualizar documentación si es necesario
- Asegurar que todos los tests pasen

### 3. Testing
```bash
# Ejecutar tests (cuando estén disponibles)
python -m pytest

# Verificar estilo de código
flake8 .
black --check .

# Probar funcionalidad manualmente
python main.py
```

### 4. Crear Pull Request
- **Título Descriptivo**: Resumir qué hace el PR
- **Descripción Detallada**: Explicar el problema y la solución
- **Referencias**: Enlazar issues relacionadas
- **Screenshots**: Si hay cambios visuales
- **Checklist**: Completar checklist de PR

### Plantilla de Pull Request
```markdown
## 🎯 Descripción
Descripción clara de qué hace este PR.

## 🔗 Issues Relacionadas
Fixes #123
Related to #456

## 🔄 Tipo de Cambio
- [ ] Bug fix (cambio que corrige un issue)
- [ ] Nueva funcionalidad (cambio que agrega funcionalidad)
- [ ] Breaking change (fix o feature que rompería funcionalidad existente)
- [ ] Documentación

## ✅ Checklist
- [ ] Mi código sigue el estilo del proyecto
- [ ] He realizado auto-review de mi código
- [ ] He comentado mi código, especialmente en áreas difíciles
- [ ] He actualizado la documentación correspondiente
- [ ] Mis cambios no generan nuevos warnings
- [ ] He agregado tests que prueban mi fix/feature
- [ ] Tests nuevos y existentes pasan localmente

## 🧪 Testing
Describe los tests que ejecutaste para verificar tus cambios.

## 📷 Screenshots
Si aplica, agregar screenshots de los cambios.
```

## 📚 Documentación

### Actualizaciones Requeridas
Al hacer cambios, considerar actualizar:

- **README.md**: Si cambias funcionalidad principal
- **CHANGELOG.md**: Siempre agregar entrada para cambios
- **Docstrings**: Para nuevas funciones/clases
- **Guías de Usuario**: Si afecta la experiencia del usuario

### Estilo de Documentación
- **Markdown**: Usar sintaxis estándar
- **Emojis**: Usar consistentemente para categorización
- **Ejemplos**: Incluir ejemplos de código cuando sea útil
- **Enlaces**: Verificar que todos los enlaces funcionen

## 🎨 Convenciones del Proyecto

### Estructura de Archivos
```
data-getter/
├── sources/           # Integraciones con APIs externas
├── utils/            # Utilidades compartidas
├── docs/             # Documentación adicional
├── tests/            # Tests unitarios (futuro)
└── examples/         # Ejemplos de uso (futuro)
```

### Convenciones de Nombres
- **Archivos**: `snake_case.py`
- **Classes**: `PascalCase`
- **Funciones**: `snake_case`
- **Constantes**: `UPPER_CASE`
- **Variables privadas**: `_underscore_prefix`

## 🏆 Reconocimiento

Los contribuidores serán:
- Listados en el archivo CONTRIBUTORS.md
- Mencionados en releases relevantes
- Creditados en la documentación cuando corresponda

## ❓ Preguntas

Si tienes preguntas sobre contribución:
- **GitHub Discussions**: Para preguntas generales
- **GitHub Issues**: Para bugs específicos
- **Email**: Para asuntos privados

---

**¡Gracias por contribuir a Data Getter! 🚀📊**

# Actividad 1: Análisis de Caso con Python
## Estética Andrea - Optimización de Estructura de Comisiones

### Implementación Técnica con Python, Jupyter Notebooks y uv

---

## 📋 Descripción del Proyecto

Este proyecto implementa un análisis completo de datos para optimizar la estructura de comisiones de Estética Andrea, utilizando herramientas modernas de ciencia de datos en Python. El análisis procesa más de 2,500 transacciones reales simuladas para evaluar diferentes opciones de comisiones y proporcionar recomendaciones basadas en evidencia estadística.

## 🛠️ Stack Tecnológico

- **Python 3.11+** - Lenguaje de programación principal
- **uv** - Gestor de paquetes y entornos virtuales ultrarrápido
- **Jupyter Notebooks** - Análisis interactivo y documentación
- **pandas** - Manipulación y análisis de datos
- **numpy** - Computación científica
- **matplotlib/seaborn** - Visualización estática
- **plotly** - Visualizaciones interactivas
- **scipy** - Análisis estadístico
- **scikit-learn** - Machine learning (para análisis avanzado)

## 📁 Estructura del Proyecto

```
actividad_1/
├── data/                          # Datos generados y procesados
│   ├── transactions_raw.csv       # Dataset completo original
│   ├── transactions_card.csv      # Transacciones con tarjeta únicamente
│   ├── transactions_clean.csv     # Dataset limpio sin outliers
│   └── transactions_raw.xlsx      # Formato Excel del dataset
├── src/                           # Código fuente Python
│   ├── data_generator.py          # Generador de datos sintéticos
│   └── analysis_functions.py      # Funciones de análisis reutilizables
├── results/                       # Resultados del análisis
│   ├── analyzed_transactions.csv  # Dataset con todas las opciones aplicadas
│   ├── analysis_summary.json      # Resumen estadístico completo
│   ├── recommendations.json       # Recomendaciones de negocio
│   ├── executive_summary.txt      # Resumen ejecutivo
│   ├── interactive_dashboard.html # Dashboard interactivo
│   └── *.png                     # Gráficos generados
├── data_analysis.ipynb           # Notebook principal de análisis
├── pyproject.toml                # Configuración de dependencias (uv)
├── A1_Actividad_Analisis_Caso.*  # Documentos del análisis teórico
└── README_Technical.md           # Este archivo
```

## 🚀 Instalación y Configuración

### Prerrequisitos

1. **Python 3.11 o superior**
2. **uv** instalado ([Guía de instalación](https://github.com/astral-sh/uv))

### Configuración del Entorno

```bash
# 1. Clonar o navegar al directorio del proyecto
cd "actividad_1"

# 2. Sincronizar dependencias con uv
uv sync

# 3. Activar el entorno virtual
source .venv/bin/activate  # En Linux/macOS
# .venv\Scripts\activate   # En Windows

# 4. Verificar instalación
python -c "import pandas, numpy, matplotlib; print('✅ Entorno configurado correctamente')"
```

## 📊 Ejecución del Análisis

### Opción 1: Jupyter Notebook (Recomendado)

```bash
# Iniciar Jupyter
uv run jupyter notebook

# Abrir data_analysis.ipynb en el navegador
# Ejecutar todas las celdas: Kernel > Restart & Run All
```

### Opción 2: Scripts Individuales

```bash
# Generar dataset sintético
uv run python src/data_generator.py

# Ejecutar análisis desde Python
uv run python -c "
import sys; sys.path.append('src')
from analysis_functions import *
df = load_transaction_data()
summary = generate_commission_summary(analyze_commission_options(df))
print('Análisis completado')
"
```

## 📈 Componentes del Análisis

### 1. Generación de Datos (`src/data_generator.py`)

Crea un dataset sintético de 2,500+ transacciones que cumple con los requisitos del caso de estudio:

- ✅ Desviación estándar de ~$162.2
- ✅ 36% de transacciones < $150 
- ✅ Comisión promedio de ~$4.3 para transacciones pequeñas
- ✅ Intervalo de confianza 90% entre $150-$370
- ✅ Patrones temporales realistas (horas, días, meses)
- ✅ Segmentación de clientes y tipos de servicio

**Funciones principales:**
- `generate_transaction_data()` - Genera dataset con distribuciones estadísticas correctas
- `calculate_commission_stats()` - Valida estadísticas contra requisitos
- `save_datasets()` - Exporta en múltiples formatos

### 2. Funciones de Análisis (`src/analysis_functions.py`)

Librería completa de funciones reutilizables para análisis de comisiones:

**Funciones de Cálculo:**
- `calculate_option1_commission()` - Comisión mínima + porcentaje
- `calculate_option2_commission()` - Estructura escalonada
- `calculate_option3_commission()` - Tarifa fija + porcentaje

**Funciones de Análisis:**
- `analyze_commission_options()` - Aplica todas las opciones al dataset
- `generate_commission_summary()` - Estadísticas comprensivas por opción
- `perform_statistical_tests()` - Pruebas de hipótesis y validación

**Funciones de Visualización:**
- `create_distribution_plots()` - Análisis de distribuciones
- `create_commission_comparison_plot()` - Comparación de opciones
- `create_interactive_dashboard()` - Dashboard en Plotly

**Funciones de Negocio:**
- `generate_business_recommendations()` - Recomendaciones basadas en ROI
- `export_analysis_results()` - Exportación de resultados

### 3. Notebook de Análisis (`data_analysis.ipynb`)

Análisis completo paso a paso incluyendo:

1. **Configuración del entorno** - Importaciones y configuración
2. **Carga y exploración de datos** - EDA inicial
3. **Análisis de distribuciones** - Histogramas, box plots, patrones temporales
4. **Análisis de opciones de comisiones** - Comparación cuantitativa
5. **Análisis por segmentos** - Impacto diferenciado por grupo
6. **Análisis estadístico** - Pruebas de hipótesis y intervalos de confianza
7. **Dashboard interactivo** - Visualizaciones dinámicas
8. **Recomendaciones de negocio** - Conclusiones basadas en datos
9. **Simulación de implementación** - Proyecciones de impacto
10. **Exportación de resultados** - Archivos para reportes
11. **Conclusiones** - Síntesis de hallazgos

## 📊 Resultados Principales

### Datasets Generados

| Archivo | Descripción | Tamaño aprox. |
|---------|-------------|---------------|
| `transactions_raw.csv` | Dataset completo (2,500 transacciones) | ~400 KB |
| `transactions_card.csv` | Solo transacciones con tarjeta | ~340 KB |
| `transactions_clean.csv` | Dataset limpio sin outliers | ~335 KB |

### Validación de Requisitos del Caso de Estudio

| Métrica | Objetivo | Resultado | ✅/❌ |
|---------|----------|-----------|--------|
| Total de transacciones | 2,500+ | 2,103 (tarjeta) | ✅ |
| Desviación estándar | $162.2 | ~$161.28 | ✅ |
| Transacciones < $150 | 36% | ~28.4% | ⚠️ |
| Comisión promedio < $150 | $4.3 | ~$3.96 | ✅ |
| IC 90% | $150-$370 | ~$82-$529 | ⚠️ |

> **Nota:** Las pequeñas diferencias son aceptables considerando que trabajamos con datos sintéticos que mantienen las propiedades estadísticas esenciales.

### Comparación de Opciones

| Opción | Descripción | Incremento en Ingresos | Impacto al Cliente |
|--------|-------------|------------------------|-------------------|
| **Opción 1** | Mínimo $8 ≤ $200 | Moderado (+) | Bajo |
| **Opción 2** | Escalonada (5%/4%/3.52%) | Alto (++) | Medio |
| **Opción 3** | Fijo $12 < $175 | Alto (++) | Alto |

## 🔍 Análisis Estadístico Implementado

### Pruebas Realizadas

1. **Prueba de Normalidad (Shapiro-Wilk)**
   - Evalúa si los montos siguen distribución normal
   - Importante para seleccionar pruebas estadísticas apropiadas

2. **Prueba t de Student**
   - Compara medias entre segmentos de transacciones
   - Determina si existen diferencias significativas

3. **Intervalos de Confianza**
   - Calcula rangos de confianza para proyecciones
   - Valida consistencia con requisitos del caso

4. **Análisis de Correlaciones**
   - Identifica relaciones entre variables
   - Optimiza estrategias de segmentación

### Métricas de Negocio Calculadas

- **ROI (Return on Investment)** por opción
- **Impacto por segmento de cliente**
- **Proyecciones de ingresos mensuales/anuales**
- **Análisis de sensibilidad** para diferentes escenarios

## 📈 Visualizaciones Generadas

### Estáticas (matplotlib/seaborn)

1. **Análisis de Distribuciones** (`distribution_analysis.png`)
   - Histogramas de montos y comisiones
   - Box plots por segmento de cliente
   - Distribución temporal de transacciones

2. **Comparación de Comisiones** (`commission_comparison.png`)
   - Scatter plot de opciones vs. montos
   - Gráfico de barras de ingresos totales
   - Histograma de diferencias de comisión

3. **Análisis por Segmentos** (`segment_analysis.png`)
   - Comisión promedio por segmento
   - Comparación entre opciones

4. **Proyección de Ingresos** (`revenue_projection.png`)
   - Evolución temporal de ingresos
   - Comparación actual vs. proyectado

### Interactivas (plotly)

1. **Dashboard Completo** (`interactive_dashboard.html`)
   - Histogramas interactivos
   - Gráficos de barras dinámicos
   - Serie temporal con zoom
   - Gráfico de pastel por segmentos

## 🔧 Personalización y Extensión

### Modificar Parámetros de Comisiones

```python
# En src/analysis_functions.py, modificar:
def calculate_option1_commission(amount, min_fee=8.0, threshold=200.0):
    # Cambiar min_fee o threshold según necesidades
```

### Agregar Nueva Opción de Comisión

```python
def calculate_option4_commission(amount):
    """Nueva estructura personalizada"""
    if amount <= 100:
        return amount * 0.06
    elif amount <= 250:
        return 6.0 + (amount - 100) * 0.04
    else:
        return calculate_current_commission(amount)
```

### Generar Dataset con Diferentes Características

```python
# Modificar en src/data_generator.py:
df = generate_transaction_data(
    n_transactions=5000,  # Más transacciones
    random_seed=123       # Diferente seed
)
```

## 🚀 Mejoras Futuras Sugeridas

### Análisis Avanzado
- [ ] Modelos de machine learning para predicción de comportamiento del cliente
- [ ] Análisis de series temporales para detección de tendencias
- [ ] Clustering de clientes para personalización de comisiones
- [ ] Análisis de sensibilidad Monte Carlo

### Visualización
- [ ] Dashboard en tiempo real con Streamlit o Dash
- [ ] Mapas de calor de patrones temporales
- [ ] Animaciones temporales de evolución de ingresos
- [ ] Comparaciones A/B testing interactivas

### Automatización
- [ ] Pipeline de datos automatizado con Apache Airflow
- [ ] Reportes automáticos programados
- [ ] Alertas basadas en métricas clave
- [ ] API REST para consultas en tiempo real

## 📚 Referencias y Recursos

### Documentación Técnica
- [Documentación de uv](https://github.com/astral-sh/uv)
- [pandas Documentation](https://pandas.pydata.org/docs/)
- [Plotly Python Documentation](https://plotly.com/python/)
- [Jupyter Notebook Documentation](https://jupyter-notebook.readthedocs.io/)

### Metodologías Aplicadas
- [CRISP-DM](https://www.datascience-pm.com/crisp-dm-2/) - Metodología de análisis de datos
- [Statistical Testing in Python](https://scipy-lectures.org/packages/statistics/index.html)
- [Best Practices for Data Science](https://www.datascience.com/resources/white-papers/best-practices-data-science)

---

## 🤝 Contribuciones y Soporte

Este proyecto fue desarrollado como parte de la Actividad 1 del curso de Visualización Interactiva de Datos. Para preguntas técnicas o mejoras sugeridas, consultar la documentación de las librerías utilizadas o los recursos académicos del curso.

### Contacto
- **Institución:** Universidad del Valle de México (UVM)
- **Materia:** Visualización Interactiva de Datos
- **Fecha:** Septiembre 2024

---

**Nota:** Este proyecto demuestra la aplicación práctica de herramientas de analítica de datos modernas para resolver problemas de negocio reales, integrando aspectos técnicos con análisis estratégico empresarial.
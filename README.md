# 📊 Crypto Reports Generator & Web Viewer

Este proyecto es un sistema completo para generar, indexar y visualizar informes automáticos de criptomonedas. Combina un backend de análisis en Python con un frontend moderno en React.

## 🚀 Características

- **Generación Automática**: Scripts en Python que analizan el mercado y crean informes detallados.
- **Visor Web**: Aplicación React con diseño "Glassmorphism" y modo oscuro para visualizar los informes.
- **Indexación Inteligente**: El sistema detecta automáticamente nuevos informes y actualiza la web.
- **Navegación Fluida**: Muestra siempre el último informe destacado y un historial accesible.

## 📂 Estructura del Proyecto

- `reports/`: Carpeta donde se almacenan los informes generados (Formatos `.jsx` y `.md`).
- `web/`: Aplicación React (Vite) que sirve como visor de los informes.
- `web/src/reports/`: Copia de los informes indexados listos para ser consumidos por la web.
- `rebuild_reports_index.py`: Script clave que sincroniza los informes de `reports/` con la web.

## 🛠️ Instalación

### Requisitos Previos
- Python 3.8+
- Node.js 16+

### 1. Configurar Backend
Instala las dependencias de Python (asegúrate de tener un entorno virtual activo):
```bash
pip install -r requirements.txt
```

### 2. Configurar Frontend
Instala las dependencias del visor web:
```bash
cd web
npm install
```

## 📖 Uso

### 1. Generar/Actualizar Índice
Cada vez que generes un nuevo informe en la carpeta `reports/`, debes ejecutar el script de reconstrucción para que aparezca en la web:

```bash
python rebuild_reports_index.py
```
*Este script copiará los archivos `.jsx` a `web/src/reports` y actualizará el archivo `reports-index.json`.*

### 2. Iniciar la Web
Para ver los informes en tu navegador localmente:

```bash
cd web
npm run dev
```
La aplicación estará disponible en `http://localhost:5173`.

### 3. Despliegue (Opcional)
Para generar una versión estática lista para subir a GitHub Pages, Vercel o Netlify:

```bash
cd web
npm run build
```
Esto generará la carpeta `dist/` con la web compilada.

## 🐍 Descripción de Scripts

Aquí tienes un resumen de los archivos clave del proyecto:

- **`informe.py`**: El núcleo del análisis. Conecta con CoinGecko, Santiment y Coinglass para obtener datos, calcula indicadores técnicos (RSI, ROC, ATR) y métricas on-chain (MVRV). Genera el "estado" de cada criptomoneda.
- **`report_builder.py`**: Utiliza `informe.py` para generar los informes finales en Markdown (`.md`), React Component (`.jsx`) y JSON. Es el script principal que debes ejecutar para crear un nuevo informe diario.
- **`rebuild_reports_index.py`**: Escanea la carpeta `reports/` y sincroniza los archivos con la aplicación web. Copia los `.jsx` necesarios y actualiza el índice `reports-index.json`.
- **`create_index_from_latest.py`**: Script de utilidad para regenerar índices basados en el último informe disponible.
- **`update_index_to_jsx.py`**: Script de migración (legacy) para actualizar índices antiguos al formato JSX.

### 🐛 Scripts de Debugging
Estos scripts son útiles para probar las conexiones a las APIs y validar datos sin generar un informe completo:

- **`debug_funding.py`**: Comprueba la obtención de tasas de financiación (Funding Rate) desde Coinglass/Binance.
- **`debug_santiment*.py`**: Conjunto de scripts (`_metrics`, `_probe`, `_schema`, etc.) para diagnosticar problemas con la API de Santiment, probar queries GraphQL y verificar la disponibilidad de métricas.
- **`debug_signals.py`**: Permite probar la lógica de señales de compra/venta de forma aislada.


## 🎨 Personalización
- **Diseño**: Los estilos principales están en `web/src/index.css` (Tailwind CSS).
- **Componentes**: `ReportsIndex.jsx` y `ReportViewer.jsx` controlan la visualización del listado y los informes individuales.


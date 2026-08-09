# SuperMarket Plus | Dashboard BI en Streamlit

![SuperMarket Plus BI](assets/supermarket-plus-bi.png)

Dashboard ejecutivo para analizar ventas, rentabilidad, promociones, canales, proveedores y comportamiento comercial de **SuperMarket Plus**, un market reconocido que abastece cafeterías, hogares y tiendas urbanas en ciudades principales.

El caso se centra en un hito crítico: el **Café Premium 500g**, producto estrella de la línea de cafetería, mantiene su marca comercial frente al cliente, pero desde julio de 2025 cambia de proveedor local a abastecimiento importado. La data refleja el impacto del cambio mediante caída de unidades, presión en margen y mayor uso de promociones.

## Alcance Del Dataset

- Periodo: enero 2023 a julio 2026.
- Registros: 13.080 transacciones.
- Portafolio: 7 productos en 4 categorías.
- Cobertura: 4 ciudades, 8 tiendas y 4 canales.
- Segmentos: Regular, Premium y Mayorista.
- Hito analítico: cambio de proveedor del Café Premium 500g desde julio 2025.

## Funcionalidades

- Carga obligatoria del Excel mediante `file_uploader`.
- Segmentadores por fecha, periodo, producto, categoría, marca, proveedor, origen, ubicación, canal, segmento y promoción.
- KPIs ejecutivos de ventas, utilidad, margen ponderado, unidades, venta promedio y registros.
- Comparativo mensual por año con barras agrupadas.
- Treemap de composición por categoría y producto.
- Ranking configurable de productos por ventas, utilidad, unidades o margen.
- Análisis de rentabilidad, descuentos y promociones.
- Evaluación específica del cambio de proveedor del Café Premium 500g.
- Animación mensual del portafolio con `animation_frame`.
- Ficha técnica, diccionario y exportación de datos filtrados en CSV/Excel.

## Arquitectura

```text
supermarket-plus-bi/
├── app.py
├── requirements.txt
├── README.md
├── assets/
│   └── supermarket-plus-bi.png
├── data/
│   └── dataset_ventas_supermarket_plus_2023_jul_2026.xlsx
└── docs/
    ├── caso_supermarket_plus_sales.docx
    ├── caso_supermarket_plus_sales.pdf
    ├── supermarket_plus_sales_dataset.docx
    └── supermarket_plus_sales_dataset.pdf
```

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución

```bash
streamlit run app.py
```

La aplicación inicia sin datos precargados. Para usar el dashboard, cargue el archivo `data/dataset_ventas_supermarket_plus_2023_jul_2026.xlsx` desde el panel lateral en **Fuente de datos**.

## Lectura Ejecutiva

El dashboard permite responder preguntas de negocio como:

- ¿Cómo evolucionan ventas, utilidad y margen entre 2023 y julio 2026?
- ¿Qué categorías y productos sostienen el portafolio?
- ¿Qué ciudades, canales y segmentos explican mejor el desempeño comercial?
- ¿Las promociones aumentan volumen a costa del margen?
- ¿Qué tan severo fue el impacto del cambio de proveedor del Café Premium?
- ¿Cómo se mueve cada producto mes a mes en ventas, margen y unidades?

## Tecnologías

- Streamlit
- pandas
- NumPy
- Plotly
- openpyxl
- xlsxwriter

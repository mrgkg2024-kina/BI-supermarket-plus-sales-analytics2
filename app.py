from __future__ import annotations

import importlib.util
from io import BytesIO

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# -----------------------------------------------------------------------------
# Configuración general
# -----------------------------------------------------------------------------
APP_TITLE = "SuperMarket Plus | Inteligencia de Negocios"

COLORS = {
    "navy": "#071A33",
    "blue": "#0B5ED7",
    "cyan": "#18A0AE",
    "teal": "#138A72",
    "orange": "#D97706",
    "red": "#C2413B",
    "gray": "#64748B",
    "light": "#F4F7FB",
    "border": "#DCE3EC",
    "white": "#FFFFFF",
}

DISCRETE_SEQUENCE = [
    COLORS["blue"],
    COLORS["cyan"],
    COLORS["teal"],
    COLORS["orange"],
    COLORS["red"],
    "#7C3AED",
    "#475569",
    "#0891B2",
]

MONTH_ORDER = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_LABELS = {
    "Monday": "Lunes",
    "Tuesday": "Martes",
    "Wednesday": "Miércoles",
    "Thursday": "Jueves",
    "Friday": "Viernes",
    "Saturday": "Sábado",
    "Sunday": "Domingo",
}

REQUIRED_COLUMNS = {
    "Fecha", "Año", "Trimestre", "Mes", "NombreMes", "DiaSemana",
    "Producto", "Marca", "CambioMarca", "Categoria", "Segmento",
    "Ciudad", "Provincia", "Region", "Tienda", "Canal", "Unidades",
    "PrecioUnitario", "DescuentoPct", "Venta", "CostoTotal", "Utilidad",
    "MargenPct", "Promocion",
}

DATA_DICTIONARY = [
    ("Fecha", "Fecha de la transacción."),
    ("Año", "Año calendario."),
    ("Trimestre", "Trimestre calendario."),
    ("Mes", "Número de mes."),
    ("NombreMes", "Nombre del mes en español."),
    ("Semana", "Semana del año."),
    ("Dia", "Día del mes."),
    ("DiaSemana", "Día de la semana en inglés."),
    ("FinSemana", "Indica si la transacción ocurrió sábado o domingo."),
    ("CodProducto", "Código del producto."),
    ("Producto", "Nombre comercial del producto."),
    ("Marca", "Marca vigente en la transacción."),
    ("CambioMarca", "Estado del hito comercial del café: Antes, Después o N/A."),
    ("Categoria", "Categoría comercial principal."),
    ("Subcategoria", "Subcategoría del producto."),
    ("Presentacion", "Formato de presentación."),
    ("Peso_g", "Peso o contenido equivalente en gramos."),
    ("ClienteID", "Identificador ficticio del cliente."),
    ("Edad", "Edad del cliente."),
    ("Genero", "Género registrado: M o F."),
    ("Segmento", "Segmento comercial del cliente."),
    ("Ciudad", "Ciudad de la transacción."),
    ("Provincia", "Provincia asociada a la ciudad."),
    ("Region", "Región geográfica."),
    ("Tienda", "Sucursal donde se registró la venta."),
    ("Canal", "Canal de venta: Supermercado, Express, Online o Cafeterías."),
    ("Unidades", "Cantidad de unidades vendidas."),
    ("PrecioUnitario", "Precio unitario antes de descuento."),
    ("DescuentoPct", "Porcentaje de descuento aplicado."),
    ("CostoUnitario", "Costo unitario estimado."),
    ("Venta", "Ingreso neto de la transacción."),
    ("CostoTotal", "Costo total de las unidades vendidas."),
    ("Utilidad", "Venta menos costo total."),
    ("MargenPct", "Utilidad dividida para la venta."),
    ("Promocion", "Indica si la transacción tuvo promoción."),
    ("Proveedor", "Proveedor o distribuidor asociado al producto."),
    ("OrigenProducto", "Origen comercial del producto: Ecuador o Importado."),
]

PLOT_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
}

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)


# -----------------------------------------------------------------------------
# Estilos
# -----------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
        :root {{
            --navy: {COLORS['navy']};
            --blue: {COLORS['blue']};
            --light: {COLORS['light']};
            --border: {COLORS['border']};
            --gray: {COLORS['gray']};
        }}

        .stApp {{
            background: linear-gradient(180deg, #F7F9FC 0%, #FFFFFF 34%);
        }}

        [data-testid="stSidebar"] {{
            background-color: #F8FAFD;
            border-right: 1px solid var(--border);
        }}

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {{
            color: var(--navy);
        }}

        .main-header {{
            background: linear-gradient(115deg, #071A33 0%, #0B355F 70%, #0B5ED7 135%);
            border-radius: 16px;
            padding: 24px 28px;
            margin-bottom: 18px;
            box-shadow: 0 12px 30px rgba(7, 26, 51, 0.14);
        }}

        .main-header h1 {{
            color: #FFFFFF;
            font-size: 2rem;
            font-weight: 750;
            margin: 0 0 4px 0;
            letter-spacing: -0.02em;
        }}

        .main-header p {{
            color: #D8E5F3;
            font-size: 0.98rem;
            margin: 0;
        }}

        .section-title {{
            color: var(--navy);
            font-size: 1.25rem;
            font-weight: 720;
            margin-top: 0.25rem;
            margin-bottom: 0.15rem;
        }}

        .section-subtitle {{
            color: var(--gray);
            font-size: 0.9rem;
            margin-bottom: 0.9rem;
        }}

        [data-testid="stMetric"] {{
            min-height: 118px;
            background: linear-gradient(145deg, #FFFFFF 0%, #F8FBFF 100%);
            border: 1px solid var(--border);
            border-top: 3px solid var(--blue);
            border-radius: 14px;
            padding: 13px 16px 12px;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.055);
            display: flex;
            flex-direction: column;
            justify-content: center;
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }}

        [data-testid="stMetric"]:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 24px rgba(15, 23, 42, 0.085);
        }}

        [data-testid="stMetricLabel"] {{
            color: #536273;
            font-size: 0.82rem;
            font-weight: 650;
            line-height: 1.2;
        }}

        [data-testid="stMetricValue"] {{
            color: var(--navy);
            font-size: 1.55rem;
            font-weight: 780;
            line-height: 1.18;
            letter-spacing: -0.02em;
        }}

        [data-testid="stMetricDelta"] {{
            font-size: 0.78rem;
            font-weight: 650;
        }}

        .kpi-row-gap {{
            height: 0.55rem;
        }}

        div[data-baseweb="tab-list"] {{
            gap: 6px;
        }}

        button[data-baseweb="tab"] {{
            background-color: #EEF3F8;
            border-radius: 9px 9px 0 0;
            padding: 9px 14px;
            color: #334155;
            font-weight: 600;
        }}

        button[data-baseweb="tab"][aria-selected="true"] {{
            background-color: #FFFFFF;
            color: var(--blue);
            border-top: 2px solid var(--blue);
        }}

        .filter-caption {{
            color: #64748B;
            font-size: 0.78rem;
            margin-top: -0.4rem;
            margin-bottom: 0.6rem;
        }}

        .insight-box {{
            background-color: #FFFFFF;
            border: 1px solid var(--border);
            border-left: 4px solid var(--blue);
            border-radius: 10px;
            padding: 12px 14px;
            color: #334155;
            font-size: 0.92rem;
            margin: 8px 0 14px 0;
        }}

        .small-note {{
            color: #64748B;
            font-size: 0.80rem;
        }}

        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        header {{background: transparent;}}
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Utilidades de datos
# -----------------------------------------------------------------------------
def _clean_text(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip()


@st.cache_data(show_spinner=False)
def load_data_from_bytes(file_bytes: bytes) -> pd.DataFrame:
    return pd.read_excel(BytesIO(file_bytes))


def prepare_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    df = raw_df.copy()
    df.columns = [str(col).strip() for col in df.columns]

    missing = sorted(REQUIRED_COLUMNS.difference(df.columns))
    if missing:
        st.error(
            "El archivo no contiene todas las columnas requeridas. "
            f"Columnas faltantes: {', '.join(missing)}"
        )
        st.stop()

    # Conversión robusta de fechas, incluyendo seriales numéricos de Excel.
    if pd.api.types.is_numeric_dtype(df["Fecha"]):
        df["Fecha"] = pd.to_datetime(
            df["Fecha"], unit="D", origin="1899-12-30", errors="coerce"
        )
    else:
        df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce", dayfirst=True)

    numeric_cols = [
        "Año", "Trimestre", "Mes", "Semana", "Dia", "Peso_g", "Edad",
        "Unidades", "PrecioUnitario", "DescuentoPct", "CostoUnitario",
        "Venta", "CostoTotal", "Utilidad", "MargenPct",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    text_cols = [
        "NombreMes", "DiaSemana", "FinSemana", "CodProducto", "Producto",
        "Marca", "CambioMarca", "Categoria", "Subcategoria", "Presentacion",
        "ClienteID", "Genero", "Segmento", "Ciudad", "Provincia", "Region",
        "Tienda", "Canal", "Promocion", "Proveedor", "OrigenProducto",
    ]
    for col in text_cols:
        if col in df.columns:
            df[col] = _clean_text(df[col])

    df = df.dropna(subset=["Fecha", "Venta", "Utilidad", "Unidades"]).copy()
    df["Año"] = df["Año"].fillna(df["Fecha"].dt.year).astype(int)
    df["Mes"] = df["Mes"].fillna(df["Fecha"].dt.month).astype(int)
    df["Periodo"] = df["Fecha"].dt.to_period("M").dt.to_timestamp()
    df["MargenCalculado"] = np.where(df["Venta"] != 0, df["Utilidad"] / df["Venta"], 0.0)
    df["DescuentoPct"] = df["DescuentoPct"].fillna(0.0)
    df["CambioMarca"] = df["CambioMarca"].fillna("N/A").replace(
        {"": "N/A", "NA": "N/A", "NaN": "N/A", "nan": "N/A", "<NA>": "N/A"}
    )
    df["Promocion"] = df["Promocion"].replace({"Si": "Sí", "SI": "Sí", "No": "No"})

    if "NombreMes" not in df.columns or df["NombreMes"].isna().all():
        df["NombreMes"] = df["Mes"].map(dict(enumerate(MONTH_ORDER, start=1)))

    df["NombreMes"] = pd.Categorical(df["NombreMes"], categories=MONTH_ORDER, ordered=True)
    df["DiaSemanaES"] = df["DiaSemana"].map(DAY_LABELS).fillna(df["DiaSemana"])
    df["OrdenDia"] = df["DiaSemana"].map({day: idx for idx, day in enumerate(DAY_ORDER)})

    return df.sort_values("Fecha").reset_index(drop=True)


def sorted_options(df: pd.DataFrame, column: str) -> list[str]:
    values = df[column].dropna().astype(str).unique().tolist()
    return sorted(values)


def apply_filters(
    df: pd.DataFrame,
    date_range: tuple,
    filters: dict[str, list[str]],
) -> pd.DataFrame:
    filtered = df.copy()
    if len(date_range) == 2:
        start_date = pd.Timestamp(date_range[0])
        end_date = pd.Timestamp(date_range[1])
        filtered = filtered[filtered["Fecha"].between(start_date, end_date)]

    for column, selected in filters.items():
        if selected:
            filtered = filtered[filtered[column].astype(str).isin(selected)]
        else:
            return filtered.iloc[0:0]
    return filtered.copy()


def currency(value: float, decimals: int = 0) -> str:
    if pd.isna(value):
        return "USD 0"
    formatted = f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"USD {formatted}"


def number(value: float, decimals: int = 0) -> str:
    if pd.isna(value):
        return "0"
    return f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def percent(value: float, decimals: int = 1) -> str:
    if pd.isna(value):
        return "0,0 %"
    return f"{value * 100:.{decimals}f}".replace(".", ",") + " %"


def pct_change(current: float, previous: float) -> float | None:
    if previous is None or pd.isna(previous) or previous == 0:
        return None
    return (current / previous) - 1


def weighted_margin(df: pd.DataFrame) -> float:
    total_sales = df["Venta"].sum()
    return (df["Utilidad"].sum() / total_sales) if total_sales else 0.0


def style_figure(
    fig: go.Figure,
    *,
    title: str | None = None,
    height: int = 390,
    legend: bool = True,
) -> go.Figure:
    fig.update_layout(
        title={"text": title, "x": 0.01, "xanchor": "left"} if title else None,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=20, r=20, t=58 if title else 25, b=30),
        font=dict(family="Arial, sans-serif", color="#334155", size=12),
        colorway=DISCRETE_SEQUENCE,
        showlegend=legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0)",
        ),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=12, font_family="Arial"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#DCE3EC", zeroline=False)
    fig.update_yaxes(gridcolor="#E9EEF4", linecolor="#DCE3EC", zeroline=False)
    return fig


def show_chart(fig: go.Figure, key: str) -> None:
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG, key=key)


def dataset_profile(df: pd.DataFrame) -> dict[str, str]:
    return {
        "Registros": number(len(df)),
        "Periodo": f"{df['Fecha'].min():%d/%m/%Y} - {df['Fecha'].max():%d/%m/%Y}",
        "Productos": number(df["Producto"].nunique()),
        "Categorías": number(df["Categoria"].nunique()),
        "Ciudades": number(df["Ciudad"].nunique()),
        "Tiendas": number(df["Tienda"].nunique()),
        "Canales": number(df["Canal"].nunique()),
        "Segmentos": number(df["Segmento"].nunique()),
    }


def categorical_resume(df: pd.DataFrame) -> pd.DataFrame:
    columns = [
        "Producto", "Categoria", "Subcategoria", "Marca", "CambioMarca", "Ciudad",
        "Provincia", "Region", "Tienda", "Canal", "Segmento", "Promocion",
        "Proveedor", "OrigenProducto",
    ]
    rows = []
    for col in columns:
        if col in df.columns:
            values = sorted(df[col].dropna().astype(str).unique().tolist())
            rows.append(
                {
                    "Campo": col,
                    "Valores distintos": len(values),
                    "Valores": ", ".join(values),
                }
            )
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def dataframe_to_excel(df: pd.DataFrame) -> bytes:
    output = BytesIO()
    summary = pd.DataFrame(
        {
            "Indicador": [
                "Registros", "Ventas", "Utilidad", "Unidades", "Margen ponderado"
            ],
            "Valor": [
                len(df),
                df["Venta"].sum(),
                df["Utilidad"].sum(),
                df["Unidades"].sum(),
                weighted_margin(df),
            ],
        }
    )
    export_df = df.drop(columns=["Periodo", "MargenCalculado", "DiaSemanaES", "OrdenDia"], errors="ignore")

    engine = "xlsxwriter" if importlib.util.find_spec("xlsxwriter") else "openpyxl"
    with pd.ExcelWriter(output, engine=engine, datetime_format="dd/mm/yyyy") as writer:
        summary.to_excel(writer, index=False, sheet_name="Resumen")
        export_df.to_excel(writer, index=False, sheet_name="Datos_filtrados")

        if engine == "xlsxwriter":
            workbook = writer.book
            header_format = workbook.add_format(
                {"bold": True, "font_color": "#FFFFFF", "bg_color": COLORS["navy"], "border": 0}
            )
            money_format = workbook.add_format({"num_format": '$#,##0.00'})
            percent_format = workbook.add_format({"num_format": '0.00%'})

            for sheet_name, current_df in [("Resumen", summary), ("Datos_filtrados", export_df)]:
                worksheet = writer.sheets[sheet_name]
                worksheet.freeze_panes(1, 0)
                worksheet.autofilter(0, 0, len(current_df), max(0, len(current_df.columns) - 1))
                for col_idx, col_name in enumerate(current_df.columns):
                    worksheet.write(0, col_idx, col_name, header_format)
                    width = min(max(len(str(col_name)) + 2, 12), 24)
                    worksheet.set_column(col_idx, col_idx, width)

            data_sheet = writer.sheets["Datos_filtrados"]
            for col in ["PrecioUnitario", "CostoUnitario", "Venta", "CostoTotal", "Utilidad"]:
                if col in export_df.columns:
                    idx = export_df.columns.get_loc(col)
                    data_sheet.set_column(idx, idx, 14, money_format)
            for col in ["DescuentoPct", "MargenPct"]:
                if col in export_df.columns:
                    idx = export_df.columns.get_loc(col)
                    data_sheet.set_column(idx, idx, 13, percent_format)
        else:
            from openpyxl.styles import Font, PatternFill
            from openpyxl.utils import get_column_letter

            header_fill = PatternFill("solid", fgColor=COLORS["navy"].replace("#", ""))
            header_font = Font(bold=True, color="FFFFFF")
            for sheet_name, current_df in [("Resumen", summary), ("Datos_filtrados", export_df)]:
                worksheet = writer.sheets[sheet_name]
                worksheet.freeze_panes = "A2"
                worksheet.auto_filter.ref = worksheet.dimensions
                for col_idx, col_name in enumerate(current_df.columns, start=1):
                    cell = worksheet.cell(row=1, column=col_idx)
                    cell.fill = header_fill
                    cell.font = header_font
                    width = min(max(len(str(col_name)) + 2, 12), 24)
                    worksheet.column_dimensions[get_column_letter(col_idx)].width = width

            data_sheet = writer.sheets["Datos_filtrados"]
            for col in ["PrecioUnitario", "CostoUnitario", "Venta", "CostoTotal", "Utilidad"]:
                if col in export_df.columns:
                    col_letter = get_column_letter(export_df.columns.get_loc(col) + 1)
                    data_sheet.column_dimensions[col_letter].width = 14
                    for cell in data_sheet[col_letter][1:]:
                        cell.number_format = '$#,##0.00'
            for col in ["DescuentoPct", "MargenPct"]:
                if col in export_df.columns:
                    col_letter = get_column_letter(export_df.columns.get_loc(col) + 1)
                    data_sheet.column_dimensions[col_letter].width = 13
                    for cell in data_sheet[col_letter][1:]:
                        cell.number_format = '0.00%'

    return output.getvalue()


# -----------------------------------------------------------------------------
# Carga del archivo
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## Panel de segmentación")
    st.markdown(
        '<div class="filter-caption">Los gráficos y KPIs responden a todos los filtros seleccionados.</div>',
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        "Fuente de datos",
        type=["xlsx"],
        help="Puede cargar otra versión del dataset con la misma estructura.",
    )

try:
    if uploaded_file is not None:
        raw_data = load_data_from_bytes(uploaded_file.getvalue())
        source_name = uploaded_file.name
    else:
        st.info("Cargue el archivo Excel desde el panel lateral para iniciar el análisis.")
        st.stop()
except Exception as exc:
    st.error(f"No fue posible leer el archivo Excel: {exc}")
    st.stop()

df = prepare_data(raw_data)


# -----------------------------------------------------------------------------
# Segmentadores
# -----------------------------------------------------------------------------
with st.sidebar:
    min_date = df["Fecha"].min().date()
    max_date = df["Fecha"].max().date()
    date_range = st.date_input(
        "Rango de fechas",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        format="DD/MM/YYYY",
    )
    if not isinstance(date_range, tuple) or len(date_range) != 2:
        date_range = (min_date, max_date)

    with st.expander("Periodo", expanded=True):
        year_options = [str(x) for x in sorted(df["Año"].dropna().unique())]
        years = st.multiselect("Año", year_options, default=year_options)
        quarter_options = [str(int(x)) for x in sorted(df["Trimestre"].dropna().unique())]
        quarters = st.multiselect("Trimestre", quarter_options, default=quarter_options)

    with st.expander("Producto", expanded=True):
        categories = st.multiselect(
            "Categoría", sorted_options(df, "Categoria"), default=sorted_options(df, "Categoria")
        )
        products = st.multiselect(
            "Producto", sorted_options(df, "Producto"), default=sorted_options(df, "Producto")
        )
        brands = st.multiselect(
            "Marca", sorted_options(df, "Marca"), default=sorted_options(df, "Marca")
        )
        brand_change = st.multiselect(
            "Hito del café",
            sorted_options(df, "CambioMarca"),
            default=sorted_options(df, "CambioMarca"),
        )
        optional_product_filters = {}
        if "Proveedor" in df.columns:
            optional_product_filters["Proveedor"] = st.multiselect(
                "Proveedor",
                sorted_options(df, "Proveedor"),
                default=sorted_options(df, "Proveedor"),
            )
        if "OrigenProducto" in df.columns:
            optional_product_filters["OrigenProducto"] = st.multiselect(
                "Origen del producto",
                sorted_options(df, "OrigenProducto"),
                default=sorted_options(df, "OrigenProducto"),
            )

    with st.expander("Ubicación", expanded=False):
        regions = st.multiselect(
            "Región", sorted_options(df, "Region"), default=sorted_options(df, "Region")
        )
        provinces = st.multiselect(
            "Provincia", sorted_options(df, "Provincia"), default=sorted_options(df, "Provincia")
        )
        cities = st.multiselect(
            "Ciudad", sorted_options(df, "Ciudad"), default=sorted_options(df, "Ciudad")
        )
        stores = st.multiselect(
            "Tienda", sorted_options(df, "Tienda"), default=sorted_options(df, "Tienda")
        )

    with st.expander("Cliente y canal", expanded=False):
        channels = st.multiselect(
            "Canal", sorted_options(df, "Canal"), default=sorted_options(df, "Canal")
        )
        segments = st.multiselect(
            "Segmento", sorted_options(df, "Segmento"), default=sorted_options(df, "Segmento")
        )
        promotions = st.multiselect(
            "Promoción", sorted_options(df, "Promocion"), default=sorted_options(df, "Promocion")
        )

    st.markdown(
        f'<div class="small-note">Archivo activo: {source_name}</div>',
        unsafe_allow_html=True,
    )
    profile = dataset_profile(df)
    st.markdown(
        (
            '<div class="small-note">'
            f"Base: {profile['Registros']} registros | {profile['Productos']} productos | "
            f"{profile['Categorías']} categorías<br>"
            f"Periodo: {profile['Periodo']}"
            "</div>"
        ),
        unsafe_allow_html=True,
    )

filters = {
    "Año": years,
    "Trimestre": quarters,
    "Categoria": categories,
    "Producto": products,
    "Marca": brands,
    "CambioMarca": brand_change,
    "Region": regions,
    "Provincia": provinces,
    "Ciudad": cities,
    "Tienda": stores,
    "Canal": channels,
    "Segmento": segments,
    "Promocion": promotions,
}
filters.update(optional_product_filters)

# Los años y trimestres fueron convertidos a texto en el segmentador.
filter_df = df.copy()
filter_df["Año"] = filter_df["Año"].astype(str)
filter_df["Trimestre"] = filter_df["Trimestre"].astype(int).astype(str)
filtered_df = apply_filters(filter_df, date_range, filters)


# -----------------------------------------------------------------------------
# Encabezado y KPIs
# -----------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="main-header">
        <h1>SuperMarket Plus</h1>
        <p>Dashboard ejecutivo de ventas, rentabilidad, proveedores y comportamiento comercial | {df["Fecha"].min():%Y}–{df["Fecha"].max():%Y}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered_df.empty:
    st.warning("La combinación de segmentadores no devuelve registros. Ajuste al menos uno de los filtros.")
    st.stop()

sales_total = filtered_df["Venta"].sum()
profit_total = filtered_df["Utilidad"].sum()
units_total = filtered_df["Unidades"].sum()
margin_total = weighted_margin(filtered_df)
transactions = len(filtered_df)
avg_sale = sales_total / transactions if transactions else 0

annual_sales = filtered_df.groupby("Año", as_index=False)["Venta"].sum().sort_values("Año")
latest_yoy = None
if len(annual_sales) >= 2:
    latest_yoy = pct_change(annual_sales.iloc[-1]["Venta"], annual_sales.iloc[-2]["Venta"])

kpi_row_1 = st.columns(3, gap="medium")
kpi_row_1[0].metric(
    "Ventas",
    currency(sales_total),
    delta=percent(latest_yoy) if latest_yoy is not None else None,
)
kpi_row_1[1].metric("Utilidad", currency(profit_total))
kpi_row_1[2].metric("Margen ponderado", percent(margin_total))

st.markdown('<div class="kpi-row-gap"></div>', unsafe_allow_html=True)

kpi_row_2 = st.columns(3, gap="medium")
kpi_row_2[0].metric("Unidades", number(units_total))
kpi_row_2[1].metric("Venta promedio", currency(avg_sale, 2))
kpi_row_2[2].metric("Registros", number(transactions))

st.markdown(
    f'<div class="small-note">Cobertura filtrada: {filtered_df["Fecha"].min():%d/%m/%Y} al {filtered_df["Fecha"].max():%d/%m/%Y}</div>',
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Navegación analítica
# -----------------------------------------------------------------------------
tabs = st.tabs(
    [
        "Resumen ejecutivo",
        "Evolución temporal",
        "Desempeño comercial",
        "Rentabilidad",
        "Promociones",
        "Proveedor café",
        "Animación comercial",
        "Detalle de datos",
    ]
)


# -----------------------------------------------------------------------------
# 1. Resumen ejecutivo
# -----------------------------------------------------------------------------
with tabs[0]:
    st.markdown('<div class="section-title">Visión general del negocio</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Evolución de resultados y contribución por mercado, categoría y canal.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        (
            '<div class="insight-box">'
            "SuperMarket Plus es una cadena reconocida por abastecer snacks, limpieza, hogar y una línea de cafetería "
            "para principales ciudades y cafeterías. El Café Premium 500g es el producto estrella: desde julio de 2025 "
            "mantiene su marca comercial, pero cambia de proveedor local a origen importado, generando menor aceptación, "
            "caída de unidades y presión sobre margen."
            "</div>"
        ),
        unsafe_allow_html=True,
    )

    monthly = (
        filtered_df.groupby("Periodo", as_index=False)
        .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"), Unidades=("Unidades", "sum"))
    )
    fig_trend = go.Figure()
    fig_trend.add_trace(
        go.Scatter(
            x=monthly["Periodo"], y=monthly["Venta"], mode="lines+markers",
            name="Ventas", line=dict(width=3, color=COLORS["blue"]),
            hovertemplate="%{x|%b %Y}<br>Ventas: USD %{y:,.2f}<extra></extra>",
        )
    )
    fig_trend.add_trace(
        go.Scatter(
            x=monthly["Periodo"], y=monthly["Utilidad"], mode="lines",
            name="Utilidad", line=dict(width=2, color=COLORS["teal"]),
            hovertemplate="%{x|%b %Y}<br>Utilidad: USD %{y:,.2f}<extra></extra>",
        )
    )
    style_figure(fig_trend, title="Evolución mensual de ventas y utilidad", height=410)
    fig_trend.update_yaxes(tickprefix="USD ", tickformat=",.0f")
    show_chart(fig_trend, "executive_monthly")

    col1, col2 = st.columns(2)
    with col1:
        city = (
            filtered_df.groupby("Ciudad", as_index=False)
            .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"))
            .sort_values("Venta", ascending=True)
        )
        fig_city = px.bar(
            city, x="Venta", y="Ciudad", orientation="h", color="Utilidad",
            color_continuous_scale=[[0, "#B7D1F3"], [1, COLORS["blue"]]],
            labels={"Venta": "Ventas", "Ciudad": "", "Utilidad": "Utilidad"},
            text_auto=".3s",
        )
        style_figure(fig_city, title="Ventas por ciudad", height=375, legend=False)
        fig_city.update_xaxes(tickprefix="USD ", tickformat=",.0f")
        fig_city.update_coloraxes(colorbar_title="Utilidad")
        show_chart(fig_city, "executive_city")

    with col2:
        category = (
            filtered_df.groupby(["Categoria", "Producto"], as_index=False)
            .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"))
        )
        category_totals = (
            category.groupby("Categoria", as_index=False)
            .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"))
        )
        category_totals["Margen"] = np.where(
            category_totals["Venta"] > 0,
            category_totals["Utilidad"] / category_totals["Venta"],
            0,
        )
        category["Margen"] = np.where(category["Venta"] > 0, category["Utilidad"] / category["Venta"], 0)

        tree_nodes = pd.concat(
            [
                pd.DataFrame(
                    {
                        "Id": ["Total ventas"],
                        "Label": ["Total ventas"],
                        "Parent": [""],
                        "Venta": [category["Venta"].sum()],
                        "Utilidad": [category["Utilidad"].sum()],
                        "Margen": [weighted_margin(filtered_df)],
                    }
                ),
                category_totals.assign(
                    Id=lambda data: data["Categoria"],
                    Label=lambda data: data["Categoria"],
                    Parent="Total ventas",
                )[["Id", "Label", "Parent", "Venta", "Utilidad", "Margen"]],
                category.assign(
                    Id=lambda data: data["Categoria"] + " | " + data["Producto"],
                    Label=lambda data: data["Producto"],
                    Parent=lambda data: data["Categoria"],
                )[["Id", "Label", "Parent", "Venta", "Utilidad", "Margen"]],
            ],
            ignore_index=True,
        )
        fig_tree = go.Figure(
            go.Treemap(
                ids=tree_nodes["Id"],
                labels=tree_nodes["Label"],
                parents=tree_nodes["Parent"],
                values=tree_nodes["Venta"],
                branchvalues="total",
                marker=dict(
                    colors=tree_nodes["Margen"],
                    colorscale=[[0, "#DCE9F8"], [1, COLORS["teal"]]],
                    colorbar=dict(title="Margen", tickformat=".0%"),
                    line=dict(width=1.5, color="#FFFFFF"),
                ),
                customdata=np.stack(
                    [tree_nodes["Utilidad"], tree_nodes["Margen"]],
                    axis=-1,
                ),
                texttemplate="<b>%{label}</b><br>USD %{value:,.0f}",
                hovertemplate=(
                    "%{label}<br>Ventas: USD %{value:,.2f}<br>"
                    "Utilidad: USD %{customdata[0]:,.2f}<br>"
                    "Margen: %{customdata[1]:.1%}<extra></extra>"
                ),
            )
        )
        style_figure(fig_tree, title="Composición por categoría y producto", height=375, legend=False)
        show_chart(fig_tree, "executive_treemap")

    col3, col4 = st.columns(2)
    with col3:
        channel = (
            filtered_df.groupby("Canal", as_index=False)
            .agg(Venta=("Venta", "sum"), Unidades=("Unidades", "sum"))
            .sort_values("Venta", ascending=False)
        )
        fig_channel = px.pie(
            channel, names="Canal", values="Venta", hole=0.58,
            color_discrete_sequence=DISCRETE_SEQUENCE,
        )
        style_figure(fig_channel, title="Participación de ventas por canal", height=350)
        fig_channel.update_traces(textposition="inside", textinfo="percent+label")
        show_chart(fig_channel, "executive_channel")

    with col4:
        segment = (
            filtered_df.groupby("Segmento", as_index=False)
            .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"), Unidades=("Unidades", "sum"))
        )
        segment["Margen"] = np.where(segment["Venta"] > 0, segment["Utilidad"] / segment["Venta"], 0)
        fig_segment = px.bar(
            segment, x="Segmento", y="Venta", color="Segmento",
            text_auto=".3s", color_discrete_sequence=DISCRETE_SEQUENCE,
            custom_data=["Utilidad", "Margen", "Unidades"],
        )
        fig_segment.update_traces(
            hovertemplate=(
                "Segmento: %{x}<br>Ventas: USD %{y:,.2f}<br>"
                "Utilidad: USD %{customdata[0]:,.2f}<br>"
                "Margen: %{customdata[1]:.1%}<br>Unidades: %{customdata[2]:,.0f}<extra></extra>"
            )
        )
        style_figure(fig_segment, title="Desempeño por segmento", height=350, legend=False)
        fig_segment.update_yaxes(tickprefix="USD ", tickformat=",.0f")
        show_chart(fig_segment, "executive_segment")


# -----------------------------------------------------------------------------
# 2. Evolución temporal
# -----------------------------------------------------------------------------
with tabs[1]:
    st.markdown('<div class="section-title">Tendencias, comparación anual y estacionalidad</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Permite comparar los años disponibles y reconocer patrones mensuales o semanales.</div>',
        unsafe_allow_html=True,
    )

    yoy_month = (
        filtered_df.groupby(["Año", "Mes", "NombreMes"], observed=True, as_index=False)
        .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"), Unidades=("Unidades", "sum"))
    )
    yoy_month["Año"] = yoy_month["Año"].astype(str)

    yoy_month = yoy_month.sort_values(["Mes", "Año"])
    fig_yoy = px.bar(
        yoy_month,
        x="NombreMes",
        y="Venta",
        color="Año",
        barmode="group",
        color_discrete_sequence=DISCRETE_SEQUENCE,
        custom_data=["Utilidad", "Unidades"],
        text_auto=".3s",
    )
    fig_yoy.update_traces(
        hovertemplate=(
            "%{x} %{legendgroup}<br>Ventas: USD %{y:,.2f}<br>"
            "Utilidad: USD %{customdata[0]:,.2f}<br>Unidades: %{customdata[1]:,.0f}<extra></extra>"
        )
    )
    style_figure(fig_yoy, title="Comparación mensual de ventas por año", height=430)
    fig_yoy.update_xaxes(categoryorder="array", categoryarray=MONTH_ORDER)
    fig_yoy.update_yaxes(tickprefix="USD ", tickformat=",.0f")
    show_chart(fig_yoy, "temporal_yoy")

    col1, col2 = st.columns(2)
    with col1:
        seasonality = (
            filtered_df.groupby(["Mes", "NombreMes"], observed=True, as_index=False)
            .agg(Venta=("Venta", "sum"), Unidades=("Unidades", "sum"))
            .sort_values("Mes")
        )
        fig_season = px.bar(
            seasonality,
            x="NombreMes",
            y="Venta",
            color="Venta",
            color_continuous_scale=[[0, "#C9DCF5"], [1, COLORS["blue"]]],
            text_auto=".3s",
        )
        style_figure(fig_season, title="Estacionalidad acumulada por mes", height=370, legend=False)
        fig_season.update_xaxes(categoryorder="array", categoryarray=MONTH_ORDER)
        fig_season.update_yaxes(tickprefix="USD ", tickformat=",.0f")
        fig_season.update_coloraxes(showscale=False)
        show_chart(fig_season, "temporal_seasonality")

    with col2:
        weekday = (
            filtered_df.groupby(["OrdenDia", "DiaSemanaES"], as_index=False)
            .agg(Venta=("Venta", "sum"), Unidades=("Unidades", "sum"))
            .sort_values("OrdenDia")
        )
        fig_weekday = px.bar(
            weekday,
            x="DiaSemanaES",
            y="Venta",
            color="Unidades",
            color_continuous_scale=[[0, "#D7EEE9"], [1, COLORS["teal"]]],
            text_auto=".3s",
        )
        style_figure(fig_weekday, title="Ventas por día de la semana", height=370, legend=False)
        fig_weekday.update_yaxes(tickprefix="USD ", tickformat=",.0f")
        fig_weekday.update_coloraxes(colorbar_title="Unidades")
        show_chart(fig_weekday, "temporal_weekday")

    annual = (
        filtered_df.groupby("Año", as_index=False)
        .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"), Unidades=("Unidades", "sum"))
        .sort_values("Año")
    )
    annual["Margen"] = np.where(annual["Venta"] > 0, annual["Utilidad"] / annual["Venta"], 0)
    annual["VariacionVentasYoY"] = annual["Venta"].pct_change()
    annual_display = annual.rename(
        columns={
            "Año": "Año",
            "Venta": "Ventas",
            "Utilidad": "Utilidad",
            "Unidades": "Unidades",
            "Margen": "Margen",
            "VariacionVentasYoY": "Variación YoY",
        }
    )
    st.dataframe(
        annual_display.style.format(
            {
                "Ventas": "USD {:,.2f}",
                "Utilidad": "USD {:,.2f}",
                "Unidades": "{:,.0f}",
                "Margen": "{:.2%}",
                "Variación YoY": "{:.2%}",
            }
        ),
        width="stretch",
        hide_index=True,
    )


# -----------------------------------------------------------------------------
# 3. Desempeño comercial
# -----------------------------------------------------------------------------
with tabs[2]:
    st.markdown('<div class="section-title">Productos, tiendas, segmentos y canales</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Identifica los principales generadores de volumen y ventas dentro de la estructura comercial.</div>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1.08, 0.92])
    with col1:
        ranking_col1, ranking_col2 = st.columns([0.55, 0.45])
        with ranking_col1:
            ranking_metric = st.selectbox(
                "Ordenar productos por",
                ["Venta", "Utilidad", "Unidades", "Margen"],
                key="ranking_metric",
            )
        with ranking_col2:
            ranking_limit = st.slider(
                "Cantidad",
                min_value=1,
                max_value=max(1, int(filtered_df["Producto"].nunique())),
                value=min(10, max(1, int(filtered_df["Producto"].nunique()))),
                key="ranking_limit",
            )
        product = (
            filtered_df.groupby(["Producto", "Categoria"], as_index=False)
            .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"), Unidades=("Unidades", "sum"))
        )
        product["Margen"] = np.where(product["Venta"] > 0, product["Utilidad"] / product["Venta"], 0)
        product = (
            product.sort_values(ranking_metric, ascending=False)
            .head(ranking_limit)
            .sort_values(ranking_metric, ascending=True)
        )
        fig_product = px.bar(
            product,
            x=ranking_metric,
            y="Producto",
            orientation="h",
            color="Categoria",
            text_auto=".3s",
            color_discrete_sequence=DISCRETE_SEQUENCE,
            custom_data=["Venta", "Utilidad", "Unidades", "Margen"],
        )
        fig_product.update_traces(
            hovertemplate=(
                "%{y}<br>Ventas: USD %{customdata[0]:,.2f}<br>"
                "Utilidad: USD %{customdata[1]:,.2f}<br>"
                "Unidades: %{customdata[2]:,.0f}<br>"
                "Margen: %{customdata[3]:.1%}<extra></extra>"
            )
        )
        style_figure(fig_product, title=f"Ranking de productos por {ranking_metric.lower()}", height=420)
        if ranking_metric in ["Venta", "Utilidad"]:
            fig_product.update_xaxes(tickprefix="USD ", tickformat=",.0f")
        elif ranking_metric == "Margen":
            fig_product.update_xaxes(tickformat=".0%")
            fig_product.update_traces(texttemplate="%{x:.1%}")
        else:
            fig_product.update_xaxes(tickformat=",.0f")
        show_chart(fig_product, "commercial_products")

    with col2:
        store = (
            filtered_df.groupby("Tienda", as_index=False)
            .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"), Unidades=("Unidades", "sum"))
            .sort_values("Venta", ascending=False)
        )
        store["Margen"] = np.where(store["Venta"] > 0, store["Utilidad"] / store["Venta"], 0)
        fig_store = px.scatter(
            store,
            x="Venta",
            y="Margen",
            size="Unidades",
            color="Tienda",
            hover_name="Tienda",
            size_max=45,
            color_discrete_sequence=DISCRETE_SEQUENCE,
            custom_data=["Utilidad", "Unidades"],
        )
        fig_store.update_traces(
            hovertemplate=(
                "%{hovertext}<br>Ventas: USD %{x:,.2f}<br>Margen: %{y:.1%}<br>"
                "Utilidad: USD %{customdata[0]:,.2f}<br>Unidades: %{customdata[1]:,.0f}<extra></extra>"
            )
        )
        style_figure(fig_store, title="Posicionamiento de tiendas", height=420)
        fig_store.update_xaxes(tickprefix="USD ", tickformat=",.0f")
        fig_store.update_yaxes(tickformat=".0%")
        show_chart(fig_store, "commercial_stores")

    matrix = pd.pivot_table(
        filtered_df,
        index="Segmento",
        columns="Canal",
        values="Venta",
        aggfunc="sum",
        fill_value=0,
    )
    fig_matrix = px.imshow(
        matrix,
        text_auto=".3s",
        aspect="auto",
        color_continuous_scale=[[0, "#E8F0FA"], [1, COLORS["blue"]]],
        labels={"x": "Canal", "y": "Segmento", "color": "Ventas"},
    )
    style_figure(fig_matrix, title="Matriz de ventas: segmento y canal", height=360, legend=False)
    fig_matrix.update_coloraxes(colorbar_tickprefix="USD ", colorbar_tickformat=",.0f")
    show_chart(fig_matrix, "commercial_matrix")


# -----------------------------------------------------------------------------
# 4. Rentabilidad
# -----------------------------------------------------------------------------
with tabs[3]:
    st.markdown('<div class="section-title">Análisis de utilidad y margen</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Evalúa la relación entre ventas, utilidad, margen y descuentos.</div>',
        unsafe_allow_html=True,
    )

    profitability = (
        filtered_df.groupby(["Producto", "Categoria"], as_index=False)
        .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"), Unidades=("Unidades", "sum"))
    )
    profitability["Margen"] = np.where(
        profitability["Venta"] > 0, profitability["Utilidad"] / profitability["Venta"], 0
    )
    fig_profit = px.scatter(
        profitability,
        x="Venta",
        y="Utilidad",
        size="Unidades",
        color="Margen",
        hover_name="Producto",
        size_max=58,
        color_continuous_scale=[[0, "#F3C7C5"], [0.5, "#F1D78F"], [1, COLORS["teal"]]],
        custom_data=["Categoria", "Margen", "Unidades"],
    )
    fig_profit.update_traces(
        hovertemplate=(
            "%{hovertext}<br>Categoría: %{customdata[0]}<br>Ventas: USD %{x:,.2f}<br>"
            "Utilidad: USD %{y:,.2f}<br>Margen: %{customdata[1]:.1%}<br>"
            "Unidades: %{customdata[2]:,.0f}<extra></extra>"
        )
    )
    style_figure(fig_profit, title="Ventas y utilidad por producto", height=430, legend=False)
    fig_profit.update_xaxes(tickprefix="USD ", tickformat=",.0f")
    fig_profit.update_yaxes(tickprefix="USD ", tickformat=",.0f")
    fig_profit.update_coloraxes(colorbar_title="Margen", colorbar_tickformat=".0%")
    show_chart(fig_profit, "profitability_scatter")

    col1, col2 = st.columns(2)
    with col1:
        margin_category = (
            filtered_df.groupby("Categoria", as_index=False)
            .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"))
        )
        margin_category["Margen"] = np.where(
            margin_category["Venta"] > 0, margin_category["Utilidad"] / margin_category["Venta"], 0
        )
        margin_category = margin_category.sort_values("Margen", ascending=False)
        fig_margin = px.bar(
            margin_category,
            x="Categoria",
            y="Margen",
            color="Margen",
            color_continuous_scale=[[0, "#CFE6E0"], [1, COLORS["teal"]]],
            text_auto=".1%",
        )
        style_figure(fig_margin, title="Margen ponderado por categoría", height=360, legend=False)
        fig_margin.update_yaxes(tickformat=".0%")
        fig_margin.update_coloraxes(showscale=False)
        show_chart(fig_margin, "profitability_margin_category")

    with col2:
        discount_df = filtered_df.copy()
        discount_df["NivelDescuento"] = pd.cut(
            discount_df["DescuentoPct"],
            bins=[-0.001, 0.001, 0.05, 1],
            labels=["Sin descuento", "Hasta 5 %", "Más de 5 %"],
        )
        discount = (
            discount_df.groupby("NivelDescuento", observed=True, as_index=False)
            .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"), Unidades=("Unidades", "sum"))
        )
        discount["Margen"] = np.where(discount["Venta"] > 0, discount["Utilidad"] / discount["Venta"], 0)
        fig_discount = px.bar(
            discount,
            x="NivelDescuento",
            y="Unidades",
            color="Margen",
            color_continuous_scale=[[0, "#F3C7C5"], [1, COLORS["teal"]]],
            text_auto=",.0f",
            custom_data=["Venta", "Utilidad", "Margen"],
        )
        fig_discount.update_traces(
            hovertemplate=(
                "%{x}<br>Unidades: %{y:,.0f}<br>Ventas: USD %{customdata[0]:,.2f}<br>"
                "Utilidad: USD %{customdata[1]:,.2f}<br>Margen: %{customdata[2]:.1%}<extra></extra>"
            )
        )
        style_figure(fig_discount, title="Volumen y margen por nivel de descuento", height=360, legend=False)
        fig_discount.update_coloraxes(colorbar_title="Margen", colorbar_tickformat=".0%")
        show_chart(fig_discount, "profitability_discount")


# -----------------------------------------------------------------------------
# 5. Promociones
# -----------------------------------------------------------------------------
with tabs[4]:
    st.markdown('<div class="section-title">Efectividad de promociones</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Compara ventas, volumen y rentabilidad entre operaciones promocionales y regulares.</div>',
        unsafe_allow_html=True,
    )

    promo = (
        filtered_df.groupby("Promocion", as_index=False)
        .agg(
            Venta=("Venta", "sum"),
            Utilidad=("Utilidad", "sum"),
            Unidades=("Unidades", "sum"),
            Registros=("Venta", "size"),
            VentaPromedio=("Venta", "mean"),
            UnidadesPromedio=("Unidades", "mean"),
        )
    )
    promo["Margen"] = np.where(promo["Venta"] > 0, promo["Utilidad"] / promo["Venta"], 0)

    col1, col2, col3, col4 = st.columns(4)
    promo_yes = promo[promo["Promocion"] == "Sí"]
    promo_no = promo[promo["Promocion"] == "No"]
    if not promo_yes.empty and not promo_no.empty:
        yes = promo_yes.iloc[0]
        no = promo_no.iloc[0]
        col1.metric("Unidades promedio con promoción", number(yes["UnidadesPromedio"], 2), delta=percent(pct_change(yes["UnidadesPromedio"], no["UnidadesPromedio"])))
        col2.metric("Venta promedio con promoción", currency(yes["VentaPromedio"], 2), delta=percent(pct_change(yes["VentaPromedio"], no["VentaPromedio"])))
        col3.metric("Margen con promoción", percent(yes["Margen"]), delta=percent(yes["Margen"] - no["Margen"]))
        col4.metric("Participación promocional", percent(yes["Registros"] / promo["Registros"].sum()))
    else:
        col1.metric("Grupos disponibles", number(len(promo)))
        col2.metric("Ventas", currency(promo["Venta"].sum()))
        col3.metric("Utilidad", currency(promo["Utilidad"].sum()))
        col4.metric("Unidades", number(promo["Unidades"].sum()))

    col_left, col_right = st.columns(2)
    with col_left:
        promo_long = promo.melt(
            id_vars="Promocion",
            value_vars=["Venta", "Utilidad"],
            var_name="Indicador",
            value_name="Valor",
        )
        fig_promo_value = px.bar(
            promo_long,
            x="Promocion",
            y="Valor",
            color="Indicador",
            barmode="group",
            color_discrete_map={"Venta": COLORS["blue"], "Utilidad": COLORS["teal"]},
            text_auto=".3s",
        )
        style_figure(fig_promo_value, title="Ventas y utilidad por promoción", height=380)
        fig_promo_value.update_yaxes(tickprefix="USD ", tickformat=",.0f")
        show_chart(fig_promo_value, "promotions_value")

    with col_right:
        promo_category = (
            filtered_df.groupby(["Categoria", "Promocion"], as_index=False)
            .agg(Unidades=("Unidades", "sum"), Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"))
        )
        promo_category["Margen"] = np.where(
            promo_category["Venta"] > 0,
            promo_category["Utilidad"] / promo_category["Venta"],
            0,
        )
        fig_promo_category = px.bar(
            promo_category,
            x="Categoria",
            y="Unidades",
            color="Promocion",
            barmode="group",
            color_discrete_map={"Sí": COLORS["orange"], "No": COLORS["blue"]},
            text_auto=".3s",
            custom_data=["Venta", "Margen"],
        )
        fig_promo_category.update_traces(
            hovertemplate=(
                "%{x}<br>Unidades: %{y:,.0f}<br>Ventas: USD %{customdata[0]:,.2f}<br>"
                "Margen: %{customdata[1]:.1%}<extra></extra>"
            )
        )
        style_figure(fig_promo_category, title="Volumen promocional por categoría", height=380)
        show_chart(fig_promo_category, "promotions_category")

    st.dataframe(
        promo.rename(
            columns={
                "Promocion": "Promoción",
                "Venta": "Ventas",
                "Utilidad": "Utilidad",
                "Unidades": "Unidades",
                "Registros": "Registros",
                "VentaPromedio": "Venta promedio",
                "UnidadesPromedio": "Unidades promedio",
                "Margen": "Margen",
            }
        ).style.format(
            {
                "Ventas": "USD {:,.2f}",
                "Utilidad": "USD {:,.2f}",
                "Unidades": "{:,.0f}",
                "Registros": "{:,.0f}",
                "Venta promedio": "USD {:,.2f}",
                "Unidades promedio": "{:,.2f}",
                "Margen": "{:.2%}",
            }
        ),
        width="stretch",
        hide_index=True,
    )


# -----------------------------------------------------------------------------
# 6. Cambio de proveedor
# -----------------------------------------------------------------------------
with tabs[5]:
    st.markdown('<div class="section-title">Impacto del cambio de proveedor del Café Premium 500g</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Evalúa el quiebre de julio de 2025, cuando el café pasa de proveedor local a abastecimiento importado.</div>',
        unsafe_allow_html=True,
    )

    coffee_df = filtered_df[
        filtered_df["CambioMarca"].isin(["Antes", "Después"])
        | filtered_df["Producto"].str.contains("Café Premium", case=False, na=False)
    ].copy()

    if coffee_df.empty:
        st.info("Los segmentadores actuales no incluyen registros del producto afectado por el cambio de proveedor.")
    else:
        st.markdown(
            (
                '<div class="insight-box">'
                "El café mantiene su marca comercial frente al cliente, pero cambia la fuente de abastecimiento. "
                "El proveedor local deja de cultivar y se reemplaza por importación; el tablero mide si esa decisión "
                "se traduce en rechazo de clientes, menor volumen, mayor costo y deterioro de margen."
                "</div>"
            ),
            unsafe_allow_html=True,
        )
        change_summary = (
            coffee_df[coffee_df["CambioMarca"].isin(["Antes", "Después"])]
            .groupby("CambioMarca", as_index=False)
            .agg(
                Venta=("Venta", "sum"),
                Utilidad=("Utilidad", "sum"),
                Unidades=("Unidades", "sum"),
                Registros=("Venta", "size"),
                PrecioPromedio=("PrecioUnitario", "mean"),
                PrimerMes=("Periodo", "min"),
                UltimoMes=("Periodo", "max"),
            )
        )
        change_summary["Margen"] = np.where(
            change_summary["Venta"] > 0,
            change_summary["Utilidad"] / change_summary["Venta"],
            0,
        )
        change_summary["UnidadesPromedio"] = change_summary["Unidades"] / change_summary["Registros"]
        change_summary["Meses"] = (
            (change_summary["UltimoMes"].dt.year - change_summary["PrimerMes"].dt.year) * 12
            + change_summary["UltimoMes"].dt.month
            - change_summary["PrimerMes"].dt.month
            + 1
        )
        change_summary["UnidadesMensualesPromedio"] = change_summary["Unidades"] / change_summary["Meses"]
        change_summary["VentasMensualesPromedio"] = change_summary["Venta"] / change_summary["Meses"]

        before = change_summary[change_summary["CambioMarca"] == "Antes"]
        after = change_summary[change_summary["CambioMarca"] == "Después"]
        metric_cols = st.columns(5)
        if not before.empty and not after.empty:
            b = before.iloc[0]
            a = after.iloc[0]
            metric_cols[0].metric(
                "Unidades mensuales promedio",
                number(a["UnidadesMensualesPromedio"], 0),
                delta=percent(pct_change(a["UnidadesMensualesPromedio"], b["UnidadesMensualesPromedio"])),
            )
            metric_cols[1].metric(
                "Ventas mensuales promedio",
                currency(a["VentasMensualesPromedio"]),
                delta=percent(pct_change(a["VentasMensualesPromedio"], b["VentasMensualesPromedio"])),
            )
            metric_cols[2].metric("Utilidad acumulada después", currency(a["Utilidad"]))
            metric_cols[3].metric("Margen después", percent(a["Margen"]), delta=percent(a["Margen"] - b["Margen"]))
            metric_cols[4].metric("Precio promedio después", currency(a["PrecioPromedio"], 2), delta=percent(pct_change(a["PrecioPromedio"], b["PrecioPromedio"])))
        else:
            metric_cols[0].metric("Unidades", number(coffee_df["Unidades"].sum()))
            metric_cols[1].metric("Ventas", currency(coffee_df["Venta"].sum()))
            metric_cols[2].metric("Utilidad", currency(coffee_df["Utilidad"].sum()))
            metric_cols[3].metric("Margen", percent(weighted_margin(coffee_df)))
            metric_cols[4].metric("Registros", number(len(coffee_df)))

        provider_col = "Proveedor" if "Proveedor" in coffee_df.columns else "Marca"
        coffee_monthly = (
            coffee_df.groupby(["Periodo", provider_col, "CambioMarca"], as_index=False)
            .agg(Unidades=("Unidades", "sum"), Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"))
        )
        fig_change = px.line(
            coffee_monthly,
            x="Periodo",
            y="Unidades",
            color=provider_col,
            markers=True,
            color_discrete_sequence=DISCRETE_SEQUENCE,
            custom_data=["CambioMarca", "Venta", "Utilidad"],
        )
        fig_change.update_traces(
            hovertemplate=(
                "%{x|%b %Y}<br>Proveedor: %{legendgroup}<br>Estado: %{customdata[0]}<br>"
                "Unidades: %{y:,.0f}<br>Ventas: USD %{customdata[1]:,.2f}<br>"
                "Utilidad: USD %{customdata[2]:,.2f}<extra></extra>"
            )
        )
        change_date = pd.Timestamp("2025-07-01")
        fig_change.add_shape(
            type="line",
            x0=change_date,
            x1=change_date,
            y0=0,
            y1=1,
            xref="x",
            yref="paper",
            line=dict(width=2, dash="dash", color=COLORS["red"]),
        )
        fig_change.add_annotation(
            x=change_date,
            y=1,
            xref="x",
            yref="paper",
            text="Cambio de proveedor",
            showarrow=False,
            xanchor="left",
            yanchor="bottom",
            font=dict(color=COLORS["red"], size=12),
        )
        style_figure(fig_change, title="Unidades mensuales del café antes y después del cambio", height=430)
        show_chart(fig_change, "brand_change_trend")

        col1, col2 = st.columns(2)
        with col1:
            city_change = (
                coffee_df[coffee_df["CambioMarca"].isin(["Antes", "Después"])]
                .groupby(["Ciudad", "CambioMarca"], as_index=False)
                .agg(Unidades=("Unidades", "sum"), Venta=("Venta", "sum"))
            )
            fig_city_change = px.bar(
                city_change,
                x="Ciudad",
                y="Unidades",
                color="CambioMarca",
                barmode="group",
                color_discrete_map={"Antes": COLORS["blue"], "Después": COLORS["orange"]},
                text_auto=".3s",
                custom_data=["Venta"],
            )
            fig_city_change.update_traces(
                hovertemplate=(
                    "%{x}<br>Unidades: %{y:,.0f}<br>Ventas: USD %{customdata[0]:,.2f}<extra></extra>"
                )
            )
            style_figure(fig_city_change, title="Impacto por ciudad", height=370)
            show_chart(fig_city_change, "brand_change_city")

        with col2:
            channel_change = (
                coffee_df[coffee_df["CambioMarca"].isin(["Antes", "Después"])]
                .groupby(["Canal", "CambioMarca"], as_index=False)
                .agg(Unidades=("Unidades", "sum"), Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"))
            )
            channel_change["Margen"] = np.where(
                channel_change["Venta"] > 0,
                channel_change["Utilidad"] / channel_change["Venta"],
                0,
            )
            fig_channel_change = px.bar(
                channel_change,
                x="Canal",
                y="Venta",
                color="CambioMarca",
                barmode="group",
                color_discrete_map={"Antes": COLORS["blue"], "Después": COLORS["orange"]},
                text_auto=".3s",
                custom_data=["Unidades", "Margen"],
            )
            fig_channel_change.update_traces(
                hovertemplate=(
                    "%{x}<br>Ventas: USD %{y:,.2f}<br>Unidades: %{customdata[0]:,.0f}<br>"
                    "Margen: %{customdata[1]:.1%}<extra></extra>"
                )
            )
            style_figure(fig_channel_change, title="Impacto por canal", height=370)
            fig_channel_change.update_yaxes(tickprefix="USD ", tickformat=",.0f")
            show_chart(fig_channel_change, "brand_change_channel")

        st.dataframe(
            change_summary.rename(
                columns={
                    "CambioMarca": "Periodo del proveedor",
                    "Venta": "Ventas",
                    "Utilidad": "Utilidad",
                    "Unidades": "Unidades",
                    "Registros": "Registros",
                    "PrecioPromedio": "Precio promedio",
                    "Margen": "Margen",
                    "UnidadesPromedio": "Unidades promedio",
                    "UnidadesMensualesPromedio": "Unidades mensuales promedio",
                    "VentasMensualesPromedio": "Ventas mensuales promedio",
                    "Meses": "Meses analizados",
                }
            ).style.format(
                {
                    "Ventas": "USD {:,.2f}",
                    "Utilidad": "USD {:,.2f}",
                    "Unidades": "{:,.0f}",
                    "Registros": "{:,.0f}",
                    "Precio promedio": "USD {:,.2f}",
                    "Margen": "{:.2%}",
                    "Unidades promedio": "{:,.2f}",
                    "Unidades mensuales promedio": "{:,.0f}",
                    "Ventas mensuales promedio": "USD {:,.2f}",
                    "Meses analizados": "{:,.0f}",
                }
            ),
            width="stretch",
            hide_index=True,
        )


# -----------------------------------------------------------------------------
# -----------------------------------------------------------------------------
# 7. Animación comercial
# -----------------------------------------------------------------------------
with tabs[6]:
    st.markdown('<div class="section-title">Evolución animada del portafolio</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Observe mes a mes cómo se desplazan ventas, margen y volumen por producto.</div>',
        unsafe_allow_html=True,
    )

    animation_df = (
        filtered_df.groupby(["Periodo", "Producto", "Categoria"], as_index=False)
        .agg(Venta=("Venta", "sum"), Utilidad=("Utilidad", "sum"), Unidades=("Unidades", "sum"))
    )
    animation_df["Margen"] = np.where(
        animation_df["Venta"] > 0,
        animation_df["Utilidad"] / animation_df["Venta"],
        0,
    )
    animation_df["PeriodoAnimacion"] = animation_df["Periodo"].dt.strftime("%Y-%m")
    animation_df["PeriodoTexto"] = animation_df["Periodo"].dt.strftime("%b %Y")

    if animation_df.empty:
        st.info("No hay datos suficientes para construir la animación con los segmentadores actuales.")
    else:
        max_sales = max(float(animation_df["Venta"].max()) * 1.12, 1)
        min_margin = min(float(animation_df["Margen"].min()) - 0.04, 0)
        max_margin = max(float(animation_df["Margen"].max()) + 0.04, 0.1)
        fig_animation = px.scatter(
            animation_df,
            x="Venta",
            y="Margen",
            size="Unidades",
            color="Categoria",
            hover_name="Producto",
            animation_frame="PeriodoAnimacion",
            animation_group="Producto",
            size_max=58,
            range_x=[0, max_sales],
            range_y=[min_margin, max_margin],
            color_discrete_sequence=DISCRETE_SEQUENCE,
            custom_data=["PeriodoTexto", "Utilidad", "Unidades"],
        )
        fig_animation.update_traces(
            hovertemplate=(
                "%{hovertext}<br>Periodo: %{customdata[0]}<br>"
                "Ventas: USD %{x:,.2f}<br>Margen: %{y:.1%}<br>"
                "Utilidad: USD %{customdata[1]:,.2f}<br>"
                "Unidades: %{customdata[2]:,.0f}<extra></extra>"
            )
        )
        style_figure(
            fig_animation,
            title="Ventas, margen y volumen por producto en el tiempo",
            height=560,
        )
        fig_animation.update_xaxes(tickprefix="USD ", tickformat=",.0f")
        fig_animation.update_yaxes(tickformat=".0%")
        fig_animation.update_layout(
            margin=dict(l=20, r=20, t=112, b=42),
            updatemenus=[
                {
                    "type": "buttons",
                    "showactive": False,
                    "direction": "left",
                    "x": 1,
                    "y": 1.2,
                    "xanchor": "right",
                    "yanchor": "bottom",
                    "pad": {"r": 0, "t": 0},
                    "buttons": [
                        {
                            "label": "Reproducir",
                            "method": "animate",
                            "args": [
                                None,
                                {
                                    "frame": {"duration": 700, "redraw": True},
                                    "transition": {"duration": 250},
                                    "fromcurrent": True,
                                },
                            ],
                        },
                        {
                            "label": "Pausar",
                            "method": "animate",
                            "args": [
                                [None],
                                {
                                    "frame": {"duration": 0, "redraw": False},
                                    "mode": "immediate",
                                    "transition": {"duration": 0},
                                },
                            ],
                        },
                    ],
                }
            ],
            sliders=[
                {
                    **fig_animation.layout.sliders[0].to_plotly_json(),
                    "currentvalue": {"prefix": "Mes: ", "font": {"size": 13}},
                }
            ] if fig_animation.layout.sliders else None,
        )
        show_chart(fig_animation, "commercial_animation")

        coffee_animation = animation_df[animation_df["Producto"].str.contains("Café Premium", case=False, na=False)]
        if not coffee_animation.empty:
            first_period = coffee_animation["Periodo"].min()
            last_period = coffee_animation["Periodo"].max()
            st.markdown(
                (
                    '<div class="insight-box">'
                    f"La serie animada sigue al Café Premium desde {first_period:%m/%Y} hasta {last_period:%m/%Y}. "
                    "El desplazamiento posterior a julio de 2025 evidencia menor volumen relativo y margen más presionado "
                    "frente al resto del portafolio."
                    "</div>"
                ),
                unsafe_allow_html=True,
            )


# -----------------------------------------------------------------------------
# 8. Detalle y exportación
# -----------------------------------------------------------------------------
with tabs[7]:
    st.markdown('<div class="section-title">Detalle de registros filtrados</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Consulte la información que alimenta los indicadores y descargue el resultado de los segmentadores.</div>',
        unsafe_allow_html=True,
    )

    current_profile = dataset_profile(filtered_df)
    profile_cols = st.columns(4)
    for idx, (label, value) in enumerate(current_profile.items()):
        profile_cols[idx % 4].metric(label, value)

    with st.expander("Ficha técnica y diccionario del dataset", expanded=False):
        st.markdown(
            (
                "La base activa contiene transacciones de ventas de SuperMarket Plus entre "
                f"{df['Fecha'].min():%d/%m/%Y} y {df['Fecha'].max():%d/%m/%Y}. "
                f"El Excel cargado tiene {number(len(df))} registros, {number(df['Producto'].nunique())} productos, "
                f"{number(df['Categoria'].nunique())} categorías, {number(df['Ciudad'].nunique())} ciudades, "
                f"{number(df['Tienda'].nunique())} tiendas, {number(df['Canal'].nunique())} canales y "
                f"{number(df['Segmento'].nunique())} segmentos."
            )
        )
        st.dataframe(categorical_resume(df), width="stretch", hide_index=True)
        dictionary_df = pd.DataFrame(DATA_DICTIONARY, columns=["Columna", "Descripción"])
        st.dataframe(dictionary_df, width="stretch", hide_index=True)

    visible_columns = [
        "Fecha", "Año", "Trimestre", "NombreMes", "Producto", "Marca", "CambioMarca",
        "Categoria", "Segmento", "Ciudad", "Region", "Tienda", "Canal", "Unidades",
        "PrecioUnitario", "DescuentoPct", "Venta", "CostoTotal", "Utilidad", "MargenPct",
        "Promocion",
    ]
    visible_columns.extend(
        [col for col in ["Proveedor", "OrigenProducto"] if col in filtered_df.columns]
    )
    detail_df = filtered_df[visible_columns].copy()
    detail_df["Fecha"] = detail_df["Fecha"].dt.date

    st.dataframe(
        detail_df,
        width="stretch",
        height=520,
        hide_index=True,
        column_config={
            "Fecha": st.column_config.DateColumn("Fecha", format="DD/MM/YYYY"),
            "PrecioUnitario": st.column_config.NumberColumn("Precio unitario", format="USD %.2f"),
            "DescuentoPct": st.column_config.NumberColumn("Descuento", format="percent"),
            "Venta": st.column_config.NumberColumn("Venta", format="USD %.2f"),
            "CostoTotal": st.column_config.NumberColumn("Costo total", format="USD %.2f"),
            "Utilidad": st.column_config.NumberColumn("Utilidad", format="USD %.2f"),
            "MargenPct": st.column_config.NumberColumn("Margen", format="percent"),
        },
    )

    csv_data = detail_df.to_csv(index=False).encode("utf-8-sig")
    excel_data = dataframe_to_excel(filtered_df)
    download_col1, download_col2, download_col3 = st.columns([1, 1, 2])
    with download_col1:
        st.download_button(
            "Descargar CSV",
            data=csv_data,
            file_name="ventas_filtradas.csv",
            mime="text/csv",
            width="stretch",
        )
    with download_col2:
        st.download_button(
            "Descargar Excel",
            data=excel_data,
            file_name="ventas_filtradas.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )
    with download_col3:
        st.markdown(
            f'<div class="small-note">La descarga contiene {number(len(filtered_df))} registros según la selección actual.</div>',
            unsafe_allow_html=True,
        )

st.markdown("---")
st.markdown(
    '<div class="small-note">SuperMarket Plus | Aplicación desarrollada con Streamlit, pandas y Plotly.</div>',
    unsafe_allow_html=True,
)

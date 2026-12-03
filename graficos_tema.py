import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------------
# 1. CONFIGURACIÓN DE LA PÁGINA (SIEMPRE PRIMERO)
# ---------------------------------------------------------
st.set_page_config(
    page_title="Monitoreo de Agua Potable",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# 2. ESTILOS CSS PARA TARJETAS (#A6C8E2) Y DISEÑO LIMPIO
# ---------------------------------------------------------
st.markdown("""
<style>
    .tarjeta-info {
        background-color: #A6C8E2;
        padding: 20px;
        border-radius: 12px;
        color: #0D2137;
        height: 100%;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.08);
        border-left: 6px solid #1B4965;
    }
    .tarjeta-info h4 {
        color: #081829;
        margin-top: 0;
        margin-bottom: 10px;
        font-size: 1.15rem;
        font-weight: 800;
    }
    .tarjeta-info ul {
        padding-left: 18px;
        margin: 0;
        font-size: 0.94rem;
        line-height: 1.45;
    }
    .tarjeta-info li {
        margin-bottom: 7px;
    }
    div[data-testid="stMetric"] {
        background-color: #F4F9FD;
        border: 1px solid #D6E6F2;
        border-left: 5px solid #2B6CB0;
        padding: 12px 16px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 3. TÍTULO Y 3 COLUMNAS CON TARJETAS #A6C8E2 (ARRIBA SIEMPRE)
# ---------------------------------------------------------
st.title("💧 Tablero de Gestión y Monitoreo de Agua Potable")
st.markdown("Análisis técnico, operativo y territorial de los sistemas de potabilización.")

col1, col2, col3 = st.columns(3, gap="medium")

with col1:
    st.markdown("""
    <div class="tarjeta-info">
        <h4>🌍 Seguimiento Ambiental y Territorial</h4>
        <ul>
            <li><b>Enfoque:</b> Sostenibilidad del recurso y equidad geográfica.</li>
            <li><b>Dato clave:</b> Georreferenciación exacta mediante código DANE (DIVIPOLA).</li>
            <li><b>Objetivo:</b> Identificar brechas regionales y evaluar la resiliencia de las plantas frente al cambio climático y la disponibilidad hídrica.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="tarjeta-info">
        <h4>⚙️ Operación de Sistemas e Infraestructura</h4>
        <ul>
            <li><b>Enfoque:</b> Desempeño técnico y capacidad instalada.</li>
            <li><b>Dato clave:</b> Relación entre Volumen Tratado (<i>m³</i>) y Caudal de Diseño (<i>l/s</i>).</li>
            <li><b>Objetivo:</b> Detectar plantas subutilizadas o sistemas operando al límite de su capacidad frente al crecimiento poblacional.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="tarjeta-info">
        <h4>🧪 Evaluación de la Calidad y Cumplimiento</h4>
        <ul>
            <li><b>Enfoque:</b> Seguridad sanitaria y control institucional.</li>
            <li><b>Dato clave:</b> Trazabilidad por operador mediante ID Prestador y sistema específico.</li>
            <li><b>Objetivo:</b> Garantizar que el agua captada cumpla estándares de potabilización para proteger la salud pública.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ---------------------------------------------------------
# 4. CARGA Y LIMPIEZA DE DATOS
# ---------------------------------------------------------
@st.cache_data
def cargar_datos():
    # =========================================================================
    # IMPORTANTE: Si vas a cargar tu CSV o Excel real, descomenta la línea
    # correspondiente y borra el bloque de 'datos_prueba':
    # df = pd.read_csv("tu_archivo.csv")
    # df = pd.read_excel("tu_archivo.xlsx")
    # =========================================================================
    datos_prueba = {
        "ID prestador": ["PR-101", "PR-102", "PR-103", "PR-104", "PR-105", "PR-101", "PR-106", "PR-107"],
        "prestador": [
            "EPM E.S.P.", "Acueducto de Bogotá", "EMCALI E.I.C.E.", "Triple A S.A.",
            "Aguas Regionales EPM", "EPM E.S.P.", "Aguas de Manizales", "Empopasto S.A."
        ],
        "volumen tratado": [450000.0, 980000.0, 620000.0, 510000.0, 145000.0, 85000.0, 230000.0, 195000.0],
        "codigo dane": ["05001", "11001", "76001", "08001", "05045", "05310", "17001", "52001"],
        "departamento": [
            "Antioquia", "Bogotá D.C.", "Valle del Cauca", "Atlántico",
            "Antioquia", "Antioquia", "Caldas", "Nariño"
        ],
        "municipio": [
            "Medellín", "Bogotá", "Cali", "Barranquilla",
            "Apartadó", "Gómez Plata", "Manizales", "Pasto"
        ],
        "nombre del sistema potable": [
            "PTAP Manantiales", "PTAP Tibitoc", "PTAP Puerto Mallarino", "PTAP Las Flores",
            "PTAP Apartadó", "PTAP Gómez Plata", "PTAP Luis Prieto Gómez", "PTAP Centenario"
        ],
        "caudal de diseño": [6500.0, 10500.0, 6600.0, 5200.0, 420.0, 180.0, 980.0, 750.0]
    }
    return pd.DataFrame(datos_prueba)

df = cargar_datos()

# Normalizar nombres de columnas (elimina espacios accidentales al inicio/fin)
df.columns = df.columns.str.strip()

# Asegurar tipos de datos correctos para evitar cualquier error de ejecución
for col_texto in ["ID prestador", "prestador", "codigo dane", "departamento", "municipio", "nombre del sistema potable"]:
    if col_texto in df.columns:
        df[col_texto] = df[col_texto].astype(str).str.strip()

for col_num in ["volumen tratado", "caudal de diseño"]:
    if col_num in df.columns:
        df[col_num] = pd.to_numeric(df[col_num], errors="coerce").fillna(0.0)

# ---------------------------------------------------------
# 5. FILTROS EN LA BARRA LATERAL IZQUIERDA (8 FILTROS)
# ---------------------------------------------------------
st.sidebar.header("🔍 Filtros de Búsqueda")
st.sidebar.caption("Filtra los indicadores y gráficas de la pantalla principal.")

f_id_prestador = st.sidebar.multiselect(
    "ID Prestador",
    options=sorted(df["ID prestador"].unique())
)

f_prestador = st.sidebar.multiselect(
    "Prestador",
    options=sorted(df["prestador"].unique())
)

f_depto = st.sidebar.multiselect(
    "Departamento",
    options=sorted(df["departamento"].unique())
)

f_muni = st.sidebar.multiselect(
    "Municipio",
    options=sorted(df["municipio"].unique())
)

f_dane = st.sidebar.multiselect(
    "Código DANE (DIVIPOLA)",
    options=sorted(df["codigo dane"].unique())
)

f_sistema = st.sidebar.multiselect(
    "Nombre del Sistema Potable",
    options=sorted(df["nombre del sistema potable"].unique())
)

st.sidebar.markdown("---")
st.sidebar.subheader("📏 Rangos Técnicos")

# Slider seguro para Volumen Tratado
v_min, v_max = float(df["volumen tratado"].min()), float(df["volumen tratado"].max())
if v_min < v_max:
    rango_vol = st.sidebar.slider(
        "Volumen Tratado (m³)",
        min_value=v_min,
        max_value=v_max,
        value=(v_min, v_max)
    )
else:
    rango_vol = (v_min, v_max)
    st.sidebar.write(f"Volumen Tratado: {v_min:,.1f} m³")

# Slider seguro para Caudal de Diseño
c_min, c_max = float(df["caudal de diseño"].min()), float(df["caudal de diseño"].max())
if c_min < c_max:
    rango_cau = st.sidebar.slider(
        "Caudal de Diseño (l/s)",
        min_value=c_min,
        max_value=c_max,
        value=(c_min, c_max)
    )
else:
    rango_cau = (c_min, c_max)
    st.sidebar.write(f"Caudal de Diseño: {c_min:,.1f} l/s")

# Filtrado dinámico
df_filtrado = df.copy()
if f_id_prestador:
    df_filtrado = df_filtrado[df_filtrado["ID prestador"].isin(f_id_prestador)]
if f_prestador:
    df_filtrado = df_filtrado[df_filtrado["prestador"].isin(f_prestador)]
if f_depto:
    df_filtrado = df_filtrado[df_filtrado["departamento"].isin(f_depto)]
if f_muni:
    df_filtrado = df_filtrado[df_filtrado["municipio"].isin(f_muni)]
if f_dane:
    df_filtrado = df_filtrado[df_filtrado["codigo dane"].isin(f_dane)]
if f_sistema:
    df_filtrado = df_filtrado[df_filtrado["nombre del sistema potable"].isin(f_sistema)]

df_filtrado = df_filtrado[
    (df_filtrado["volumen tratado"].between(rango_vol[0], rango_vol[1])) &
    (df_filtrado["caudal de diseño"].between(rango_cau[0], rango_cau[1]))
]

# ---------------------------------------------------------
# 6. INDICADORES KPI EN LA PANTALLA PRINCIPAL
# ---------------------------------------------------------
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Sistemas Potables", f"{df_filtrado['nombre del sistema potable'].nunique():,}")
kpi2.metric("Prestadores", f"{df_filtrado['ID prestador'].nunique():,}")
kpi3.metric("Volumen Total Tratado", f"{df_filtrado['volumen tratado'].sum():,.0f} m³")
kpi4.metric("Caudal de Diseño Total", f"{df_filtrado['caudal de diseño'].sum():,.1f} l/s")

st.markdown("---")

# ---------------------------------------------------------
# 7. GRÁFICAS EN LA PANTALLA PRINCIPAL
# ---------------------------------------------------------
if df_filtrado.empty:
    st.warning("⚠️ No hay datos para los filtros seleccionados. Quita alguno de los filtros en la izquierda.")
else:
    # Fila 1: 2 Gráficas
    g1, g2 = st.columns(2)

    with g1:
        st.subheader("📊 Volumen Tratado por Sistema Potable")
        df_top = df_filtrado.sort_values("volumen tratado", ascending=True).tail(15)
        fig_bar = px.bar(
            df_top,
            x="volumen tratado",
            y="nombre del sistema potable",
            color="departamento",
            orientation="h",
            text_auto=".2s",
            hover_data=["ID prestador", "prestador", "municipio", "codigo dane", "caudal de diseño"],
            labels={
                "volumen tratado": "Volumen Tratado (m³)",
                "nombre del sistema potable": "Sistema Potable",
                "departamento": "Departamento"
            },
            color_discrete_sequence=px.colors.qualitative.Prism
        )
        fig_bar.update_layout(height=420, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_bar, use_container_width=True)

    with g2:
        st.subheader("⚙️ Relación Caudal de Diseño vs. Volumen Tratado")
        fig_scatter = px.scatter(
            df_filtrado,
            x="caudal de diseño",
            y="volumen tratado",
            size="volumen tratado",
            color="prestador",
            hover_name="nombre del sistema potable",
            hover_data=["ID prestador", "departamento", "municipio", "codigo dane"],
            labels={
                "caudal de diseño": "Caudal de Diseño (l/s)",
                "volumen tratado": "Volumen Tratado (m³)",
                "prestador": "Prestador"
            },
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        fig_scatter.update_layout(height=420, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_scatter, use_container_width=True)

    # Fila 2: 2 Gráficas
    g3, g4 = st.columns(2)

    with g3:
        st.subheader("🗺️ Distribución Geográfica (Depto → Municipio → Sistema)")
        fig_tree = px.treemap(
            df_filtrado,
            path=[px.Constant("Total"), "departamento", "municipio", "nombre del sistema potable"],
            values="volumen tratado",
            color="caudal de diseño",
            color_continuous_scale="Blues",
            hover_data=["codigo dane", "ID prestador", "prestador"],
            labels={
                "volumen tratado": "Volumen Tratado (m³)",
                "caudal de diseño": "Caudal Diseño (l/s)"
            }
        )
        fig_tree.update_layout(height=420, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_tree, use_container_width=True)

    with g4:
        st.subheader("🏢 Caudal de Diseño por Prestador")
        df_agrupado = df_filtrado.groupby(["ID prestador", "prestador"], as_index=False).agg({
            "caudal de diseño": "sum",
            "volumen tratado": "sum"
        })
        fig_pie = px.pie(
            df_agrupado,
            values="caudal de diseño",
            names="prestador",
            hole=0.45,
            hover_data=["ID prestador", "volumen tratado"],
            color_discrete_sequence=px.colors.sequential.Blues_r
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent+label")
        fig_pie.update_layout(height=420, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_pie, use_container_width=True)

    # ---------------------------------------------------------
    # 8. TABLA DETALLADA EN LA PANTALLA PRINCIPAL
    # ---------------------------------------------------------
    st.subheader("📋 Registro Detallado de Sistemas")
    st.dataframe(
        df_filtrado[
            [
                "ID prestador",
                "prestador",
                "codigo dane",
                "departamento",
                "municipio",
                "nombre del sistema potable",
                "volumen tratado",
                "caudal de diseño",
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Gestión y Monitoreo de Tratamiento de Aguas",
    page_icon="💧",
    layout="wide",
)

CSV_URL = (
    "https://raw.githubusercontent.com/ospinagrandaxiomara-jpg/proyecto-/"
    "refs/heads/main/Tratamiento_de_Aguas_20261127.csv"
)

PALETA_AGUA = ["#005A9C", "#60C1E5", "#1B365D", "#2A9D8F", "#48CAE4", "#0077B6"]

CANDIDATOS_PROGRAMA = [
    "PROGRAMA",
    "NOMBRE PROGRAMA",
    "PROGRAMA ACADEMICO",
    "PROGRAMA ACADÉMICO",
    "PROGRAMA DE TRATAMIENTO",
    "TIPO DE PROGRAMA",
]


@st.cache_data(show_spinner="Cargando datos de monitoreo...")
def cargar_datos(url: str) -> pd.DataFrame:
  df = pd.read_csv(url)
  df.columns = [str(col).strip() for col in df.columns]

  for col in df.columns:
    if df[col].dtype == "object":
      limpio_texto = df[col].astype(str).str.strip()
      limpio_texto = limpio_texto.where(
          ~limpio_texto.isin(["nan", "None", ""]), pd.NA
      )
      df[col] = limpio_texto

      # Intentar conversión numérica solo si parece métrica/valor
      limpio_num = (
          limpio_texto.dropna()
          .str.replace(",", ".", regex=False)
          .str.replace("%", "", regex=False)
      )
      convertido = pd.to_numeric(limpio_num, errors="coerce")
      if len(limpio_num) > 0 and convertido.notna().sum() > len(limpio_num) * 0.75:
        serie_num = pd.Series(pd.NA, index=df.index, dtype="float64")
        serie_num.loc[convertido.index] = convertido.values
        df[col] = serie_num

  return df


def detectar_columna_programa(
    df: pd.DataFrame, columnas_categoricas: list[str], col_categoria: str
) -> str | None:
  norm_map = {c.strip().upper(): c for c in df.columns}
  for cand in CANDIDATOS_PROGRAMA:
    if cand in norm_map and norm_map[cand] != col_categoria:
      return norm_map[cand]

  for c in df.columns:
    if "PROGRAMA" in c.strip().upper() and c != col_categoria:
      return c

  # Si no hay columna llamada "Programa", usar otra columna categórica distinta
  otras_cats = [c for c in columnas_categoricas if c != col_categoria]
  return otras_cats[0] if otras_cats else None


def estilizar_barras(fig, titulo: str, eje_y: str, alto: int = 460):
  fig.update_layout(
      title={"text": titulo, "font": {"size": 19, "color": "#1B365D"}},
      height=alto,
      paper_bgcolor="#FFFFFF",
      plot_bgcolor="#FFFFFF",
      font={"size": 13, "color": "#1B365D"},
      margin={"l": 65, "r": 40, "t": 70, "b": 70},
      showlegend=False,
  )
  fig.update_traces(
      texttemplate="%{y:,.2f}",
      textposition="outside",
      cliponaxis=False,
      marker_line_width=0,
  )
  fig.update_xaxes(
      title_font={"size": 14, "color": "#1B365D"},
      tickfont={"size": 12},
      showgrid=False,
  )
  fig.update_yaxes(
      title=eje_y,
      title_font={"size": 14, "color": "#1B365D"},
      tickfont={"size": 12},
      showgrid=True,
      gridcolor="#E6EEF2",
  )
  return fig


def estilizar_circular(fig, titulo: str, alto: int = 560):
  fig.update_layout(
      title={"text": titulo, "font": {"size": 21, "color": "#1B365D"}},
      height=alto,
      paper_bgcolor="#FFFFFF",
      font={"size": 14, "color": "#1B365D"},
      margin={"l": 40, "r": 40, "t": 80, "b": 40},
      legend={"font": {"size": 14}},
  )
  fig.update_traces(
      textposition="inside",
      textinfo="percent+label+value",
      textfont={"size": 13},
      pull=[0.02] * 20,
  )
  return fig


def render_encabezado_y_pilares():
  st.markdown(
      """
      <div class="encabezado-principal">
          <h1 class="titulo-app">💧 GESTION Y MONITOREO DE TRATAMIENTO DE AGUAS</h1>
          <p class="subtitulo-app">• Sistema de Análisis y Control del Tratamiento de Aguas</p>
          <p class="subencabezado-app">• 🌿 Seguimiento ambiental, ⚙️ operación de sistemas y 🧪 evaluación de la calidad del recurso hídrico</p>
          <hr class="divisor-azul">
      </div>
      """,
      unsafe_allow_html=True,
  )

  col1, col2 = st.columns(2, gap="medium")
  with col1:
    st.markdown(
        """
        <div class="tarjeta-agua">
            <h3 class="tarjeta-titulo">• 🌿 Sostenibilidad</h3>
            <p class="tarjeta-texto">
                Promover el uso responsable del recurso hídrico y la eficiencia de los sistemas de tratamiento para reducir el impacto ambiental en fuentes receptoras y comunidades
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
  with col2:
    st.markdown(
        """
        <div class="tarjeta-agua">
            <h3 class="tarjeta-titulo">• ⚙️ Eficiencia</h3>
            <p class="tarjeta-texto">
                Evaluar el desempeño operativo y la capacidad de remoción de contaminantes en los procesos de tratamiento para asegurar resultados confiables y normativos.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_seccion_graficos_por_categoria(
    df_filtrado: pd.DataFrame,
    col_categoria: str,
    col_programa: str | None,
    columnas_numericas: list[str],
):
  st.markdown(
      """
      <h2 class="encabezado-seccion">• 📈 Gráfico por Cada Categoría</h2>
      <p class="subencabezado-grafico">• 📊 Desglose visual individual por categoría activa</p>
      """,
      unsafe_allow_html=True,
  )

  categorias_presentes = sorted(
      df_filtrado[col_categoria].fillna("Sin dato").astype(str).unique().tolist()
  )
  if not categorias_presentes:
    st.info("No hay categorías disponibles en los datos filtrados.")
    return

  c1, c2 = st.columns(2)
  with c1:
    opciones_metrica = ["Conteo de registros"] + [
        f"Promedio de {c}" for c in columnas_numericas
    ]
    metrica_sel = st.selectbox(
        "Métrica de cada gráfico:",
        options=opciones_metrica,
        key="metrica_por_categoria",
    )
  with c2:
    eje_desglose = col_programa if col_programa else col_categoria
    st.caption(f"Desglose interno por: **{eje_desglose}**")

  df_work = df_filtrado.copy()
  df_work["_cat"] = df_work[col_categoria].fillna("Sin dato").astype(str)
  df_work["_sub"] = (
      df_work[col_programa].fillna("Sin dato").astype(str)
      if col_programa
      else df_work["_cat"]
  )

  for idx, cat_val in enumerate(categorias_presentes):
    sub_df = df_work[df_work["_cat"] == cat_val]

    if metrica_sel == "Conteo de registros":
      agg_df = (
          sub_df["_sub"]
          .value_counts()
          .rename_axis("_sub")
          .reset_index(name="Valor")
      )
      eje_y = "Cantidad de registros"
      titulo_graf = f"{col_categoria}: {cat_val} — Conteo por {eje_desglose}"
    else:
      num_col = metrica_sel.replace("Promedio de ", "", 1)
      agg_df = (
          sub_df.groupby("_sub", as_index=False, observed=False)[num_col]
          .mean()
          .rename(columns={num_col: "Valor"})
          .dropna(subset=["Valor"])
      )
      eje_y = f"Promedio de {num_col}"
      titulo_graf = f"{col_categoria}: {cat_val} — {eje_y} por {eje_desglose}"

    agg_df = agg_df.sort_values(by="Valor", ascending=False)

    st.markdown(f"### {cat_val} ({len(sub_df):,} registros)")
    if agg_df.empty:
      st.info(f"Sin datos válidos para graficar en '{cat_val}'.")
      continue

    fig = px.bar(
        agg_df,
        x="_sub",
        y="Valor",
        color="_sub",
        color_discrete_sequence=PALETA_AGUA,
    )
    fig = estilizar_barras(fig, titulo=titulo_graf, eje_y=eje_y, alto=440)
    st.plotly_chart(fig, use_container_width=True, key=f"graf_cat_{idx}_{cat_val}")


def render_seccion_barras(
    df_filtrado: pd.DataFrame,
    columnas_numericas: list[str],
    columnas_categoricas: list[str],
):
  st.markdown(
      """
      <h2 class="encabezado-seccion">• 📊 Indicadores Operativos y Calidad del Agua</h2>
      <p class="subencabezado-grafico">• 📈 Comparación General en Gráfico de Barras</p>
      """,
      unsafe_allow_html=True,
  )

  if not columnas_numericas:
    st.info("El archivo CSV no contiene columnas numéricas para graficar en barras.")
    return

  c_ctrl1, c_ctrl2, c_ctrl3 = st.columns(3)
  with c_ctrl1:
    var_bar = st.selectbox(
        "Indicador numérico:", options=columnas_numericas, key="var_bar"
    )
  with c_ctrl2:
    operacion_bar = st.selectbox(
        "Cálculo:",
        options=["Promedio", "Suma", "Máximo", "Mínimo"],
        key="operacion_bar",
    )
  with c_ctrl3:
    cat_bar = st.selectbox(
        "Agrupar por categoría:",
        options=columnas_categoricas if columnas_categoricas else ["Registro"],
        key="cat_bar",
    )

  if columnas_categoricas:
    agrupado = df_filtrado.groupby(cat_bar, dropna=False, observed=False)[var_bar]
    if operacion_bar == "Promedio":
      df_bar = agrupado.mean().reset_index()
    elif operacion_bar == "Suma":
      df_bar = agrupado.sum().reset_index()
    elif operacion_bar == "Máximo":
      df_bar = agrupado.max().reset_index()
    else:
      df_bar = agrupado.min().reset_index()

    df_bar[cat_bar] = df_bar[cat_bar].fillna("Sin dato").astype(str)
    df_bar = df_bar.sort_values(by=var_bar, ascending=False)

    fig_bar = px.bar(
        df_bar,
        x=cat_bar,
        y=var_bar,
        color=cat_bar,
        color_discrete_sequence=PALETA_AGUA,
    )
    titulo_bar = f"{operacion_bar} de {var_bar} por {cat_bar}"
  else:
    df_bar = df_filtrado[[var_bar]].dropna().head(20).reset_index()
    df_bar["Registro"] = "Fila " + df_bar["index"].astype(str)
    fig_bar = px.bar(
        df_bar,
        x="Registro",
        y=var_bar,
        color="Registro",
        color_discrete_sequence=PALETA_AGUA,
    )
    titulo_bar = f"{operacion_bar} de {var_bar} (primeros 20 registros)"

  fig_bar = estilizar_barras(
      fig_bar,
      titulo=titulo_bar,
      eje_y=f"{operacion_bar} de {var_bar}",
      alto=560,
  )
  st.plotly_chart(fig_bar, use_container_width=True, key="graf_barras_general")


def render_seccion_circular(
    df_filtrado: pd.DataFrame,
    columnas_numericas: list[str],
    columnas_categoricas: list[str],
):
  st.markdown(
      """
      <h2 class="encabezado-seccion">• 🥧 Distribución Porcentual y Composición</h2>
      <p class="subencabezado-grafico">• 🔵 Gráfico Circular de Participación</p>
      """,
      unsafe_allow_html=True,
  )

  if not columnas_categoricas:
    st.info(
        "El archivo CSV no contiene columnas categóricas para el gráfico circular."
    )
    return

  p_ctrl1, p_ctrl2 = st.columns(2)
  with p_ctrl1:
    cat_pie = st.selectbox(
        "Variable categórica:",
        options=columnas_categoricas,
        key="cat_pie",
    )
  with p_ctrl2:
    opciones_pie = ["Conteo de registros"] + [
        f"Suma de {c}" for c in columnas_numericas
    ]
    medida_pie = st.selectbox(
        "Magnitud del gráfico circular:",
        options=opciones_pie,
        key="medida_pie",
    )

  serie_cat = df_filtrado[cat_pie].fillna("Sin dato").astype(str)
  if medida_pie == "Conteo de registros":
    df_pie = serie_cat.value_counts().reset_index()
    df_pie.columns = [cat_pie, "Valor"]
    titulo_pie = f"Participación de {cat_pie} (Conteo de registros)"
  else:
    col_num_pie = medida_pie.replace("Suma de ", "", 1)
    df_pie = (
        df_filtrado.assign(_cat=serie_cat)
        .groupby("_cat", as_index=False, observed=False)[col_num_pie]
        .sum()
        .rename(columns={"_cat": cat_pie, col_num_pie: "Valor"})
    )
    titulo_pie = f"Participación de {cat_pie} según {medida_pie}"

  df_pie = df_pie[df_pie["Valor"] > 0]

  if not df_pie.empty:
    fig_pie = px.pie(
        df_pie,
        names=cat_pie,
        values="Valor",
        hole=0.32,
        color_discrete_sequence=PALETA_AGUA,
    )
    fig_pie = estilizar_circular(fig_pie, titulo=titulo_pie, alto=560)
    st.plotly_chart(fig_pie, use_container_width=True, key="graf_circular_general")
  else:
    st.info(
        "No hay valores positivos para mostrar en el gráfico circular con la selección actual."
    )


def render_seccion_datos(df_filtrado: pd.DataFrame):
  st.markdown(
      """
      <h2 class="encabezado-seccion">• 📋 Datos del Monitoreo</h2>
      <p class="subencabezado-grafico">• 🔒 Tabla Oculta por Defecto y Descarga</p>
      """,
      unsafe_allow_html=True,
  )

  m1, m2, m3 = st.columns(3)
  m1.metric("Registros filtrados", f"{len(df_filtrado):,}")
  m2.metric("Columnas disponibles", len(df_filtrado.columns))
  m3.metric("Celdas con datos completos", f"{int(df_filtrado.notna().sum().sum()):,}")

  # Tabla oculta por defecto: requiere activar el interruptor o expandir el bloque
  mostrar_tabla = st.toggle("Mostrar tabla de datos filtrados", value=False)
  if mostrar_tabla:
    with st.expander("Registros filtrados", expanded=True):
      st.dataframe(df_filtrado, use_container_width=True, height=450)
      csv_descarga = df_filtrado.to_csv(index=False).encode("utf-8")
      st.download_button(
          label="⬇️ Descargar datos filtrados (CSV)",
          data=csv_descarga,
          file_name="Tratamiento_de_Aguas_filtrado.csv",
          mime="text/csv",
      )


# ==========================================
# ESTILOS GLOBALES
# ==========================================
st.markdown(
    """
    <style>
        .stApp {
            background-color: #FFF5F5;
        }
        [data-testid="stSidebar"] {
            background-color: #EEF7FA;
        }
        .encabezado-principal {
            margin-bottom: 1.5rem;
        }
        .titulo-app {
            color: #1B365D;
            font-weight: 700;
            margin-bottom: 0.2rem;
            line-height: 1.2;
        }
        .subtitulo-app {
            color: #005A9C;
            font-size: 1.25rem;
            font-weight: 500;
            margin-top: 0;
            margin-bottom: 0.5rem;
        }
        .subencabezado-app {
            color: #60C1E5;
            font-size: 1.05rem;
            font-weight: 500;
            margin-top: 0;
        }
        .divisor-azul {
            border: none;
            border-top: 2px solid #005A9C;
            margin-top: 0.8rem;
            opacity: 0.3;
        }
        .tarjeta-agua {
            background-color: #A0E0EF;
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            border-left: 5px solid #005A9C;
            height: 100%;
            box-sizing: border-box;
        }
        .tarjeta-titulo {
            color: #1B365D;
            font-weight: 700;
            margin-top: 0;
            margin-bottom: 0.5rem;
        }
        .tarjeta-texto {
            color: #0F2942;
            font-size: 1rem;
            line-height: 1.5;
            margin-bottom: 0;
        }
        .encabezado-seccion {
            color: #1B365D;
            font-weight: 700;
            margin-top: 2.2rem;
            margin-bottom: 0.75rem;
        }
        .subencabezado-grafico {
            color: #005A9C;
            font-size: 1.2rem;
            font-weight: 600;
            margin-top: 1.2rem;
            margin-bottom: 0.4rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# CARGA DE DATOS
# ==========================================
try:
  df = cargar_datos(CSV_URL)
except Exception as e:
  st.error(f"Error al cargar el CSV desde GitHub: {e}")
  st.stop()

if df.empty:
  st.warning("El archivo CSV está vacío.")
  st.stop()

columnas_numericas = df.select_dtypes(include="number").columns.tolist()
columnas_categoricas = [
    c
    for c in df.select_dtypes(include=["object", "category", "bool"]).columns
    if 1 <= df[c].nunique(dropna=True) <= 80
]

# ==========================================
# MENÚ LATERAL IZQUIERDO (NAVEGACIÓN + FILTROS ENTRELAZADOS)
# ==========================================
st.sidebar.markdown("## • 🧭 Menú de Navegación")
seccion_activa = st.sidebar.radio(
    "Ir a sección:",
    options=[
        "• 🏠 Todo el Tablero",
        "• 📈 Gráficos por Categoría",
        "• 📊 Indicadores y Barras",
        "• 🥧 Distribución Circular",
        "• 📋 Datos y Descarga",
    ],
    key="menu_navegacion",
)

st.sidebar.markdown("---")
st.sidebar.markdown("## • 🎛️ Filtros Entrelazados")
st.sidebar.caption(f"Total de registros cargados: {len(df):,}")

if st.sidebar.button("🔄 Restablecer filtros", use_container_width=True):
  for k in ("col_cat_filtro", "vals_cat_filtro", "vals_prog_filtro"):
    st.session_state.pop(k, None)
  st.rerun()

df_filtrado = df.copy()
col_categoria_activa = None
col_programa_activo = None

if columnas_categoricas:
  col_categoria_activa = st.sidebar.selectbox(
      "Columna de categoría:",
      options=columnas_categoricas,
      key="col_cat_filtro",
  )

  col_programa_activo = detectar_columna_programa(
      df, columnas_categoricas, col_categoria_activa
  )

  df_base = df.copy()
  df_base["_cat"] = df_base[col_categoria_activa].fillna("Sin dato").astype(str)
  if col_programa_activo:
    df_base["_prog"] = (
        df_base[col_programa_activo].fillna("Sin dato").astype(str)
    )

  todas_cats = sorted(df_base["_cat"].unique().tolist())

  # Sincronizar selección previa de categorías
  cats_prev = st.session_state.get("vals_cat_filtro", todas_cats)
  cats_validas = [c for c in cats_prev if c in todas_cats]
  if not cats_validas:
    cats_validas = todas_cats

  # Opciones de programa entrelazadas con las categorías seleccionadas
  if col_programa_activo:
    progs_disponibles = sorted(
        df_base.loc[df_base["_cat"].isin(cats_validas), "_prog"]
        .unique()
        .tolist()
    )
    progs_prev = st.session_state.get("vals_prog_filtro", progs_disponibles)
    progs_validos = [p for p in progs_prev if p in progs_disponibles]
    if not progs_validos:
      progs_validos = progs_disponibles

    # Entrelazado inverso: categorías que tienen registros en los programas seleccionados
    cats_permitidas_por_prog = sorted(
        df_base.loc[df_base["_prog"].isin(progs_validos), "_cat"]
        .unique()
        .tolist()
    )
    cats_finales_opts = cats_permitidas_por_prog or todas_cats
    cats_validas = [c for c in cats_validas if c in cats_finales_opts]
    if not cats_validas:
      cats_validas = cats_finales_opts
  else:
    cats_finales_opts = todas_cats
    progs_disponibles = []
    progs_validos = []

  st.session_state["vals_cat_filtro"] = cats_validas
  if col_programa_activo:
    st.session_state["vals_prog_filtro"] = progs_validos

  cats_sel = st.sidebar.multiselect(
      f"Valores de {col_categoria_activa}:",
      options=cats_finales_opts,
      key="vals_cat_filtro",
  )
  cats_activas = cats_sel if cats_sel else cats_finales_opts

  if col_programa_activo:
    progs_opts_actuales = sorted(
        df_base.loc[df_base["_cat"].isin(cats_activas), "_prog"]
        .unique()
        .tolist()
    )
    st.session_state["vals_prog_filtro"] = [
        p
        for p in st.session_state.get("vals_prog_filtro", progs_opts_actuales)
        if p in progs_opts_actuales
    ] or progs_opts_actuales

    progs_sel = st.sidebar.multiselect(
        f"Programa ({col_programa_activo}):",
        options=progs_opts_actuales,
        key="vals_prog_filtro",
    )
    progs_activos = progs_sel if progs_sel else progs_opts_actuales

    mask = df_base["_cat"].isin(cats_activas) & df_base["_prog"].isin(
        progs_activos
    )
    df_filtrado = df.loc[mask].copy()
  else:
    mask = df_base["_cat"].isin(cats_activas)
    df_filtrado = df.loc[mask].copy()
else:
  st.sidebar.info("No hay columnas categóricas para filtrar.")

# ==========================================
# RENDERIZADO SEGÚN EL MENÚ IZQUIERDO
# ==========================================
render_encabezado_y_pilares()

if df_filtrado.empty:
  st.warning(
      "No hay registros que coincidan con los filtros seleccionados en la"
      " barra lateral."
  )
  st.stop()

if seccion_activa == "• 🏠 Todo el Tablero":
  render_seccion_graficos_por_categoria(
      df_filtrado,
      col_categoria_activa or columnas_categoricas[0],
      col_programa_activo,
      columnas_numericas,
  )
  render_seccion_barras(
      df_filtrado, columnas_numericas, columnas_categoricas
  )
  render_seccion_circular(
      df_filtrado, columnas_numericas, columnas_categoricas
  )
  render_seccion_datos(df_filtrado)
elif seccion_activa == "• 📈 Gráficos por Categoría":
  render_seccion_graficos_por_categoria(
      df_filtrado,
      col_categoria_activa or columnas_categoricas[0],
      col_programa_activo,
      columnas_numericas,
  )
elif seccion_activa == "• 📊 Indicadores y Barras":
  render_seccion_barras(
      df_filtrado, columnas_numericas, columnas_categoricas
  )
elif seccion_activa == "• 🥧 Distribución Circular":
  render_seccion_circular(
      df_filtrado, columnas_numericas, columnas_categoricas
  )
elif seccion_activa == "• 📋 Datos y Descarga":
  render_seccion_datos(df_filtrado)
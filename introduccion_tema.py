import streamlit as st

st.set_page_config(
    page_title="Gestión y Monitoreo de Tratamiento de Aguas",
    page_icon="💧",
    layout="wide",
)

# Fondo de la aplicación en #FFF5F5
st.markdown(
    """
    <style>
        .stApp {
            background-color: #FFF5F5;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Encabezado principal (Título y Subtítulo)
st.markdown(
    """
    <div style="margin-bottom: 1.5rem;">
        <h1 style="color: #1B365D; font-weight: 700; margin-bottom: 0.2rem; line-height: 1.2;">
            GESTION Y MONITOREO DE TRATAMIENTO DE AGUAS
        </h1>
        <p style="color: #005A9C; font-size: 1.25rem; font-weight: 500; margin-top: 0; margin-bottom: 0.5rem;">
            sistema de Análisis y Control del Tratamiento de Aguas
        </p>
        <p style="color: #60C1E5; font-size: 1.05rem; font-weight: 500; margin-top: 0;">
            • 🌿 Seguimiento ambiental, ⚙️ operación de sistemas y 🧪 evaluación de la calidad del recurso hídrico 💧
        </p>
        <hr style="border: none; border-top: 2px solid #005A9C; margin-top: 0.8rem; opacity: 0.3;">
    </div>
    """,
    unsafe_allow_html=True,
)

# Tarjetas en dos columnas
col1, col2 = st.columns(2, gap="medium")

with col1:
  st.markdown(
      """
        <div style="
            background-color: #A0E0EF;
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            border-left: 5px solid #005A9C;
            height: 100%;
            box-sizing: border-box;
        ">
            <h3 style="color: #1B365D; font-weight: 700; margin-top: 0; margin-bottom: 0.5rem;">
                Sostenibilidad
            </h3>
            <p style="color: #0F2942; font-size: 1rem; line-height: 1.5; margin-bottom: 0;">
                Promover el uso responsable del recurso hídrico y la eficiencia de los sistemas de tratamiento para reducir el impacto ambiental en fuentes receptoras y comunidades
            </p>
        </div>
        """,
      unsafe_allow_html=True,
  )

with col2:
  st.markdown(
      """
        <div style="
            background-color: #A0E0EF;
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            border-left: 5px solid #005A9C;
            height: 100%;
            box-sizing: border-box;
        ">
            <h3 style="color: #1B365D; font-weight: 700; margin-top: 0; margin-bottom: 0.5rem;">
                Eficiencia
            </h3>
            <p style="color: #0F2942; font-size: 1rem; line-height: 1.5; margin-bottom: 0;">
                Evaluar el desempeño operativo y la capacidad de remoción de contaminantes en los procesos de tratamiento para asegurar resultados confiables y normativos.
            </p>
        </div>
        """,
      unsafe_allow_html=True,
  )
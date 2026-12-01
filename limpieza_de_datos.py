import pandas as pd
import streamlit as st

st.title("Limpieza de Datos")

ruta = "https://raw.githubusercontent.com/ospinagrandaxiomara-jpg/proyecto-/refs/heads/main/Tratamiento_de_Aguas_20261127.csv"
df = pd.read_csv(ruta)

st.write(df)

# 1. Columnas del dataset
st.subheader("1. Columnas del dataset")
st.write(df.columns)

# 2. Valores nulos por columna
st.subheader("2. Valores nulos por columna")

nulos = df.isnull().sum().reset_index()
nulos.columns = ["Columna", "Valores nulos"]

st.dataframe(nulos, use_container_width=True, hide_index=True)

# 3. Dimensiones del dataset
st.subheader("3. Dimensiones del dataset")

filas, columnas = df.shape

c1, c2 = st.columns(2)
c1.metric("Filas", filas)
c2.metric("Columnas", columnas)

# Cambiar las columnas a minúsculas y sin espacios
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# 4. Columnas después de la limpieza
st.subheader("4. Columnas del dataset después de la limpieza")
st.write(df.columns)

# Eliminar filas y columnas completamente nulas
df.dropna(axis=0, how="all", inplace=True)
df.dropna(axis=1, how="all", inplace=True)

# 5. Dimensiones nuevas
st.subheader("5. Dimensiones del dataset nuevas")

filas, columnas = df.shape

c1, c2 = st.columns(2)
c1.metric("Filas", filas)
c2.metric("Columnas", columnas)

# Eliminar una columna específica
df.drop(columns=["volumen_tratado_(m³)"], inplace=True)

# 6. Dataset con limpieza parcial
st.subheader("6. Dataset limpieza parcial")
st.write(df)
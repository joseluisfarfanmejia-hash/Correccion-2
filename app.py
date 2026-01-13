import streamlit as st
import pandas as pd
from datetime import datetime

# -------------------------------------------------
# CONFIGURACIÓN
# -------------------------------------------------
DATA_ORIGEN = "DATA 2023.xlsx"

st.set_page_config(
    page_title="CMMS Flota Frigorífica",
    page_icon="❄️",
    layout="wide"
)

# -------------------------------------------------
# PROCESAR DATA REAL A CMMS (VERSIÓN SEGURA)
# -------------------------------------------------
@st.cache_data
def generar_cmms():
    data = pd.read_excel(DATA_ORIGEN)

    # 🔹 LIMPIAR NOMBRES DE COLUMNAS
    data.columns = data.columns.str.strip()

    # 🔹 ASEGURAR COLUMNAS NUMÉRICAS
    data["N° VIAJE"] = pd.to_numeric(data["N° VIAJE"], errors="coerce").fillna(0)
    data["LEAD TIME"] = pd.to_numeric(data["LEAD TIME"], errors="coerce").fillna(0)

    # -------- VEHÍCULOS --------
    vehiculos = (
        data[["TRACTO", "MARCA"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    vehiculos["idVehiculo"] = vehiculos.index + 1

    # -------- EQUIPOS DE FRÍO --------
    equipos = (
        data[["FURGON", "TIPO", "TRACTO"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    equipos["idEquipo"] = equipos.index + 1

    equipos = equipos.merge(
        vehiculos,
        on="TRACTO",
        how="left"
    )

    # -------- HISTORIAL OPERATIVO --------
    historial = data[[
        "FECHA", "TRACTO", "FURGON",
        "N° VIAJE", "LEAD TIME",
        "OPERACION", "LUGAR", "CONDUCTOR"
    ]]

    # -------- ÓRDENES DE TRABAJO AUTOMÁTICAS --------
    ordenes = []
    for _, row in historial.iterrows():
        if row["N° VIAJE"] >= 3 or row["LEAD TIME"] >= 4:
            ordenes.append({
                "idOT": len(ordenes) + 1,
                "TRACTO": row["TRACTO"],
                "FURGON": row["FURGON"],
                "tipo": "Preventivo",
                "fecha": row["FECHA"],
                "motivo": "Alta exigencia operativa",
                "estado": "Cerrada"
            })

    ordenes_trabajo = pd.DataFrame(ordenes)

    # -------- REPUESTOS (SIMULACIÓN) --------
    repuestos = pd.DataFrame([
        {"idRepuesto": i, "nombre": f"Repuesto {i}", "stock": 20, "stockMinimo": 5}
        for i in range(1, 21)
    ])

    return vehiculos, equipos, historial, ordenes_trabajo, repuestos


vehiculos, equipos, historial, ordenes, repuestos = generar_cmms()

# -------------------------------------------------
# INTERFAZ STREAMLIT
# -------------------------------------------------
st.title("🚚❄️ CMMS – Gestión de Flota Frigorífica")

menu = st.sidebar.radio(
    "Menú",
    [
        "Dashboard",
        "Vehículos",
        "Equipos de Frío",
        "Historial Operativo",
        "Órdenes de Trabajo",
        "Repuestos"
    ]
)

# -------------------------------------------------
# DASHBOARD
# -------------------------------------------------
if menu == "Dashboard":
    col1, col2, col3 = st.columns(3)
    col1.metric("🚛 Vehículos", len(vehiculos))
    col2.metric("❄️ Equipos de Frío", len(equipos))
    col3.metric("🛠 Órdenes Preventivas", len(ordenes))

    if not ordenes.empty:
        st.subheader("Órdenes generadas")
        st.bar_chart(ordenes["tipo"].value_counts())

# -------------------------------------------------
# VEHÍCULOS
# -------------------------------------------------
elif menu == "Vehículos":
    st.subheader("🚛 Vehículos")
    st.dataframe(vehiculos, use_container_width=True)

# -------------------------------------------------
# EQUIPOS
# -------------------------------------------------
elif menu == "Equipos de Frío":
    st.subheader("❄️ Equipos de Frío")
    st.dataframe(equipos, use_container_width=True)

# -------------------------------------------------
# HISTORIAL
# -------------------------------------------------
elif menu == "Historial Operativo":
    st.subheader("📊 Historial Operativo")
    st.dataframe(historial, use_container_width=True)

# -------------------------------------------------
# ÓRDENES
# -------------------------------------------------
elif menu == "Órdenes de Trabajo":
    st.subheader("🛠 Órdenes de Trabajo Generadas")
    st.dataframe(ordenes, use_container_width=True)

# -------------------------------------------------
# REPUESTOS
# -------------------------------------------------
elif menu == "Repuestos":
    st.subheader("📦 Repuestos")
    st.dataframe(repuestos, use_container_width=True)

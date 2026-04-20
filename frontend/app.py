import time

import pandas as pd
import requests
import streamlit as st

API = "http://rest_api:5000"
WILDCARD_TOPIC = "campo/+/sensores"
TOPICS_ACTIVOS = [
    "campo/tomate/sensores",
    "campo/zanahoria/sensores",
    "campo/maiz/sensores",
]
ICONOS = {
    "tomate": "Tomate",
    "zanahoria": "Zanahoria",
    "maiz": "Maiz",
}


def request_json(path, timeout=3):
    try:
        r = requests.get(f"{API}{path}", timeout=timeout)
        if r.ok:
            return r.json()
    except requests.RequestException:
        return []
    return []


@st.cache_data(ttl=10)
def obtener_zonas():
    return request_json("/zonas")


def obtener_logs(path):
    data = request_json(path)
    if not data:
        return pd.DataFrame()

    df = pd.DataFrame(data)
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df.sort_values("timestamp", ascending=False)
    return df


def mostrar_metricas(df):
    c1, c2, c3 = st.columns(3)
    c1.metric("Temp promedio", f"{df['temperatura'].mean():.2f} C")
    c2.metric("Humedad promedio", f"{df['humedad'].mean():.2f}%")
    c3.metric("Lecturas", int(len(df)))


def mostrar_tabla(df):
    columnas = [
        "timestamp",
        "sensor_id",
        "zona",
        "temperatura",
        "humedad",
        "topic",
        "qos",
    ]
    visibles = [c for c in columnas if c in df.columns]
    st.dataframe(df[visibles], use_container_width=True)


def mostrar_grafico(df):
    plot_df = df.copy()
    if "timestamp" in plot_df.columns:
        plot_df = plot_df.sort_values("timestamp")
        plot_df = plot_df.set_index("timestamp")

    cols = [c for c in ["temperatura", "humedad"] if c in plot_df.columns]
    if cols:
        st.line_chart(plot_df[cols], use_container_width=True)


st.set_page_config(page_title="IoT Agricola - Dashboard por Zonas", layout="wide")
st.title("Dashboard IoT Agricola por Zonas")
st.caption("QoS 1 + Topics Jerarquicos + Wildcard MQTT")

st.sidebar.header("Configuracion MQTT")
st.sidebar.markdown("**Wildcard activo:** campo/+/sensores")
st.sidebar.markdown("**Topics activos:**")
for t in TOPICS_ACTIVOS:
    st.sidebar.write(f"- {t}")

auto = st.sidebar.toggle("Auto-actualizar cada 10s", value=False)
st.sidebar.caption("La cache de zonas se refresca cada 10 segundos.")

zonas = obtener_zonas()
tabs = st.tabs(["Todas las zonas"] + [f"{ICONOS.get(z, 'Zona')} {z.capitalize()}" for z in zonas])

with tabs[0]:
    st.subheader("Vista global")
    st.caption("Consulta: GET /logs")

    global_df = obtener_logs("/logs")
    if global_df.empty:
        st.info("Aun no hay lecturas en MongoDB.")
    else:
        mostrar_metricas(global_df)
        mostrar_tabla(global_df)

        if {"timestamp", "zona", "temperatura"}.issubset(global_df.columns):
            comp_df = global_df.sort_values("timestamp")
            st.subheader("Comparativo de temperatura por zona")
            pivot = comp_df.pivot_table(
                index="timestamp",
                columns="zona",
                values="temperatura",
                aggfunc="mean",
            )
            st.line_chart(pivot, use_container_width=True)

for idx, zona in enumerate(zonas, start=1):
    with tabs[idx]:
        st.subheader(f"Zona {zona.capitalize()}")
        st.caption(f"Topic esperado: campo/{zona}/sensores")
        st.caption("Consulta: GET /logs/<zona>")

        zona_df = obtener_logs(f"/logs/{zona}")
        if zona_df.empty:
            st.warning(f"No hay lecturas para la zona {zona}.")
            continue

        mostrar_metricas(zona_df)
        mostrar_tabla(zona_df)
        mostrar_grafico(zona_df)

if auto:
    time.sleep(10)
    st.rerun()

import streamlit as st
import pandas as pd
from datetime import datetime
import os

# Configuración de la página
st.set_page_config(page_title="Sistema de Digiturno Web", layout="wide")

# Inicializar estados de la aplicación (Base de datos en memoria)
if 'cola' not in st.session_state:
    st.session_state.cola = []
if 'contador' not in st.session_state:
    st.session_state.contador = 100
if 'historial' not in st.session_state:
    st.session_state.historial = []

# Título
st.title("🏥 Sistema de Gestión de Turnos Web")

# --- BARRA LATERAL (Generación de Turnos) ---
with st.sidebar:
    st.header("Generar Ticket")
    tipo = st.radio("Tipo de atención:", ["Normal", "Prioritario"])
    if st.button("Generar Nuevo Turno"):
        st.session_state.contador += 1
        prefijo = "P" if tipo == "Prioritario" else "N"
        nuevo_turno = f"{prefijo}-{st.session_state.contador}"
        
        # Prioridad: Los 'P' van al principio de la lista
        if tipo == "Prioritario":
            st.session_state.cola.insert(0, nuevo_turno)
        else:
            st.session_state.cola.append(nuevo_turno)
        st.success(f"Ticket {nuevo_turno} generado")

# --- CUERPO PRINCIPAL (Atención y Pantalla) ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("🕹️ Consola del Asesor")
    ventanilla = st.selectbox("Tu Ventanilla:", ["Módulo 1", "Módulo 2", "Módulo 3"])
    
    if st.button("LLAMAR SIGUIENTE", type="primary", use_container_width=True):
        if st.session_state.cola:
            turno_llamado = st.session_state.cola.pop(0)
            registro = {
                "Hora": datetime.now().strftime("%H:%M:%S"),
                "Turno": turno_llamado,
                "Ventanilla": ventanilla
            }
            st.session_state.historial.insert(0, registro)
            st.balloons() # Efecto visual de éxito
        else:
            st.warning("No hay turnos en espera.")

with col2:
    st.subheader("📺 Pantalla al Público")
    if st.session_state.historial:
        ultimo = st.session_state.historial[0]
        st.markdown(f"""
        <div style="background-color:#262730; padding:20px; border-radius:10px; text-align:center; border: 2px solid #ff4b4b;">
            <h1 style="color:white; font-size:50px;">TURNO: {ultimo['Turno']}</h1>
            <h2 style="color:#ff4b4b;">DIRÍJASE A: {ultimo['Ventanilla']}</h2>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Esperando primer turno...")

# --- TABLA DE REGISTROS ---
st.divider()
st.subheader("📊 Historial de Atención Hoy")
if st.session_state.historial:
    df = pd.DataFrame(st.session_state.historial)
    st.table(df)
    
    # Botón para descargar reporte
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("Descargar Reporte Excel (CSV)", csv, "reporte_turnos.csv", "text/csv")
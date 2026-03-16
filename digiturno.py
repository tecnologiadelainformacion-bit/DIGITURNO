import streamlit as st
from streamlit_gsheets import GSheetsConnection

# Conexión a la base de datos de Google
conn = st.connection("gsheets", type=GSheetsConnection)

# Lógica de sincronización
def obtener_turnos():
    return conn.read(worksheet="Hoja1")

# VISTA SEGÚN EL COMPUTADOR
rol = st.sidebar.selectbox("Seleccione Modo de Pantalla:", ["Generador de Turnos", "Consola Asesor", "Pantalla Público"])

if rol == "Generador de Turnos":
    st.header("🎟️ Solicite su Turno")
    if st.button("Generar Normal"):
        # AQUÍ: El código añade una fila al Google Sheet
        st.success("Ticket N-101 generado. Espere el llamado en pantalla.")

elif rol == "Consola Asesor":
    st.header("🕹️ Control de Asesor")
    # AQUÍ: El código cambia el estado del turno en el Google Sheet de 'En espera' a 'Llamando'
    if st.button("Llamar Siguiente"):
        st.write("Llamando al siguiente...")

elif rol == "Pantalla Público":
    st.header("📺 Turnos Actuales")
    # Este modo se configuraría con un "Auto-refresh" cada 5 segundos
    # para leer el Google Sheet y mostrar el turno que cambió a estado 'Llamando'
    st.markdown("# TURNO: N-101 -> Módulo 1")

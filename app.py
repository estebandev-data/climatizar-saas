import streamlit as st
import requests

# 1. Configuración de página
st.set_page_config(page_title="Climatizar SaaS", layout="wide")

# 2. Inicialización de sesión
if 'token' not in st.session_state:
    st.session_state.token = None

# 3. Función de Login
def login_screen():
    st.title("🔐 Acceso al Sistema")
    email = st.text_input("Email")
    password = st.text_input("Contraseña", type="password")
    if st.button("Ingresar"):
        resp = requests.post("http://127.0.0.1:8000/auth/login", 
                             json={"email": email, "password": password})
        if resp.status_code == 200:
            st.session_state.token = resp.json()['access_token']
            st.rerun()
        else:
            st.error("Credenciales incorrectas")

# 4. Navegación Principal
def main_app():
    st.sidebar.title("🏢 Climatizar SaaS")
    opcion = st.sidebar.radio("Navegación", 
                              ["Dashboard", "Gestión Clientes", "Equipos", "Inventario", "Contabilidad"])
    
    if st.sidebar.button("Cerrar Sesión"):
        st.session_state.token = None
        st.rerun()

    if opcion == "Dashboard":
        st.header("📈 Panel General")
        st.write("Bienvenido al centro de control de tu SaaS.")
        
    elif opcion == "Gestión Clientes":
        st.header("👥 Gestión de Clientes")
        headers = {"Authorization": f"Bearer {st.session_state.token}"}
        resp = requests.get("http://127.0.0.1:8000/clientes", headers=headers)
        
        if resp.status_code == 200:
            datos = resp.json().get("data", [])
            if datos:
                st.table(datos) 
            else:
                st.info("No hay clientes registrados aún.")
        else:
            st.error("Error al cargar clientes desde la API.")

    elif opcion == "Equipos":
        st.header("🔧 Gestión de Equipos")
        st.write("Próximamente: Lista de equipos de climatización asociados.")

    elif opcion == "Inventario":
        st.header("📦 Inventario")
        st.write("Próximamente: Control de stock de repuestos.")

    elif opcion == "Contabilidad":
        st.header("💰 Análisis Contable")
        st.write("Próximamente: Resumen de ingresos y gastos.")

# 5. Lógica de renderizado
if st.session_state.token is None:
    login_screen()
else:
    main_app()
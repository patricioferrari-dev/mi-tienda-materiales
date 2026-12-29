import streamlit as st
import requests
import pandas as pd
from streamlit_gsheets import GSheetsConnection
from datetime import datetime
import pytz
import time
import re
import uuid

# 1. CONFIGURACIÓN DE PÁGINA Y CSS
st.set_page_config(page_title="SGM - Gestión de Pedidos", page_icon="🏢", layout="wide")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #f1f5f9;
    }

    .block-container {
        max-width: 860px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    /* Ocultar el badge "Hosted with Streamlit" (corona roja), barra y botón Manage app */
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    [data-testid="manage-app-button"],
    .viewerBadge_container__r5tak,
    .viewerBadge_link__qRIco,
    footer,
    header,
    #MainMenu {
        visibility: hidden !important;
        display: none !important;
    }

    /* Etiqueta de sección */
    .section-label {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.08em;
        color: #64748b;
        text-transform: uppercase;
        margin: 4px 0 10px 4px;
    }

    /* Tarjeta de Login y Formularios */
    [data-testid="stForm"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 22px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
    }

    /* Botones generales con efecto hover */
    div.stButton > button {
        min-height: 54px;
        border-radius: 10px;
        font-size: 14px;
        font-weight: 600;
        border: 1px solid #cbd5e1;
        background-color: #ffffff;
        color: #1e293b;
        transition: all 0.18s ease-in-out;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 8px;
    }

    div.stButton > button:hover {
        border-color: #2563eb;
        color: #2563eb;
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(37, 99, 235, 0.12);
    }

    /* Botón deshabilitado más prolijo */
    div.stButton > button:disabled {
        background-color: #f8fafc !important;
        color: #94a3b8 !important;
        border: 1px dashed #cbd5e1 !important;
        box-shadow: none !important;
        transform: none !important;
    }

    /* Botón primario (type="primary") */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: #ffffff;
        border: none;
        box-shadow: 0 4px 10px rgba(220, 38, 38, 0.25);
    }

    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(220, 38, 38, 0.35);
        color: #ffffff;
    }

    /* Banner superior (Header de App) */
    .app-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #ffffff;
        padding: 20px 24px;
        border-radius: 16px;
        margin-bottom: 20px;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.15);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .app-header h2 {
        margin: 0;
        font-size: 22px;
        font-weight: 700;
        color: #ffffff;
    }
    .app-header p {
        margin: 4px 0 0 0;
        font-size: 13px;
        color: #cbd5e1;
    }
    .status-badge {
        background-color: rgba(34, 197, 94, 0.18);
        color: #4ade80;
        border: 1px solid rgba(74, 222, 128, 0.4);
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        white-space: nowrap;
    }
    .status-badge.closed {
        background-color: rgba(239, 68, 68, 0.18);
        color: #f87171;
        border-color: rgba(248, 113, 113, 0.4);
    }

    /* Tabs modernas */
    button[data-baseweb="tab"] {
        background-color: #e2e8f0 !important;
        border-radius: 10px 10px 0 0 !important;
        margin-right: 6px !important;
        padding: 10px 22px !important;
        border: none !important;
        color: #475569 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #ffffff !important;
        border-top: 3px solid #ef4444 !important;
        color: #ef4444 !important;
        font-weight: 700 !important;
        box-shadow: 0 -2px 6px rgba(15, 23, 42, 0.04);
    }
    button[data-baseweb="tab"] p {
        font-size: 14px !important;
        margin: 0 !important;
    }

    /* Tabla del carrito */
    .cart-header {
        background-color: #1e293b;
        color: #f8fafc;
        font-weight: 600;
        font-size: 11px;
        letter-spacing: 0.04em;
        padding: 8px 10px;
        border-radius: 8px 8px 0 0;
        text-transform: uppercase;
    }
    .cart-row {
        background-color: #ffffff;
        border-bottom: 1px solid #e2e8f0;
        padding: 10px;
        font-size: 13px;
        color: #334155;
        display: flex;
        align-items: center;
    }
    .badge-code {
        background-color: #eff6ff;
        color: #1d4ed8;
        font-weight: 600;
        font-size: 11px;
        padding: 2px 7px;
        border-radius: 6px;
        font-family: monospace;
    }
    .badge-motivo {
        background-color: #fef3c7;
        color: #b45309;
        font-size: 11px;
        font-weight: 600;
        padding: 2px 7px;
        border-radius: 6px;
        margin-left: 6px;
    }

    /* Optimizaciones para celular (Mobile First) */
    @media (max-width: 640px) {
        .block-container {
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
            padding-top: 0.8rem !important;
            padding-bottom: 1.5rem !important;
        }

        .app-header {
            flex-direction: column;
            align-items: flex-start;
            gap: 8px;
            padding: 14px 16px;
            border-radius: 12px;
            margin-bottom: 14px;
        }
        .app-header h2 {
            font-size: 18px !important;
        }
        .app-header p {
            font-size: 12px !important;
        }

        div.stButton > button {
            min-height: 52px !important;
            font-size: 14px !important;
            flex-direction: row !important;
            gap: 8px !important;
            border-radius: 10px !important;
        }

        button[data-baseweb="tab"] {
            padding: 10px 14px !important;
        }
        button[data-baseweb="tab"] p {
            font-size: 13px !important;
        }
    }
    </style>
""", unsafe_allow_html=True)

# 2. FUNCIONES DE VALIDACIÓN Y AUDITORÍA
def registrar_log(usuario, dni, evento, seccion="-", detalle="-"):
    try:
        tz_ba = pytz.timezone('America/Argentina/Buenos_Aires')
        ahora = datetime.now(tz_ba).strftime("%d/%m/%Y %H:%M:%S")
        nuevo_log = pd.DataFrame([{
            "Fecha": ahora,
            "Usuario": usuario,
            "DNI": str(dni),
            "Evento": evento,
            "Seccion": seccion,
            "Detalle": detalle
        }])
        df_logs = conn.read(worksheet="Logs", ttl=0).dropna(how='all')
        conn.update(worksheet="Logs", data=pd.concat([df_logs, nuevo_log], ignore_index=True))
    except:
        pass 

def es_email_valido(email):
    patron = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(patron, email) is not None

def es_horario_permitido():
    tz_ba = pytz.timezone('America/Argentina/Buenos_Aires')
    ahora = datetime.now(tz_ba)
    # 0 = Lunes, 2 = Miércoles, 4 = Viernes
    return ahora.weekday() in [0, 2, 4] and 7 <= ahora.hour < 15

def limpiar_dni(valor):
    if pd.isna(valor): return ""
    # Convertimos a string, quitamos el .0 si es float y limpiamos espacios
    v = str(valor).split('.')[0].replace(" ", "").strip()
    return v

# 3. ESTADOS DE SESIÓN
if 'autenticado' not in st.session_state: st.session_state.autenticado = False
if 'modo_registro' not in st.session_state: st.session_state.modo_registro = False
if 'reestablecer' not in st.session_state: st.session_state.reestablecer = False
if 'user_a_reestablecer' not in st.session_state: st.session_state.user_a_reestablecer = None
if 'seccion' not in st.session_state: st.session_state.seccion = "Menu"
if 'carrito' not in st.session_state: st.session_state.carrito = []
if 'ver_medidores' not in st.session_state: st.session_state.ver_medidores = False
if 'avisos_entrada_ok' not in st.session_state: st.session_state.avisos_entrada_ok = set()

conn = st.connection("gsheets", type=GSheetsConnection)

# --- FUNCIONES DE LECTURA CON CACHÉ INDEPENDIENTE (SOPORTA 50+ TÉCNICOS) ---
@st.cache_data(ttl=300, show_spinner=False)
def leer_autorizaciones():
    return conn.read(worksheet="Autorizaciones", ttl=0).dropna(how='all')

@st.cache_data(ttl=300, show_spinner=False)
def leer_tecnicos():
    return conn.read(worksheet="DB_Tecnicos", ttl=0).dropna(how='all')

@st.cache_data(ttl=300, show_spinner=False)
def leer_avisos():
    return conn.read(worksheet="Avisos", ttl=0).dropna(how='all')

@st.cache_data(ttl=300, show_spinner=False)
def leer_stock():
    return conn.read(worksheet="Stock_Actual", ttl=0).dropna(how='all')

@st.cache_data(ttl=300, show_spinner=False)
def leer_pedidos():
    # Cambiá "Respuestas de formulario 1" por el nombre exacto de tu pestaña en Google Sheets si es distinto
    return conn.read(worksheet="Respuestas de formulario 1", ttl=0).dropna(how='all')

@st.cache_data(ttl=300, show_spinner=False)
def leer_topes():
    try:
        return conn.read(worksheet="Topes", ttl=0).dropna(how='all')
    except Exception:
        return pd.DataFrame(columns=["Codigo", "Tope"])

# Tope máximo de stock permitido por código de material
TOPES_MATERIALES = {
    "13010": 14,    # CONTROL REMOTO POR VOZ V1
    "30032": 400,   # CABLE COAXIL RG6
    "30035": 150,   # CABLE COAXIL RG11
    "30059": 11,    # CABLE DROP 1FO 100 M
    "30073": 3,     # CABLE DROP 1FO 300 M
    "31025": 200,   # PRECINTO PLÁSTICO NEGRO
    "31026": 60,    # TARUGO DE 8MM
    "31027": 60,    # PITON CON TOPE
    "31034": 11,    # MORSETO DE 1 BULON
    "31154": 16,    # ETIQUETA DE IDENTIFICACION DROP FO
    "31178": 11,    # ETIQUETA BLANCA FO
    "32085": 35,    # PASAPARED BLANCO PARA RG6
    "32098": 2,     # SILOC TRANSPARENTE
    "35042": 16,    # PRECINTO S20 AZUL FO
    "45207": 11,    # PATCH FO
    "51044": 14,    # FUENTE P/DECO SAGEMCOM HD
    "51051": 14,    # FUENTE ALIMENTACION MODEM
    "51075": 8,     # FUENTE 377
    "51059": 11,    # CAJA TERMINAL OPTICA (ROSETA)
    "51213": 3,     # FUENTE MESH
    "70016": 5,     # CABLE DE RED UTP
    "70098": 12,    # CABLE HDMI
    "70220": 6,     # CABLE RCA A PLUG 3,5
    "87025": 100,   # CONECTOR DE COMPRESIÓN RG6
    "87026": 40,    # O´RING PARA CONECTORES RG6
    "87031": 15,    # SPLITTER DE 3 BOCAS
    "87099": 22,    # CONECTOR MECANICO SC/APC
    "87100": 5,     # CONECTOR RG11
    "90002": 20,    # PILA AAA
    "90071": 3,     # CINTA AUTOVULCANIZANTE
    "90072": 200,   # GRAMPA NEGRA CON CLAVO
    "90090": 32,    # DIVISOR DE 2 BOCAS - SPLITTER X2
    "90106": 25,    # FILTRO 102HR
}

def obtener_topes_activos():
    """Combina los topes base del código con los que se modifiquen desde el Panel Admin."""
    topes = TOPES_MATERIALES.copy()
    try:
        df_t = leer_topes().copy()
        if not df_t.empty and "Codigo" in df_t.columns and "Tope" in df_t.columns:
            for _, row in df_t.iterrows():
                cod = str(row["Codigo"]).replace(".0", "").strip()
                val = pd.to_numeric(row["Tope"], errors="coerce")
                if cod and pd.notna(val):
                    topes[cod] = int(val)
    except Exception:
        pass
    return topes

# Diccionario de ítems por sector
listas = {
    "Materiales": [
        "13010 | CONTROL REMOTO POR VOZ V1 PARA DECO SAGEMCOM 303 - 362 - 387 - 377",
        "30032 | CABLE COAXIL RG6 QUADSHIELD NEGRO CON PORTANTE",
        "30035 | CABLE COAXIL RG11",
        "30059 | CABLE DROP 1FO 100 M. UN EXTREMO PRECONECTORIZADO SC/APC.",
        "30073 | CABLE DROP 1FO 300 M. UN EXTREMO PRECONECTORIZADO SC/APC.",
        "31025 | PRECINTO PLÁSTICO NEGRO (150 X 5.5 MM) , CON PROTECCIÓN U.V.",
        "31026 | TARUGO DE 8MM",
        "31027 | PITON CON TOPE PARA TARUGO DE 8MM",
        "31034 | MORSETO DE 1 BULON",
        "31154 | ETIQUETA DE IDENTIFICACION PARA DROP FO (KIT DOBLE)",
        "31178 | ETIQUETA BLANCA FO",
        "32085 | PASAPARED BLANCO PARA RG6",
        "32098 | SILOC TRANSPARENTE CARTUCHO DE 300GR",
        "35042 | PRECINTO S20 AZUL FO 2 VIAS",
        "45207 | PATCH FO",
        "51044 | FUENTE P/DECO SAGEMCOM HD",
        "51051 | FUENTE ALIMENTACION MODEM 12V-3.1",
        "51075 | FUENTE 377",
        "51059 | CAJA TERMINAL OPTICA BLANCA DE MONTAJE EN PARED CON 1 ADAPTADOR SC/APC (ROSETA)",
        "51213 | FUENTE MESH",
        "70016 | CABLE DE RED UTP PARA PC (PATCHCORD ETHERNET)",
        "70098 | CABLE HDMI",
        "70220 | CABLE RCA A PLUG 3,5",
        "87025 | CONECTOR DE COMPRESIÓN PARA RG6",
        "87026 | O´RING PARA CONECTORES DE RG 6 (SELLO)",
        "87031 | SPLITTER DE 3 BOCAS DESBALANCEADO (DOMICILIARIO)",
        "87099 | (14136787) CONECTOR MECANICO SC/APC PARA CABLE DROP",
        "87100 | CONECTOR RG11",
        "90002 | PILA AAA PARA CONTROL REMOTO",
        "90071 | CINTA AUTOVULCANIZANTE",
        "90072 | GRAMPA NEGRA CON CLAVO PARA INTERIOR (GRAMPITA)",
        "90090 | DIVISOR DE 2 BOCAS - SPLITTER X2",
        "90106 | FILTRO 102HR"
    ],
    "Herramientas": ["ALARGUE 10 MTS", "ALICATE 8'' STANLEY", "ANTEOJO DE SEGURIDAD", "BOLSO STANLEY 16' PORTAHERRAMIENTAS", "CADENA PARA ESCALERA", "CANDADO", "CARGADOR DE CELULAR", "CASCO DE SEGURIDAD", "CINTA PASACABLE 15MTS", "CINTURON CON CABO DE VIDA", "CONO", "CRIMPEADORA RG6 RG11 COMPRESION", "CUTTER", "DESTORNILLADOR PHILLIP", "DESTORNILLADOR PLANO 6X100MM", "ESCALERA DIELECTRICA PARA POSTE 14 + 14 PELDAÑOS", "LLAVE COMBINADA DE 7/16", "MARTILLO", "MECHA DE 10MM PASANTE", "MECHA DE VIDIA 8MM", "PELA CABLE COAXIAL", "PINZA UNIVERSAL", "PISTOLA CARTUCHO SILICONA", "SACATRAMPAS", "SIM CORPORATIVA", "TALADRO PERCUTOR BOSCH"],
    "Indumentaria": ["REMERA S", "REMERA M", "REMERA L", "REMERA XL", "REMERA XXL", "REMERA XXXL", "REMERA XXXXL", "BUZO S", "BUZO M", "BUZO L", "BUZO XL", "BUZO XXL", "BUZO XXXL", "BUZO XXXXL", "PANTALON 38", "PANTALON 40", "PANTALON 42", "PANTALON 44", "PANTALON 46", "PANTALON 48", "PANTALON 50", "PANTALON 52", "PANTALON 54", "PANTALON 56", "PANTALON 58", "PANTALON 60", "PANTALON 62"],
    "Insumos_Libreria": ["Resma A4", "Lapicera Azul"],
    "Insumos_Limpieza": ["BOLSON HIGIENICO", "BOLSA RESIDUO 100x110", "DESODORANTE PISOS FLORES DE PRIMAVERA 5L", "JABON LIQUIDO 5L", "LAVANDINA CONCENTRADA 5L", "ESPONJA MORTIMER CUADRICULADA", "DESODORANTE DE AMBIENTE EN AEROSOL", "PASTILLA INODORO", "TOALLA INTERCALADAS 20X24CM MANO", "LUSTRAMUEBLES", "FRANELA", "REJILLA", "GUANTES GRANDES N°10", "BOLSA RESIDUO 50x70", "VALLERINA", "CIF BAÑO POWER CREAM GATILLO", "Limpiador Liquido Desinfectante Lysoform", "Mata Cucarachas", "Trapo de Piso", "Mopa", "Secador de piso + Palo mediano"],
}

# 3.5. AVISOS AL INGRESAR (ANTES DE INGRESAR, REGISTRAR O MEDIDORES)
if not st.session_state.autenticado:
    try:
        df_av_ent = leer_avisos().copy()
        if not df_av_ent.empty:
            for idx, fila in df_av_ent.iterrows():
                activo = str(fila.get('Activo', '')).strip().upper()
                mensaje = str(fila.get('Mensaje', '')).strip()
                raw_destino = fila.get('DNI_Destino', '')
                es_general = pd.isna(raw_destino) or str(raw_destino).strip().upper() in ["", "TODOS"]
                if activo != "SI" or not mensaje or not es_general:
                    continue

                id_av = str(fila.get('ID_Aviso', '')).strip() or f"AV_ENT_{idx}"
                if id_av in st.session_state.avisos_entrada_ok:
                    continue

                st.markdown(f"""
                    <div style="background-color: #fee2e2; border: 2px solid #ef4444; border-radius: 14px; padding: 22px 18px; margin-top: 20px; text-align: center; box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);">
                        <h3 style="color: #b91c1c; margin: 0 0 14px 0; font-size: 19px; font-weight: 700;">⚠️ AVISO IMPORTANTE</h3>
                        <div style="background-color: #ffffff; border: 1px solid #ef4444; border-radius: 10px; padding: 18px 16px;">
                            <p style="font-size: 22px; color: #0f172a; font-weight: 700; margin: 0; line-height: 1.4;">{mensaje}</p>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                st.write("")
                if st.button("✅ HE LEÍDO Y ENTENDIDO", key=f"btn_ent_{id_av}", use_container_width=True, type="primary"):
                    st.session_state.avisos_entrada_ok.add(id_av)
                    registrar_log("ENTRADA", "-", "AVISO_LEIDO", "Avisos", f"ID: {id_av}")
                    st.rerun()
                st.stop()
    except Exception:
        pass

# 4. SISTEMA DE ACCESO
if not st.session_state.autenticado:
    if st.session_state.ver_medidores:
        st.title("📡 Medidores")
        if st.button("⬅️ Volver", use_container_width=True):
            st.session_state.ver_medidores = False
            st.rerun()

        cols_med = ["MODELO", "NUMERO DE SERIE", "TECNICO"]
        try:
            df_med = conn.read(worksheet="Medidores", ttl=0).dropna(how='all').copy()
            df_med.columns = [str(c).strip().upper() for c in df_med.columns]
            for col in cols_med:
                if col not in df_med.columns:
                    df_med[col] = ""
            df_med = df_med[cols_med].fillna("").replace({"None": "", "none": "", "nan": "", "NaN": ""})
        except Exception as e:
            st.error(f"Error al leer Medidores: {e}")
            df_med = pd.DataFrame(columns=cols_med)

        st.dataframe(df_med, use_container_width=True, hide_index=True)
        st.stop()

    if st.session_state.reestablecer:
        st.title("🔑 Asignar Acceso")
        user = st.session_state.user_a_reestablecer
        dni_limpio_user = limpiar_dni(user.get('DNI', ''))
        st.info(f"Usuario: {user.get('Nombre')} {user.get('Apellido')} (DNI: {dni_limpio_user})")
        
        with st.form("form_reset"):
            n_mail = st.text_input("Asignar Email:").strip().lower()
            n_cel = st.text_input("Celular (10 dígitos):").strip()
            nueva_p = st.text_input("Nueva Contraseña:", type="password")
            confirm_p = st.text_input("Confirmar Contraseña:", type="password")
            
            if st.form_submit_button("GUARDAR Y ACTIVAR CUENTA"):
                cel_limpio = n_cel.replace(" ", "").replace("-", "").replace(".", "")
                
                if not es_email_valido(n_mail): 
                    st.error("⚠️ Email no válido.")
                elif len(cel_limpio) != 10: 
                    st.error("⚠️ El celular debe tener 10 dígitos.")
                elif nueva_p != confirm_p: 
                    st.error("⚠️ Las contraseñas no coinciden.")
                else:
                    with st.spinner("Actualizando base de datos..."):
                        # Leemos la base de datos fresca antes de actualizar
                        df_db = conn.read(worksheet="DB_Tecnicos", ttl=0).dropna(how='all')
                        
                        # --- LIMPIEZA DE DECIMALES (.0) Y CONVERSIÓN A TEXTO ---
                        for col in ['DNI', 'Celular', 'Contrasena']:
                            if col in df_db.columns:
                                df_db[col] = df_db[col].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()
                        
                        # Buscamos el índice del usuario
                        idx = -1
                        for i, row in df_db.iterrows():
                            if limpiar_dni(row['DNI']) == dni_limpio_user:
                                idx = i
                                break
                        
                        if idx != -1:
                            # Asignamos nuevos valores
                            df_db.at[idx, 'Contrasena'] = str(nueva_p)
                            df_db.at[idx, 'Email'] = str(n_mail)
                            df_db.at[idx, 'Celular'] = str(cel_limpio)
                            
                            # Guardamos en Google Sheets
                            conn.update(worksheet="DB_Tecnicos", data=df_db)
                            
                            registrar_log(f"{user.get('Nombre')} {user.get('Apellido')}", dni_limpio_user, "REGISTRO_EXITOSO", "Acceso", "Cuenta activada")
                            st.success("✅ Cuenta activada.")
                            st.session_state.reestablecer = False
                            time.sleep(2)
                            st.rerun()
                        else:
                            st.error("❌ Error: No se encontró el DNI en la base para actualizar.")

    elif st.session_state.modo_registro:
        st.title("📝 Registro de Usuario")
        with st.form("form_padron"):
            dni_input = st.text_input("DNI (Sin puntos):").strip().replace(".", "")
            if st.form_submit_button("VERIFICAR PADRÓN"):
                df_db = conn.read(worksheet="DB_Tecnicos", ttl=60).dropna(how='all')
                encontrado = False
                for _, row in df_db.iterrows():
                    if limpiar_dni(row['DNI']) == dni_input:
                        encontrado = True
                        pass_existente = str(row.get('Contrasena', '')).strip().lower()
                        if pass_existente not in ["", "nan", "none"]:
                            st.error("⚠️ Este DNI ya tiene una cuenta activa.")
                        else:
                            st.session_state.user_a_reestablecer = row.to_dict()
                            st.session_state.reestablecer = True
                            st.session_state.modo_registro = False
                            st.rerun()
                        break
                if not encontrado: st.error("🚫 DNI no encontrado en el padrón.")
        if st.button("⬅️ Volver"): 
            st.session_state.modo_registro = False
            st.rerun()

    else:
        st.title("🔐 Acceso SGM")
        u_id = st.text_input("Email o DNI:").strip().lower()
        u_pass = st.text_input("Contraseña:", type="password").strip()
        c1, c2, c3 = st.columns(3)
        
        if c1.button("Ingresar", use_container_width=True):
            db = conn.read(worksheet="DB_Tecnicos", ttl=60).dropna(how='all')
            user_match = None
            
            # Buscamos coincidencia por Email o DNI
            for _, row in db.iterrows():
                email_db = str(row.get('Email', '')).lower().strip()
                dni_db = limpiar_dni(row.get('DNI', ''))
                if email_db == u_id or dni_db == u_id:
                    user_match = row
                    break
            
            if user_match is not None:
                real_pass = str(user_match.get('Contrasena', '')).strip()
                # Si no tiene contraseña, mandarlo a activar cuenta
                if real_pass.lower() in ["", "nan", "none"]:
                    st.session_state.user_a_reestablecer = user_match.to_dict()
                    st.session_state.reestablecer = True
                    st.rerun()
                elif real_pass == u_pass:
                    st.session_state.autenticado = True
                    st.session_state.datos_usuario = user_match.to_dict()
                    registrar_log(f"{user_match.get('Nombre')} {user_match.get('Apellido')}", u_id, "LOGIN_EXITOSO", "Acceso")
                    st.rerun()
                else: 
                    st.error("❌ Contraseña incorrecta.")
            else: 
                st.error("❌ Usuario no encontrado.")
                
        if c2.button("Registrarme", use_container_width=True): 
            st.session_state.modo_registro = True
            st.rerun()

        if c3.button("MEDIDORES", use_container_width=True):
            st.session_state.ver_medidores = True
            st.rerun()
    st.stop()

    if st.session_state.reestablecer:
        st.title("🔑 Asignar Acceso")
        user = st.session_state.user_a_reestablecer
        dni_limpio_user = limpiar_dni(user.get('DNI', ''))
        st.info(f"Usuario: {user.get('Nombre')} {user.get('Apellido')} (DNI: {dni_limpio_user})")
        
        with st.form("form_reset"):
            n_mail = st.text_input("Asignar Email:").strip().lower()
            n_cel = st.text_input("Celular (10 dígitos):").strip()
            nueva_p = st.text_input("Nueva Contraseña:", type="password")
            confirm_p = st.text_input("Confirmar Contraseña:", type="password")
            
            if st.form_submit_button("GUARDAR Y ACTIVAR CUENTA"):
                cel_limpio = n_cel.replace(" ", "").replace("-", "").replace(".", "")
                
                if not es_email_valido(n_mail): 
                    st.error("⚠️ Email no válido.")
                elif len(cel_limpio) != 10: 
                    st.error("⚠️ El celular debe tener 10 dígitos.")
                elif nueva_p != confirm_p: 
                    st.error("⚠️ Las contraseñas no coinciden.")
                else:
                    with st.spinner("Actualizando base de datos..."):
                        # Leemos la base de datos fresca antes de actualizar
                        df_db = conn.read(worksheet="DB_Tecnicos", ttl=0).dropna(how='all')
                        
                        # --- LIMPIEZA DE DECIMALES (.0) Y CONVERSIÓN A TEXTO ---
                        for col in ['DNI', 'Celular', 'Contrasena']:
                            if col in df_db.columns:
                                df_db[col] = df_db[col].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()
                        
                        # Buscamos el índice del usuario
                        idx = -1
                        for i, row in df_db.iterrows():
                            if limpiar_dni(row['DNI']) == dni_limpio_user:
                                idx = i
                                break
                        
                        if idx != -1:
                            # Asignamos nuevos valores
                            df_db.at[idx, 'Contrasena'] = str(nueva_p)
                            df_db.at[idx, 'Email'] = str(n_mail)
                            df_db.at[idx, 'Celular'] = str(cel_limpio)
                            
                            # Guardamos en Google Sheets
                            conn.update(worksheet="DB_Tecnicos", data=df_db)
                            
                            registrar_log(f"{user.get('Nombre')} {user.get('Apellido')}", dni_limpio_user, "REGISTRO_EXITOSO", "Acceso", "Cuenta activada")
                            st.success("✅ Cuenta activada.")
                            st.session_state.reestablecer = False
                            time.sleep(2)
                            st.rerun()
                        else:
                            st.error("❌ Error: No se encontró el DNI en la base para actualizar.")

    elif st.session_state.modo_registro:
        st.title("📝 Registro de Usuario")
        with st.form("form_padron"):
            dni_input = st.text_input("DNI (Sin puntos):").strip().replace(".", "")
            if st.form_submit_button("VERIFICAR PADRÓN"):
                df_db = conn.read(worksheet="DB_Tecnicos", ttl=60).dropna(how='all')
                encontrado = False
                for _, row in df_db.iterrows():
                    if limpiar_dni(row['DNI']) == dni_input:
                        encontrado = True
                        pass_existente = str(row.get('Contrasena', '')).strip().lower()
                        if pass_existente not in ["", "nan", "none"]:
                            st.error("⚠️ Este DNI ya tiene una cuenta activa.")
                        else:
                            st.session_state.user_a_reestablecer = row.to_dict()
                            st.session_state.reestablecer = True
                            st.session_state.modo_registro = False
                            st.rerun()
                        break
                if not encontrado: st.error("🚫 DNI no encontrado en el padrón.")
        if st.button("⬅️ Volver"): 
            st.session_state.modo_registro = False
            st.rerun()

    else:
        st.title("🔐 Acceso SGM")
        u_id = st.text_input("Email o DNI:").strip().lower()
        u_pass = st.text_input("Contraseña:", type="password").strip()
        c1, c2, c3 = st.columns(3)
        
        if c1.button("Ingresar", use_container_width=True):
            db = conn.read(worksheet="DB_Tecnicos", ttl=60).dropna(how='all')
            user_match = None
            
            # Buscamos coincidencia por Email o DNI
            for _, row in db.iterrows():
                email_db = str(row.get('Email', '')).lower().strip()
                dni_db = limpiar_dni(row.get('DNI', ''))
                if email_db == u_id or dni_db == u_id:
                    user_match = row
                    break
            
            if user_match is not None:
                real_pass = str(user_match.get('Contrasena', '')).strip()
                # Si no tiene contraseña, mandarlo a activar cuenta
                if real_pass.lower() in ["", "nan", "none"]:
                    st.session_state.user_a_reestablecer = user_match.to_dict()
                    st.session_state.reestablecer = True
                    st.rerun()
                elif real_pass == u_pass:
                    st.session_state.autenticado = True
                    st.session_state.datos_usuario = user_match.to_dict()
                    registrar_log(f"{user_match.get('Nombre')} {user_match.get('Apellido')}", u_id, "LOGIN_EXITOSO", "Acceso")
                    st.rerun()
                else: 
                    st.error("❌ Contraseña incorrecta.")
            else: 
                st.error("❌ Usuario no encontrado.")
                
        if c2.button("Registrarme", use_container_width=True): 
            st.session_state.modo_registro = True
            st.rerun()

        if c3.button("MEDIDORES", use_container_width=True):
            st.session_state.ver_medidores = True
            st.rerun()
    st.stop()
# --- 4.5. AVISO OBLIGATORIO DESDE GOOGLE SHEETS ---
try:
    df_aviso = conn.read(worksheet="Avisos", ttl=60).dropna(how='all')
    if not df_aviso.empty:
        if 'avisos_leidos' not in st.session_state:
            st.session_state.avisos_leidos = set()

        dni_log = limpiar_dni(st.session_state.datos_usuario.get('DNI', ''))
        email_log = str(st.session_state.datos_usuario.get('Email', '')).strip().lower()
        nom_log = f"{st.session_state.datos_usuario.get('Nombre')} {st.session_state.datos_usuario.get('Apellido')}"

        # Leemos Logs una sola vez por sesión para contar cuántas veces vio cada aviso
        if 'conteo_avisos_user' not in st.session_state:
            st.session_state.conteo_avisos_user = {}
            try:
                df_logs = conn.read(worksheet="Logs", ttl=0).dropna(how='all')
                id_raw = df_logs['DNI'].astype(str).str.strip().str.lower()
                id_dni = df_logs['DNI'].apply(limpiar_dni)

                if email_log:
                    es_usuario = (id_dni == dni_log) | (id_raw == email_log)
                else:
                    es_usuario = (id_dni == dni_log)

                es_aviso = df_logs['Evento'].astype(str).str.strip().str.upper() == 'AVISO_LEIDO'
                df_user_avisos = df_logs[es_usuario & es_aviso]

                for _, fila_a in df_aviso.iterrows():
                    id_a = str(fila_a.get('ID_Aviso', '')).strip()
                    if id_a:
                        veces = df_user_avisos['Detalle'].astype(str).str.contains(
                            f"ID: {id_a}", na=False, regex=False
                        ).sum()
                        st.session_state.conteo_avisos_user[id_a] = int(veces)
            except Exception:
                pass

        for _, fila_aviso in df_aviso.iterrows():
            activo = str(fila_aviso.get('Activo', '')).strip().upper()
            id_aviso = str(fila_aviso.get('ID_Aviso', '')).strip()
            texto_aviso = str(fila_aviso.get('Mensaje', '')).strip()

            # Filtramos por DNI_Destino (vacío o TODOS = para todos)
            raw_destino = fila_aviso.get('DNI_Destino', '')
            es_personal = not (pd.isna(raw_destino) or str(raw_destino).strip().upper() in ["", "TODOS"])

            if not es_personal:
                es_para_mi = True
            else:
                dnis_destino = [limpiar_dni(d) for d in str(raw_destino).split(',') if d.strip()]
                es_para_mi = dni_log in dnis_destino

            # Leemos el límite desde la columna Cada_N_Inicios
            raw_limite = fila_aviso.get('Cada_N_Inicios', 1)
            try:
                limite_veces = int(float(raw_limite)) if pd.notna(raw_limite) and str(raw_limite).strip() != "" else 1
            except Exception:
                limite_veces = 1

            veces_leido = st.session_state.conteo_avisos_user.get(id_aviso, 0)

            if (
                activo == "SI"
                and es_para_mi
                and texto_aviso
                and veces_leido < limite_veces
                and id_aviso not in st.session_state.avisos_leidos
            ):
                if es_personal:
                    titulo = "📩 MENSAJE PERSONAL"
                    bg_color = "#eff6ff"
                    border_color = "#3b82f6"
                    title_color = "#1d4ed8"
                    badge_sub = f'<div style="display:inline-block; background:#dbeafe; color:#1e40af; font-size:12px; font-weight:600; padding:3px 10px; border-radius:999px; margin-bottom:10px;">Solo para DNI {dni_log}</div>'
                    # Cambia el botón primario a azul únicamente en esta pantalla
                    st.markdown("""
<style>
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
    box-shadow: 0 4px 10px rgba(37, 99, 235, 0.25) !important;
}
div.stButton > button[kind="primary"]:hover {
    box-shadow: 0 8px 18px rgba(37, 99, 235, 0.35) !important;
}
</style>
""", unsafe_allow_html=True)
                else:
                    titulo = "⚠️ AVISO IMPORTANTE"
                    bg_color = "#fee2e2"
                    border_color = "#ef4444"
                    title_color = "#b91c1c"
                    badge_sub = ""

                html_aviso = (
                    f'<div style="background-color: {bg_color}; border: 2px solid {border_color}; border-radius: 14px; padding: 22px 18px; margin-top: 20px; text-align: center; box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);">'
                    f'{badge_sub}'
                    f'<h3 style="color: {title_color}; margin: 0 0 14px 0; font-size: 19px; font-weight: 700;">{titulo}</h3>'
                    f'<div style="background-color: #ffffff; border: 1px solid {border_color}; border-radius: 10px; padding: 18px 16px;">'
                    f'<p style="font-size: 22px; color: #0f172a; font-weight: 700; margin: 0; line-height: 1.4;">{texto_aviso}</p>'
                    f'</div></div>'
                )
                st.markdown(html_aviso, unsafe_allow_html=True)

                st.write("")
                if st.button("✅ HE LEÍDO Y ENTENDIDO", key=f"btn_aviso_{id_aviso}", use_container_width=True, type="primary"):
                    st.session_state.avisos_leidos.add(id_aviso)
                    st.session_state.conteo_avisos_user[id_aviso] = veces_leido + 1
                    registrar_log(nom_log, dni_log, "AVISO_LEIDO", "Avisos", f"ID: {id_aviso} ({veces_leido + 1}/{limite_veces})")
                    st.rerun()

                st.stop()
except Exception:
    pass

# 5. MENÚ PRINCIPAL
def cambiar_seccion(nueva):
    if st.session_state.seccion != nueva:
        st.session_state.carrito = []
        st.session_state.seccion = nueva

PERMISOS = {
    "Materiales": ["3333333", "38554268", "32371906", "36022368", "34556566", "42617418", "34212405", "31774155", "94715302", "44459597", "40777756", "29629690", "94061021", "38327668", "47313851", "44936692", "38671809", "27495236", "95779510", "36166972", "22543919", "39714269", "29007778", "31190690", "31258107", "44824204", "37015165", "25627805", "39964904", "31891314", "36568053", "42375056", "35801260", "40720659", "39515561", "41779740", "25897847", "41917064", "37345461", "33915674", "95859981", "40760155", "42013818", "43180923", "40236186", "24768515", "42147984", "42024623", "42248492", "28764673", "42623700"],
    "Herramientas": ["3333333", "38554268", "32371906", "36022368", "34556566", "42617418", "34212405", "31774155", "94715302", "44459597", "40777756", "29629690", "94061021", "38327668", "47313851", "44936692", "38671809", "27495236", "95779510", "36166972", "22543919", "39714269", "29007778", "31190690", "31258107", "44824204", "37015165", "25627805", "39964904", "31891314", "36568053", "42375056", "35801260", "40720659", "39515561", "41779740", "25897847", "41917064", "37345461", "33915674", "95859981", "40760155", "42013818", "43180923", "40236186", "24768515", "42147984", "42024623", "42248492", "28764673", "42623700"],
    "Indumentaria": ["3333333", "38554268", "32371906", "36022368", "34556566", "42617418", "34212405", "31774155", "94715302", "44459597", "40777756", "29629690", "94061021", "38327668", "47313851", "44936692", "38671809", "27495236", "95779510", "36166972", "22543919", "39714269", "29007778", "31190690", "31258107", "44824204", "37015165", "25627805", "39964904", "31891314", "36568053", "42375056", "35801260", "40720659", "39515561", "41779740", "25897847", "41917064", "37345461", "33915674", "95859981", "40760155", "42013818", "43180923", "40236186", "24768515", "42147984", "42024623", "42248492", "28764673", "42623700"],
    "Libreria": ["3333333", "1111111"],
    "Limpieza": ["3333333", "1111111"]
}

ADMINS = ["3333333"]  # Agregá acá otros DNIs si necesitás más admins
dni_actual = limpiar_dni(st.session_state.datos_usuario.get('DNI', ''))
nombre_completo = f"{st.session_state.datos_usuario.get('Nombre')} {st.session_state.datos_usuario.get('Apellido')}"

if st.session_state.seccion == "Menu":
    horario_ok = es_horario_permitido()
    badge_html = (
        '<span class="status-badge">● Materiales: Abierto</span>'
        if horario_ok
        else '<span class="status-badge closed">● Materiales: Lun/Mié/Vie 7 a 15 hs</span>'
    )

    st.markdown(f"""
        <div class="app-header">
            <div>
                <h2>🏢 SGM — Gestión de Pedidos</h2>
                <p>Sesión activa: <strong>{nombre_completo}</strong> · DNI {dni_actual}</p>
            </div>
            <div>{badge_html}</div>
        </div>
    """, unsafe_allow_html=True)
    
    accesos_reales = [sector for sector, dnis in PERMISOS.items() if dni_actual in dnis]

    if not accesos_reales:
        st.warning("⚠️ Sin permisos asignados.")
    else:
        st.markdown('<div class="section-label">Sectores de pedido</div>', unsafe_allow_html=True)
        filas = [accesos_reales[i:i + 3] for i in range(0, len(accesos_reales), 3)]
        for fila in filas:
            cols = st.columns(3)
            for i, sector in enumerate(fila):
                with cols[i]:
                    if sector == "Libreria":
                        if st.button("📚\nLIBRERÍA", use_container_width=True): cambiar_seccion("Insumos_Libreria"); st.rerun()
                    elif sector == "Limpieza":
                        if st.button("🧼\nLIMPIEZA", use_container_width=True): cambiar_seccion("Insumos_Limpieza"); st.rerun()
                    elif sector == "Materiales":
                        try:
                            df_auth = leer_autorizaciones()
                            tz_ba = pytz.timezone('America/Argentina/Buenos_Aires')
                            ahora_ba = datetime.now(tz_ba)
                            hoy_str = ahora_ba.strftime("%d/%m/%Y")

                            autorizado = False
                            tiene_extra_hoy = False

                            for _, row in df_auth.iterrows():
                                if limpiar_dni(row['DNI']) == dni_actual:
                                    estado_raw = str(row.get('Estado', '')).strip().lower()
                                    if estado_raw == f"extra_{hoy_str}":
                                        autorizado = True
                                        tiene_extra_hoy = True
                                    elif estado_raw == "ok" or (estado_raw.startswith("bloqueado_") and not estado_raw.endswith(hoy_str)):
                                        autorizado = True
                                    break

                            # Si tiene pase extra hoy, puede entrar hasta las 16:00 hs (hora < 16)
                            horario_efectivo = (ahora_ba.hour < 16) if tiene_extra_hoy else horario_ok

                            # El admin siempre puede entrar a probar
                            if dni_actual in ADMINS:
                                autorizado = True
                                horario_efectivo = True

                            if not horario_efectivo:
                                st.button("🔒\nMAT. (Horario)", disabled=True, use_container_width=True)
                            elif not autorizado:
                                st.button("🚫\nMAT. (Bloqueado)", disabled=True, use_container_width=True)
                            else:
                                if st.button("📦\nMATERIALES", use_container_width=True):
                                    cambiar_seccion("Materiales")
                                    st.rerun()
                        except Exception as e:
                            st.error(f"Error en Autorizaciones: {e}")
                    
                    elif sector == "Herramientas":
                        if st.button("🔧\nHERRAMIENTAS", use_container_width=True): cambiar_seccion("Herramientas"); st.rerun()
                    elif sector == "Indumentaria":
                        if st.button("👕\nINDUMENTARIA", use_container_width=True): cambiar_seccion("Indumentaria"); st.rerun()

    st.divider()
    st.markdown('<div class="section-label">Consultas</div>', unsafe_allow_html=True)
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        if st.button("📦\nMI STOCK ACTUAL", use_container_width=True):
            cambiar_seccion("MiStock")
            st.rerun()
    with col_c2:
        if st.button("📋\nMIS ÚLTIMOS 3 PEDIDOS", use_container_width=True):
            cambiar_seccion("MisPedidos")
            st.rerun()

    if dni_actual in ADMINS:
        st.divider()
        st.markdown('<div class="section-label">Administración</div>', unsafe_allow_html=True)
        if st.button("⚙️\nPANEL ADMIN", use_container_width=True):
            cambiar_seccion("Admin")
            st.rerun()
        
    st.divider()
    if st.button("Cerrar Sesión", use_container_width=True):
        st.session_state.clear()
        st.rerun()
    st.stop()
    
# 6. PANEL DE CARGA
col_nav, col_exit = st.columns([1, 1])

with col_nav:
    if st.button("⬅️ Menú Principal", use_container_width=True):
        cambiar_seccion("Menu")
        st.rerun()

with col_exit:
    if st.button("🚪 Cerrar Sesión", use_container_width=True):
        st.session_state.clear()
        st.rerun()

if st.session_state.seccion not in ["MiStock", "Admin", "MisPedidos"]:
    st.subheader(f"📍 Sector: {st.session_state.seccion}")

# --- PANTALLA: MIS ÚLTIMOS 3 PEDIDOS ---
if st.session_state.seccion == "MisPedidos":
    st.markdown("""
        <div class="app-header" style="padding: 14px 18px; margin-bottom: 14px;">
            <div>
                <h2 style="font-size: 19px;">📋 Mis Últimos 3 Pedidos</h2>
                <p>Historial reciente agrupado por envío</p>
            </div>
        </div>
    """, unsafe_allow_html=True)

    try:
        df_ped = leer_pedidos().copy()
        if df_ped.empty:
            st.info("Todavía no hay pedidos registrados.")
        else:
            cols_upper = {c: str(c).strip().upper() for c in df_ped.columns}
            col_dni = next((c for c, u in cols_upper.items() if "DNI" in u), None)
            col_fecha = next((c for c, u in cols_upper.items() if "FECHA" in u or "MARCA" in u), df_ped.columns[0])
            col_art = next((c for c, u in cols_upper.items() if "ART" in u or "DESC" in u), None)
            col_cant = next((c for c, u in cols_upper.items() if "CANT" in u), None)
            col_sec = next((c for c, u in cols_upper.items() if "SEC" in u), None)
            col_cod = next((c for c, u in cols_upper.items() if "COD" in u or "CÓD" in u), None)
            col_est = next((c for c, u in cols_upper.items() if "EST" in u), None)

            if not col_dni:
                st.warning("⚠️ No se encontró la columna de DNI en la hoja de respuestas.")
            else:
                df_ped['_dni_limpio'] = df_ped[col_dni].apply(limpiar_dni)
                mis_ped = df_ped[df_ped['_dni_limpio'] == dni_actual].copy()

                if mis_ped.empty:
                    st.info("Todavía no registrás pedidos enviados con tu DNI.")
                else:
                    mis_ped['_fecha_str'] = mis_ped[col_fecha].astype(str).str.strip()
                    mis_ped['_grupo'] = mis_ped['_fecha_str'].str.slice(0, 16)

                    grupos_unicos = list(dict.fromkeys(mis_ped['_grupo'].tolist()))
                    ultimos_3_grupos = grupos_unicos[-3:][::-1]

                    for grupo in ultimos_3_grupos:
                        df_grupo = mis_ped[mis_ped['_grupo'] == grupo]
                        primera = df_grupo.iloc[0]

                        fecha_txt = str(primera.get(col_fecha, grupo)).strip()
                        sec_txt = str(primera.get(col_sec, "")).strip() if col_sec else ""
                        est_txt = str(primera.get(col_est, "")).strip() if col_est else ""

                        sec_html = f'<span class="badge-motivo">{sec_txt}</span>' if sec_txt and sec_txt.lower() != "nan" else ""
                        est_html = f'<span style="font-size: 11px; color: #0f766e; font-weight: 600; margin-left: 6px;">· {est_txt}</span>' if est_txt and est_txt.lower() != "nan" else ""

                        items_html = ""
                        for _, row in df_grupo.iterrows():
                            art_txt = str(row.get(col_art, "Sin detalle")).strip() if col_art else "Sin detalle"
                            cant_txt = str(row.get(col_cant, "1")).replace(".0", "").strip() if col_cant else "1"
                            cod_txt = str(row.get(col_cod, "")).replace(".0", "").strip() if col_cod else ""
                            cod_html = f'<span class="badge-code">{cod_txt}</span> ' if cod_txt and cod_txt.lower() != "nan" else ""

                            items_html += (
                                '<div style="display:flex; justify-content:space-between; align-items:center; padding:7px 0; border-top:1px solid #f1f5f9;">'
                                f'<div style="font-size:13px; color:#1e293b; font-weight:500; padding-right:10px;">{cod_html}{art_txt}</div>'
                                f'<div style="background:#eff6ff; color:#1d4ed8; font-weight:700; font-size:13px; padding:3px 10px; border-radius:8px; white-space:nowrap;">x{cant_txt}</div>'
                                '</div>'
                            )

                        html_card = (
                            '<div style="background:#ffffff; border:1px solid #e2e8f0; border-radius:12px; padding:12px 14px; margin-bottom:10px; box-shadow:0 1px 2px rgba(15,23,42,0.04);">'
                            '<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">'
                            f'<div style="font-size:12px; color:#64748b; font-weight:600;">🕒 {fecha_txt} {sec_html}{est_html}</div>'
                            f'<div style="font-size:11px; color:#64748b;">{len(df_grupo)} ítems</div>'
                            '</div>'
                            f'{items_html}'
                            '</div>'
                        )
                        st.markdown(html_card, unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Error al leer los pedidos: {e}")

    st.stop()

# --- PANTALLA: PANEL DE ADMINISTRACIÓN ---
if st.session_state.seccion == "Admin":
    ADMINS = ["3333333"]
    if dni_actual not in ADMINS:
        st.error("🚫 No tenés permisos para ver esta sección.")
        st.stop()

    st.markdown("""
        <div class="app-header" style="padding: 14px 18px; margin-bottom: 14px;">
            <div>
                <h2 style="font-size: 19px;">⚙️ Panel de Administración</h2>
                <p>Control de autorizaciones, claves, avisos, topes y métricas</p>
            </div>
        </div>
    """, unsafe_allow_html=True)

    tab_a1, tab_a2, tab_a3, tab_a4, tab_a5 = st.tabs([
        "🔓 AUTORIZACIONES",
        "🔑 RESETEAR CLAVE",
        "📢 AVISOS",
        "📏 TOPES",
        "📊 MÉTRICAS"
    ])

    with tab_a1:
        try:
            df_auth = leer_autorizaciones().copy()
            df_auth['DNI'] = df_auth['DNI'].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()

            lista_dnis = df_auth['DNI'].tolist()
            dni_sel = st.selectbox("Seleccioná el DNI del técnico:", lista_dnis, key="adm_dni_auth")
            estado_actual = df_auth.loc[df_auth['DNI'] == dni_sel, 'Estado'].values[0]
            st.info(f"Estado actual: **{estado_actual}**")

            c1, c2 = st.columns(2)
            if c1.button("✅ Habilitar (extra hoy hasta 16 hs)", use_container_width=True):
                tz_ba = pytz.timezone('America/Argentina/Buenos_Aires')
                hoy_str = datetime.now(tz_ba).strftime("%d/%m/%Y")
                df_auth.loc[df_auth['DNI'] == dni_sel, 'Estado'] = f"extra_{hoy_str}"
                conn.update(worksheet="Autorizaciones", data=df_auth)
                leer_autorizaciones.clear()
                st.success(f"DNI {dni_sel} habilitado hasta las 16:00 hs de hoy.")
                time.sleep(1)
                st.rerun()

            if c2.button("🚫 Bloquear", use_container_width=True):
                df_auth.loc[df_auth['DNI'] == dni_sel, 'Estado'] = "bloqueado"
                conn.update(worksheet="Autorizaciones", data=df_auth)
                leer_autorizaciones.clear()
                st.warning(f"DNI {dni_sel} bloqueado.")
                time.sleep(1)
                st.rerun()
        except Exception as e:
            st.error(f"Error al leer Autorizaciones: {e}")

    with tab_a2:
        try:
            df_db = leer_tecnicos().copy()
            df_db['DNI'] = df_db['DNI'].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()

            opciones_tec = [
                f"{row['DNI']} - {row.get('Nombre', '')} {row.get('Apellido', '')}"
                for _, row in df_db.iterrows()
            ]
            tec_sel = st.selectbox("Seleccioná el técnico para blanquearle la clave:", opciones_tec, key="adm_tec_pass")
            dni_reset = tec_sel.split(" - ")[0].strip()

            st.caption("Al blanquearla, el técnico podrá entrar con su DNI en **Registrarme** y crear una contraseña nueva.")
            if st.button("🧹 BLANQUEAR CONTRASEÑA", type="primary", use_container_width=True):
                df_db.loc[df_db['DNI'] == dni_reset, 'Contrasena'] = ""
                conn.update(worksheet="DB_Tecnicos", data=df_db)
                leer_tecnicos.clear()
                registrar_log(nombre_completo, dni_actual, "ADMIN_RESET_CLAVE", "Admin", f"DNI reseteado: {dni_reset}")
                st.success(f"✅ Contraseña blanqueada para DNI {dni_reset}.")
        except Exception as e:
            st.error(f"Error al leer DB_Tecnicos: {e}")

    with tab_a3:
        st.markdown('<div class="section-label">Enviar nuevo aviso</div>', unsafe_allow_html=True)
        with st.form("form_nuevo_aviso", clear_on_submit=True):
            tipo_aviso = st.radio(
                "Destinatarios:",
                ["TODOS (Aviso general rojo)", "Personal por DNI (Mensaje azul)"],
                horizontal=True
            )
            dni_dest = st.text_input(
                "DNI destino (si es personal; si son varios, separalos con coma):",
                placeholder="Ej: 38554268"
            ).strip()
            msg_aviso = st.text_area("Mensaje:", placeholder="Escribí el aviso que querés mostrar...")
            veces_aviso = st.number_input("¿Cuántas veces debe aparecerle al usuario?", min_value=1, max_value=10, value=1, step=1)

            if st.form_submit_button("📤 PUBLICAR AVISO", type="primary", use_container_width=True):
                if not msg_aviso.strip():
                    st.error("⚠️ El mensaje no puede estar vacío.")
                else:
                    try:
                        df_av = conn.read(worksheet="Avisos", ttl=0).dropna(how='all')
                        tz_ba = pytz.timezone('America/Argentina/Buenos_Aires')
                        nuevo_id = f"AV_{datetime.now(tz_ba).strftime('%Y%m%d_%H%M%S')}"
                        destino_final = "TODOS" if tipo_aviso.startswith("TODOS") else dni_dest

                        if not tipo_aviso.startswith("TODOS") and not destino_final:
                            st.error("⚠️ Indicá al menos un DNI destino para el mensaje personal.")
                        else:
                            nueva_fila = pd.DataFrame([{
                                "ID_Aviso": nuevo_id,
                                "Activo": "SI",
                                "Mensaje": msg_aviso.strip(),
                                "DNI_Destino": destino_final,
                                "Cada_N_Inicios": int(veces_aviso)
                            }])
                            df_av_upd = pd.concat([df_av, nueva_fila], ignore_index=True)
                            conn.update(worksheet="Avisos", data=df_av_upd)
                            leer_avisos.clear()
                            st.success(f"✅ Aviso publicado (ID: {nuevo_id}).")
                            time.sleep(1)
                            st.rerun()
                    except Exception as e:
                        st.error(f"Error al publicar aviso: {e}")

        st.divider()
        st.markdown('<div class="section-label">Gestionar avisos existentes</div>', unsafe_allow_html=True)
        try:
            df_av_list = conn.read(worksheet="Avisos", ttl=0).dropna(how='all')
            if df_av_list.empty:
                st.info("No hay avisos cargados.")
            else:
                df_av_list['ID_Aviso'] = df_av_list['ID_Aviso'].astype(str).str.strip()
                opciones_av = [
                    f"{row['ID_Aviso']} | [{row.get('Activo', 'NO')}] | {str(row.get('Mensaje', ''))[:45]}"
                    for _, row in df_av_list.iterrows()
                ]
                av_sel = st.selectbox("Seleccioná un aviso:", opciones_av, key="adm_av_sel")
                id_sel = av_sel.split(" | ")[0].strip()

                c_on, c_off = st.columns(2)
                if c_on.button("✅ Activar", use_container_width=True):
                    df_av_list.loc[df_av_list['ID_Aviso'] == id_sel, 'Activo'] = "SI"
                    conn.update(worksheet="Avisos", data=df_av_list)
                    leer_avisos.clear()
                    st.success(f"Aviso {id_sel} activado.")
                    time.sleep(1)
                    st.rerun()
                if c_off.button("🚫 Desactivar", use_container_width=True):
                    df_av_list.loc[df_av_list['ID_Aviso'] == id_sel, 'Activo'] = "NO"
                    conn.update(worksheet="Avisos", data=df_av_list)
                    leer_avisos.clear()
                    st.warning(f"Aviso {id_sel} desactivado.")
                    time.sleep(1)
                    st.rerun()
        except Exception as e:
            st.error(f"Error al leer Avisos: {e}")

    with tab_a4:
        st.markdown('<div class="section-label">Modificar tope máximo de Materiales</div>', unsafe_allow_html=True)
        topes_actuales = obtener_topes_activos()

        mat_sel = st.selectbox("Elegí el material:", listas["Materiales"], key="adm_mat_tope")
        cod_sel = mat_sel.split(" | ")[0].strip()
        tope_hoy = topes_actuales.get(cod_sel, 0)

        st.info(f"Código **{cod_sel}** — Tope actual: **{tope_hoy}**")
        nuevo_tope = st.number_input("Nuevo tope máximo:", min_value=0, step=1, value=int(tope_hoy), key="adm_nuevo_tope")

        if st.button("💾 GUARDAR NUEVO TOPE", type="primary", use_container_width=True):
            try:
                df_t = leer_topes().copy()
                if df_t.empty:
                    df_t = pd.DataFrame(columns=["Codigo", "Tope"])
                df_t["Codigo"] = df_t["Codigo"].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()

                if cod_sel in df_t["Codigo"].values:
                    df_t.loc[df_t["Codigo"] == cod_sel, "Tope"] = int(nuevo_tope)
                else:
                    nueva_t = pd.DataFrame([{"Codigo": str(cod_sel), "Tope": int(nuevo_tope)}])
                    df_t = pd.concat([df_t, nueva_t], ignore_index=True)

                conn.update(worksheet="Topes", data=df_t)
                leer_topes.clear()
                registrar_log(nombre_completo, dni_actual, "ADMIN_CAMBIO_TOPE", "Admin", f"{cod_sel}: {tope_hoy} -> {int(nuevo_tope)}")
                st.success(f"✅ Tope de **{cod_sel}** actualizado a **{int(nuevo_tope)}**.")
                time.sleep(1)
                st.rerun()
            except Exception as e:
                st.error(f"Error al guardar en la hoja Topes: {e}")

    with tab_a5:
        st.markdown('<div class="section-label">Resumen en tiempo real</div>', unsafe_allow_html=True)
        try:
            df_ped = leer_pedidos().copy()
            df_tec = leer_tecnicos().copy()

            if df_ped.empty:
                st.info("Todavía no hay pedidos registrados para generar métricas.")
            else:
                cols_u = {c: str(c).strip().upper() for c in df_ped.columns}
                col_dni = next((c for c, u in cols_u.items() if "DNI" in u), None)
                col_fecha = next((c for c, u in cols_u.items() if "FECHA" in u or "MARCA" in u), df_ped.columns[0])
                col_art = next((c for c, u in cols_u.items() if "ART" in u or "DESC" in u), None)
                col_cant = next((c for c, u in cols_u.items() if "CANT" in u), None)
                col_nom = next((c for c, u in cols_u.items() if "NOM" in u), None)
                col_ape = next((c for c, u in cols_u.items() if "APE" in u), None)

                tz_ba = pytz.timezone('America/Argentina/Buenos_Aires')
                ahora_ba = datetime.now(tz_ba)
                hoy_str = ahora_ba.strftime("%d/%m/%Y")
                hace_30_dias = (ahora_ba - pd.Timedelta(days=30)).replace(tzinfo=None)

                # Normalización en memoria (1 sola pasada)
                df_ped['_fecha_str'] = df_ped[col_fecha].astype(str).str.strip()
                df_ped['_dt'] = pd.to_datetime(df_ped['_fecha_str'], dayfirst=True, errors='coerce')
                df_ped['_dni_limpio'] = df_ped[col_dni].apply(limpiar_dni) if col_dni else ""
                df_ped['_cant_num'] = pd.to_numeric(df_ped[col_cant], errors="coerce").fillna(1) if col_cant else 1

                if col_nom and col_ape:
                    df_ped['_tecnico'] = (
                        df_ped[col_ape].astype(str).str.strip() + " " +
                        df_ped[col_nom].astype(str).str.strip()
                    ).str.strip()
                else:
                    df_ped['_tecnico'] = df_ped['_dni_limpio']

                # Filtros en memoria (sin lecturas extra a Google Sheets)
                df_hoy = df_ped[df_ped['_fecha_str'].str.startswith(hoy_str)]
                df_mes = df_ped[df_ped['_dt'] >= hace_30_dias]

                dnis_pidieron_hoy = set(df_hoy['_dni_limpio'].unique()) - {""}
                df_tec['_dni_limpio'] = df_tec['DNI'].apply(limpiar_dni) if 'DNI' in df_tec.columns else ""
                todos_dnis = set(df_tec['_dni_limpio'].unique()) - {""}
                dnis_faltan = todos_dnis - dnis_pidieron_hoy

                # 1. Tarjetas rápidas
                m1, m2, m3 = st.columns(3)
                m1.metric("Pidieron hoy", len(dnis_pidieron_hoy))
                m2.metric("Faltan pedir hoy", len(dnis_faltan))
                m3.metric("Unidades (últimos 30 días)", int(df_mes['_cant_num'].sum()))

                # 2. Quiénes todavía NO pidieron hoy
                if not dnis_faltan:
                    st.success("🎉 ¡Todos los técnicos ya realizaron su pedido hoy!")
                else:
                    df_faltan = df_tec[df_tec['_dni_limpio'].isin(dnis_faltan)].copy()
                    df_faltan['Técnico'] = (
                        df_faltan.get('Nombre', '').astype(str).str.strip() + " " +
                        df_faltan.get('Apellido', '').astype(str).str.strip()
                    ).str.strip()
                    with st.expander(f"⏳ Ver quiénes faltan pedir hoy ({len(df_faltan)} técnicos)", expanded=False):
                        st.dataframe(
                            df_faltan[['_dni_limpio', 'Técnico']].rename(columns={'_dni_limpio': 'DNI'}),
                            use_container_width=True,
                            hide_index=True
                        )

                st.divider()

                # 3. Dos gráficos lado a lado: Histórico vs Últimos 30 días
                col_g1, col_g2 = st.columns(2)

                with col_g1:
                    st.markdown('<div class="section-label">📦 Top 10 materiales (Histórico)</div>', unsafe_allow_html=True)
                    if col_art:
                        top_mat_hist = (
                            df_ped.groupby(col_art)['_cant_num']
                            .sum()
                            .sort_values(ascending=False)
                            .head(10)
                        )
                        st.bar_chart(top_mat_hist, use_container_width=True)
                    else:
                        st.info("No se encontró columna de Artículo.")

                with col_g2:
                    st.markdown('<div class="section-label">📅 Top 10 materiales (Últimos 30 días)</div>', unsafe_allow_html=True)
                    if col_art and not df_mes.empty:
                        top_mat_mes = (
                            df_mes.groupby(col_art)['_cant_num']
                            .sum()
                            .sort_values(ascending=False)
                            .head(10)
                        )
                        st.bar_chart(top_mat_mes, use_container_width=True)
                    else:
                        st.info("Sin pedidos en los últimos 30 días.")

                st.divider()

                # 4. Top 10 técnicos que más piden (Últimos 30 días)
                st.markdown('<div class="section-label">👷 Top 10 técnicos que más piden (Últimos 30 días)</div>', unsafe_allow_html=True)
                if not df_mes.empty:
                    top_tec_mes = (
                        df_mes.groupby('_tecnico')['_cant_num']
                        .sum()
                        .sort_values(ascending=False)
                        .head(10)
                    )
                    st.bar_chart(top_tec_mes, use_container_width=True)
                else:
                    st.info("Sin datos de técnicos en los últimos 30 días.")

                st.divider()

                # 5. Desglose: ¿Quién pidió cada material (Últimos 30 días)?
                st.markdown('<div class="section-label">🔍 Ver quién pidió cada material (Últimos 30 días)</div>', unsafe_allow_html=True)
                col_sec = next((c for c, u in cols_u.items() if "SEC" in u), None)

                if col_art and not df_mes.empty:
                    if col_sec:
                        df_mes_mat = df_mes[df_mes[col_sec].astype(str).str.strip().str.lower() == "materiales"].copy()
                    else:
                        cods_mat = set(TOPES_MATERIALES.keys())
                        df_mes_mat = df_mes[df_mes['_fecha_str'].notna()].copy()
                        cod_fila = df_mes_mat[col_art].astype(str).str.split(" | ").str[0].str.strip()
                        df_mes_mat = df_mes_mat[cod_fila.isin(cods_mat)]

                    if df_mes_mat.empty:
                        st.info("No hay pedidos de Materiales en los últimos 30 días.")
                    else:
                        mats_mes = sorted(df_mes_mat[col_art].dropna().astype(str).unique().tolist())
                        mat_consulta = st.selectbox(
                            "Elegí un material para ver el detalle:",
                            mats_mes,
                            key="adm_mat_detalle"
                        )

                        df_detalle = (
                            df_mes_mat[df_mes_mat[col_art].astype(str) == mat_consulta]
                            .groupby('_tecnico')['_cant_num']
                            .sum()
                            .sort_values(ascending=False)
                            .reset_index()
                        )
                        df_detalle.columns = ["Técnico", "Unidades pedidas"]
                        st.dataframe(df_detalle, use_container_width=True, hide_index=True)

        except Exception as e:
            st.error(f"Error al generar métricas: {e}")

    st.stop()

items = listas.get(st.session_state.seccion, [])

def obtener_stock_tecnico_dict(datos_usuario):
    """Devuelve un diccionario {codigo: cantidad_actual} para el técnico logueado."""
    stock_dict = {}
    try:
        df_stock = leer_stock().copy()
        df_stock.columns = [str(c).strip().upper() for c in df_stock.columns]

        nom = str(datos_usuario.get('Nombre', '')).strip().upper()
        ape = str(datos_usuario.get('Apellido', '')).strip().upper()
        clave_ape_nom = f"{ape} {nom}".strip()
        clave_nom_ape = f"{nom} {ape}".strip()

        col_tecnico = next(
            (c for c in df_stock.columns if c == clave_ape_nom or c == clave_nom_ape),
            None
        )
        if not col_tecnico and ape:
            primer_nom = nom.split()[0] if nom else ""
            col_tecnico = next(
                (c for c in df_stock.columns if ape in c and (not primer_nom or primer_nom in c)),
                None
            )

        if col_tecnico:
            col_cod = next((c for c in df_stock.columns if "COD" in c or "CÓD" in c), df_stock.columns[0])
            for _, row in df_stock.iterrows():
                cod = str(row.get(col_cod, '')).replace('.0', '').strip()
                val = pd.to_numeric(row.get(col_tecnico, 0), errors='coerce')
                stock_dict[cod] = int(val) if pd.notna(val) else 0
    except Exception:
        pass
    return stock_dict

# --- PANTALLA: SOLO LECTURA DEL STOCK ACTUAL DEL TÉCNICO ---
if st.session_state.seccion == "MiStock":
    try:
        df_stock = leer_stock().copy()
        df_stock.columns = [str(c).strip().upper() for c in df_stock.columns]

        nom = str(st.session_state.datos_usuario.get('Nombre', '')).strip().upper()
        ape = str(st.session_state.datos_usuario.get('Apellido', '')).strip().upper()
        clave_ape_nom = f"{ape} {nom}".strip()
        clave_nom_ape = f"{nom} {ape}".strip()

        col_tecnico = next(
            (c for c in df_stock.columns if c == clave_ape_nom or c == clave_nom_ape),
            None
        )
        if not col_tecnico and ape:
            primer_nom = nom.split()[0] if nom else ""
            col_tecnico = next(
                (c for c in df_stock.columns if ape in c and (not primer_nom or primer_nom in c)),
                None
            )

        st.markdown(f"""
            <div class="app-header" style="padding: 14px 18px; margin-bottom: 14px;">
                <div>
                    <h2 style="font-size: 19px;">📦 Mi Stock Actual</h2>
                    <p>Asignado a: <strong>{col_tecnico if col_tecnico else nombre_completo}</strong></p>
                </div>
            </div>
        """, unsafe_allow_html=True)

        if not col_tecnico:
            st.warning(f"⚠️ No se encontró una columna de stock para **{clave_ape_nom}** en la hoja Stock_Actual.")
        else:
            col_cod = next((c for c in df_stock.columns if "COD" in c or "CÓD" in c), df_stock.columns[0])
            col_art = next((c for c in df_stock.columns if "ART" in c), df_stock.columns[1])

            mi_stock = df_stock[[col_cod, col_art, col_tecnico]].copy()
            mi_stock.columns = ["Código", "Artículo", "Cantidad"]
            mi_stock = mi_stock.dropna(subset=["Artículo"])
            mi_stock["Código"] = mi_stock["Código"].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()
            mi_stock["Cantidad"] = pd.to_numeric(mi_stock["Cantidad"], errors="coerce").fillna(0).astype(int)
            mi_stock = mi_stock[mi_stock["Cantidad"] > 0]

            if mi_stock.empty:
                st.info("Actualmente no tenés stock asignado (todo en 0).")
            else:
                busqueda = st.text_input("🔍 Buscar por código o artículo...", placeholder="Ej: cable, 30032, hdmi")
                if busqueda:
                    mask = (
                        mi_stock["Artículo"].str.contains(busqueda, case=False, na=False) |
                        mi_stock["Código"].str.contains(busqueda, case=False, na=False)
                    )
                    mi_stock = mi_stock[mask]

                st.caption(f"Mostrando **{len(mi_stock)}** artículos")

                if mi_stock.empty:
                    st.warning("No se encontraron artículos que coincidan con tu búsqueda.")
                else:
                    for _, row in mi_stock.iterrows():
                        st.markdown(f"""
                            <div class="cart-row" style="justify-content: space-between; border-radius: 10px; margin-bottom: 6px; border: 1px solid #e2e8f0;">
                                <div style="padding-right: 10px;">
                                    <span class="badge-code">{row['Código']}</span>
                                    <div style="font-size: 13px; color: #1e293b; font-weight: 500; margin-top: 3px;">
                                        {row['Artículo']}
                                    </div>
                                </div>
                                <div style="background: #eff6ff; color: #1d4ed8; font-weight: 700; font-size: 15px; padding: 6px 12px; border-radius: 8px; white-space: nowrap;">
                                    {row['Cantidad']}
                                </div>
                            </div>
                        """, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Error al leer Stock_Actual: {e}")
    st.stop()

# Uso de TABS con el CSS aplicado arriba
tab1, tab2 = st.tabs(["📝 REGISTRAR", "📋 RESUMEN"])

with tab1:
    stock_actual_tec = {}
    topes_activos = {}
    if st.session_state.seccion == "Materiales":
        stock_actual_tec = obtener_stock_tecnico_dict(st.session_state.datos_usuario)
        topes_activos = obtener_topes_activos()

    CANTIDAD_FIJA_POR_CODIGO = {"30032": 305}

    sel_preview = st.selectbox("Elegir Artículo:", items, key="sel_art_preview")
    cod_preview = sel_preview.split(" | ")[0].strip() if " | " in sel_preview else ""
    es_fijo = (st.session_state.seccion == "Materiales") and (cod_preview in CANTIDAD_FIJA_POR_CODIGO)
    cant_fija = CANTIDAD_FIJA_POR_CODIGO.get(cod_preview, 1)

    if es_fijo:
        st.info(f"🔒 El código **{cod_preview}** tiene cantidad obligatoria de **{cant_fija}** unidades.")

    with st.form("f_registro", clear_on_submit=True):
        st.caption(f"Artículo seleccionado: **{sel_preview}**")
        cant = st.number_input(
            "Cantidad:",
            min_value=cant_fija if es_fijo else 1,
            max_value=cant_fija if es_fijo else None,
            step=1,
            value=cant_fija if es_fijo else 1,
            disabled=es_fijo,
        )
        motivo = ""
        if st.session_state.seccion in ["Herramientas", "Indumentaria"]:
            motivo = st.selectbox("Motivo:", ["Desgaste", "Perdido", "Nunca entregado"])

        if st.form_submit_button("AGREGAR AL RESUMEN", use_container_width=True):
            sel = sel_preview
            articulo_limpio = sel.split(" | ")[-1] if " | " in sel else sel
            cod_e = sel.split(" | ")[0].strip() if " | " in sel else ""

            cant_final = CANTIDAD_FIJA_POR_CODIGO.get(cod_e, int(cant)) if st.session_state.seccion == "Materiales" else int(cant)

            if any(i['Articulo'] == articulo_limpio for i in st.session_state.carrito):
                st.warning("El artículo ya está en el resumen.")
            else:
                puede_agregar = True
                if st.session_state.seccion == "Materiales" and cod_e in topes_activos:
                    stock_hoy = stock_actual_tec.get(cod_e, 0)
                    tope_max = topes_activos[cod_e]
                    disponible = max(0, tope_max - stock_hoy)

                    if stock_hoy + cant_final > tope_max:
                        puede_agregar = False
                        if disponible == 0:
                            st.error(
                                f"🚫 **[{cod_e}] {articulo_limpio}** — No podés pedir por sobre-stock. "
                                f"Actualmente tenés **{stock_hoy}** y el tope máximo es **{tope_max}**."
                            )
                        else:
                            st.error(
                                f"🚫 **[{cod_e}] {articulo_limpio}** — No podés pedir por sobre-stock. "
                                f"Tenés **{stock_hoy}**, el tope es **{tope_max}**. "
                                f"Como máximo podés pedir **{disponible}**."
                            )

                if puede_agregar:
                    tz_ba = pytz.timezone('America/Argentina/Buenos_Aires')
                    ahora_ba = datetime.now(tz_ba).strftime("%d/%m/%Y %H:%M")

                    st.session_state.carrito.append({
                        "ID_Interno": str(uuid.uuid4())[:8],
                        "Fecha": ahora_ba,
                        "Email": st.session_state.datos_usuario.get('Email'),
                        "Nombre": st.session_state.datos_usuario.get('Nombre'),
                        "Apellido": st.session_state.datos_usuario.get('Apellido'),
                        "DNI": str(dni_actual),
                        "Codigo": str(cod_e),
                        "Articulo": articulo_limpio,
                        "Cantidad": int(cant_final),
                        "Motivo": motivo,
                    })
                    st.rerun()

with tab2:
    if not st.session_state.carrito:
        st.info("🛒 Tu resumen está vacío. Agregá artículos desde la pestaña **REGISTRAR**.")
    else:
        total_unidades = sum(item["Cantidad"] for item in st.session_state.carrito)
        m1, m2 = st.columns(2)
        m1.metric("Artículos distintos", len(st.session_state.carrito))
        m2.metric("Unidades totales", total_unidades)

        st.markdown('<div class="cart-header">Resumen del pedido</div>', unsafe_allow_html=True)

        for idx, item in enumerate(st.session_state.carrito):
            c_qty, c_info, c_del = st.columns([0.9, 6.3, 0.8])
            c_qty.markdown(
                f'<div class="cart-row" style="justify-content:center; font-weight:700;">x{item["Cantidad"]}</div>',
                unsafe_allow_html=True
            )
            cod_html = f'<span class="badge-code">{item["Codigo"]}</span> ' if item["Codigo"] else ""
            mot_html = f'<span class="badge-motivo">{item["Motivo"]}</span>' if item["Motivo"] else ""
            c_info.markdown(
                f'<div class="cart-row">{cod_html}{item["Articulo"]}{mot_html}</div>',
                unsafe_allow_html=True
            )
            if c_del.button("🗑️", key=f"del_{idx}", use_container_width=True):
                st.session_state.carrito.pop(idx)
                st.rerun()

        st.write("")
        if st.button("🚀 ENVIAR PEDIDO FINAL", type="primary", use_container_width=True):
            if not st.session_state.carrito:
                st.error("El carrito está vacío.")
            else:
                with st.spinner("Enviando pedido de forma segura..."):
                    try:
                        URL_FORM = "https://docs.google.com/forms/d/e/1FAIpQLSeNGtbC5IpMWrarbt_1GQS82aOZ4V3henxp5_NRP4vOwrss4g/formResponse"
                        headers = {"Content-Type": "application/x-www-form-urlencoded"}

                        exito_envio = True
                        for item in st.session_state.carrito:
                            payload = {
                                "entry.1052421295": str(item["ID_Interno"]),
                                "entry.86333906":   str(item["Fecha"]),
                                "entry.1798143717": str(item["Email"]),
                                "entry.381395396":  str(item["Nombre"]),
                                "entry.685831799":  str(item["Apellido"]),
                                "entry.23641309":   str(item["DNI"]),
                                "entry.1804489317": str(item["Codigo"]),
                                "entry.1081571862": str(item["Articulo"]),
                                "entry.114180891":  str(item["Cantidad"]),
                                "entry.749797592":  str(item["Motivo"]),
                                "entry.812145108":  str(st.session_state.seccion)
                            }
                            r = requests.post(URL_FORM, data=payload, headers=headers, timeout=10)
                            if r.status_code not in [200, 302]:
                                exito_envio = False

                        if exito_envio and st.session_state.seccion == "Materiales":
                            try:
                                tz_ba = pytz.timezone('America/Argentina/Buenos_Aires')
                                hoy_str = datetime.now(tz_ba).strftime("%d/%m/%Y")
                                df_auth = conn.read(worksheet="Autorizaciones", ttl=0).dropna(how='all')
                                df_auth['DNI'] = df_auth['DNI'].astype(str).str.replace(r'\.0$', '', regex=True).str.strip()
                                df_auth.loc[df_auth['DNI'] == str(dni_actual), 'Estado'] = f"bloqueado_{hoy_str}"
                                conn.update(worksheet="Autorizaciones", data=df_auth)
                                leer_autorizaciones.clear()
                            except: pass

                        if exito_envio:
                            leer_pedidos.clear()
                            st.success(f"✅ Pedido enviado correctamente.")
                            st.session_state.carrito = []
                            time.sleep(1.5)
                            st.session_state.seccion = "Menu"
                            st.rerun()
                        else:
                            st.error("❌ Falló la conexión con el servidor de Google.")

                    except Exception as e:
                        st.error(f"Error crítico: {e}")

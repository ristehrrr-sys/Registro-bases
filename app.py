import streamlit as st
from supabase import create_client
import hashlib
import secrets
import hmac
import base64
import re
import random
import io
import os
import uuid
import time
import logging
import json
import copy
import html as _html
import zipfile
import gc
from functools import lru_cache
import unicodedata
from concurrent.futures import ThreadPoolExecutor
import textwrap
from datetime import date, datetime, timezone
from urllib.parse import quote, unquote

import pandas as pd
import requests
import qrcode
from PIL import Image, ImageDraw, ImageFont, ImageOps

try:
    for _k, _v in {
        "theme.base": "light",
        "theme.primaryColor": "#17A9BD",
        "theme.backgroundColor": "#E4F6FB",
        "theme.secondaryBackgroundColor": "#D9F1F7",
        "theme.textColor": "#0B3B45",
    }.items():
        st._config.set_option(_k, _v)
except Exception:
    pass

st.set_page_config(
    page_title="Registro de Bases y Comandos",
    page_icon="\U0001f5f3\ufe0f",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
/* =========================================================
   TEMA TEAL, CELESTE Y VERDE
   ========================================================= */

:root {
  --acc: #17A9BD;
  --acc2: #0E7480;
  --acc-dark: #0B5663;
  --acc-light: #C9F0F6;
  --bg: #E4F6FB;
  --bg2: #F2FBFE;
  --card: #FFFFFF;
  --card2: #D9F1F7;
  --line: #BDE6EF;
  --text: #0B3B45;
  --muted: #4C7A85;
  --red: #DC3545;
  --yellow: #E5A323;
  --blue: #3185C7;
  color-scheme: light;
}

/* Ocultar SOLO Share, lápiz, estrella, GitHub y menú ⋮.
   NO se oculta stToolbar ni stAppToolbar: pueden contener la flechita. */
[data-testid="stToolbarActions"],
[data-testid="stMainMenu"],
[data-testid="stAppDeployButton"],
[data-testid="stHeaderActionElements"],
[data-testid="stStatusWidget"],
[data-testid="stDecoration"],
.stDeployButton,
#MainMenu,
footer,
[class*="viewerBadge"],
[class*="stToolbarActions"],
header a[href*="github.com"] {
  display: none !important;
}

/* Cabecera y barra transparentes, sin tocar su posición */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stAppToolbar"] {
  background: transparent !important;
  background-color: transparent !important;
  box-shadow: none !important;
}

/* Flechita del menú: todas las variantes según versión de Streamlit */
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapseButton"] {
  display: flex !important;
  visibility: visible !important;
  opacity: 1 !important;
  pointer-events: auto !important;
}
[data-testid="stExpandSidebarButton"] svg,
[data-testid="stSidebarCollapsedControl"] svg,
[data-testid="collapsedControl"] svg,
[data-testid="stSidebarCollapseButton"] svg {
  color: #0B5663 !important;
  fill: #0B5663 !important;
}
[data-testid="stExpandSidebarButton"]:hover,
[data-testid="stSidebarCollapsedControl"]:hover,
[data-testid="collapsedControl"]:hover {
  background: rgba(23,169,189,.14) !important;
  border-radius: 8px !important;
}

/* Fondo general */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
  background: var(--bg) !important;
  color: var(--text) !important;
}

.block-container {
  padding-top: 1.5rem !important;
  padding-bottom: 2.5rem !important;
  max-width: 1200px !important;
}

/* MENÚ LATERAL */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0B5663 0%, #0E7480 100%) !important;
  border-right: 1px solid var(--line) !important;
}
[data-testid="stSidebar"] > div:first-child {
  padding-top: 1.2rem !important;
}
[data-testid="stSidebar"] .stRadio > label {
  display: none !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
  background: transparent !important;
  border-radius: 10px !important;
  padding: 0.65rem 0.85rem !important;
  margin: 3px 0 !important;
  color: #2F6572 !important;
  font-weight: 500 !important;
  font-size: 0.92rem !important;
  transition: background .18s ease, color .18s ease !important;
  border: 1px solid transparent !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  background: rgba(23,169,189,.12) !important;
  color: #0B5663 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background: #C9F0F6 !important;
  color: #0B5663 !important;
  border-color: #8FD9E6 !important;
  font-weight: 700 !important;
}
[data-testid="stSidebar"] hr {
  border-color: var(--line) !important;
  margin: 0.8rem 0 !important;
}

/* Identidad visual del sidebar */
.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 4px 6px 18px;
  margin-bottom: 6px;
}
.sidebar-brand .logo {
  width: 40px;
  height: 40px;
  border-radius: 11px;
  background: linear-gradient(145deg, #3DD6E8, #0E7480);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  box-shadow: 0 4px 14px rgba(23,169,189,.22);
}
.sidebar-brand .title {
  font-weight: 800;
  font-size: 1.02rem;
  color: #0B3B45;
  line-height: 1.2;
}
.sidebar-brand .sub {
  font-size: 0.72rem;
  color: #4C7A85;
  margin-top: 1px;
}
.sidebar-section-label {
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: .12em;
  color: #4C7A85;
  text-transform: uppercase;
  padding: 10px 8px 6px;
}

/* TIPOGRAFÍA GENERAL */
h1, h2, h3, h4, p, span, label, .stMarkdown {
  color: var(--text) !important;
}
h1 {
  font-weight: 800 !important;
  letter-spacing: -.025em !important;
}
h2, h3 {
  font-weight: 700 !important;
  letter-spacing: -.01em !important;
}
h2 { font-size: 1.35rem !important; }
h3 { font-size: 1.1rem !important; }
hr {
  margin: 1.1rem 0 !important;
  border-color: var(--line) !important;
  opacity: .8;
}

/* BARRA SUPERIOR PERSONALIZADA */
.top {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  margin: 0 0 14px;
  border-radius: 14px;
  background: var(--card);
  border: 1px solid var(--line);
  box-shadow: 0 3px 12px rgba(38,59,64,.04);
}
.av {
  width: 46px;
  height: 46px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  color: #fff;
  flex: none;
  background: linear-gradient(160deg, #3DD6E8, #0E7480);
  box-shadow: 0 4px 12px rgba(23,169,189,.2);
}
.tt .n {
  font-weight: 800;
  font-size: 1.04rem;
  line-height: 1.2;
  color: #0B3B45;
}
.tt .s {
  font-size: .78rem;
  color: var(--muted);
  line-height: 1.3;
  margin-top: 1px;
}

/* Etiquetas */
.chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 5px 12px;
  border-radius: 999px;
  background: #C9F0F6;
  border: 1px solid #A9DFEA;
  font-size: .82rem;
  font-weight: 600;
  margin: 0 0 12px;
  color: #0B5663 !important;
}
.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--acc);
  box-shadow: 0 0 0 3px rgba(23,169,189,.18);
}

/* BOTONES GENERALES */
.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
  border: 1px solid #A9DFEA !important;
  border-radius: 10px !important;
  background: #FFFFFF !important;
  color: #0B5663 !important;
  font-weight: 650 !important;
  font-size: .9rem !important;
  min-height: 2.45rem;
  padding: .4rem 1rem !important;
  box-shadow: 0 2px 5px rgba(38,59,64,.04) !important;
  transition: background .18s ease, border-color .18s ease,
              box-shadow .18s ease, transform .18s ease !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
  background: #D9F4F9 !important;
  border-color: #17A9BD !important;
  color: #0B5663 !important;
  box-shadow: 0 3px 9px rgba(23,169,189,.12) !important;
}

/* Botones principales */
.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primaryFormSubmit"] {
  background: linear-gradient(180deg, #27AE4B, #188538) !important;
  border-color: #188538 !important;
  color: #FFFFFF !important;
  font-weight: 700 !important;
  box-shadow: 0 3px 8px rgba(24,133,56,.28) !important;
}
.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover {
  background: #188538 !important;
  border-color: #146C2E !important;
  color: #FFFFFF !important;
}

/* BOTONES DE ELIMINACIÓN */
[class*="st-key-del_"]:not([class*="st-key-del_no_"]) button,
[class*="st-key-eliminar_cred"] button,
[class*="st-key-admin_delbtn_"] button {
  background: #FFFFFF !important;
  color: var(--red) !important;
  border-color: rgba(220,53,69,.4) !important;
}
[class*="st-key-del_"]:not([class*="st-key-del_no_"]) button:hover,
[class*="st-key-eliminar_cred"] button:hover,
[class*="st-key-admin_delbtn_"] button:hover {
  background: #FFF0F1 !important;
  border-color: var(--red) !important;
}
[class*="st-key-del_si_"] button,
[class*="st-key-admin_delbtn_b_"] button,
[class*="st-key-lote_btn_borrar_"] button {
  background: #DC3545 !important;
  color: #FFFFFF !important;
  border-color: transparent !important;
}

/* MÉTRICAS Y TARJETAS */
[data-testid="stMetric"] {
  background: var(--card) !important;
  border: 1px solid var(--line) !important;
  border-radius: 14px !important;
  padding: 16px 18px !important;
  box-shadow: 0 3px 12px rgba(38,59,64,.035);
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; }
[data-testid="stMetricValue"] {
  font-weight: 800 !important;
  color: #0B3B45 !important;
}
.metric-card {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  transition: transform .15s ease, box-shadow .15s ease;
  box-shadow: 0 3px 12px rgba(38,59,64,.035);
}
.metric-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(38,59,64,.09);
}
.metric-icon {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.55rem;
  flex-shrink: 0;
}
.metric-icon.green  { background: #DDF6E9; color: #159E70; }
.metric-icon.yellow { background: #FFF4D9; color: #C58B18; }
.metric-icon.red    { background: #FDE6E8; color: #DC3545; }
.metric-icon.blue   { background: #E2F0FC; color: #3185C7; }
.metric-info .label {
  font-size: .8rem;
  color: var(--muted);
  font-weight: 500;
}
.metric-info .value {
  font-size: 1.55rem;
  font-weight: 800;
  color: #0B3B45;
  line-height: 1.2;
  margin-top: 2px;
}

/* BARRAS DE PROGRESO */
.bar-row { margin: 10px 0 14px; }
.bar-header {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  font-size: .9rem;
  margin-bottom: 5px;
}
.bar-header b { color: #0B3B45; }
.bar-track {
  height: 11px;
  background: #DDF1F6;
  border-radius: 999px;
  overflow: hidden;
}
.bar-fill {
  height: 100%;
  border-radius: 999px;
  transition: width .4s ease;
}
.bar-fill.red    { background: linear-gradient(90deg, #DC3545, #F07882); }
.bar-fill.yellow { background: linear-gradient(90deg, #D99B25, #F5C45B); }
.bar-fill.green  { background: linear-gradient(90deg, #0E7480, #3DD6E8); }

/* FORMULARIOS Y EXPANDERS */
[data-testid="stForm"] {
  border: 1px solid var(--line) !important;
  border-radius: 14px !important;
  background: var(--card) !important;
  padding: 1.1rem !important;
  max-width: 700px;
  box-shadow: 0 3px 12px rgba(38,59,64,.035);
}
[data-testid="stExpander"] {
  border: 1px solid var(--line) !important;
  border-radius: 12px !important;
  background: var(--card) !important;
  overflow: hidden;
}
[data-testid="stAlert"] {
  border-radius: 10px !important;
  border: 1px solid var(--line) !important;
}
[data-testid="stDataFrame"] {
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid var(--line);
}

/* CAMPOS DE ENTRADA */
[data-baseweb="input"],
[data-baseweb="textarea"],
[data-baseweb="select"] > div {
  border-radius: 9px !important;
  background: #FFFFFF !important;
  border-color: var(--line) !important;
}
[data-testid="stImage"] img { border-radius: 12px; }

[data-testid="stSelectbox"] [data-baseweb="select"] > div {
  min-height: 44px !important;
  border: 1px solid var(--line) !important;
  border-radius: 10px !important;
  background: #FFFFFF !important;
}

/* ADAPTACIÓN PARA CELULARES */
@media (max-width: 640px) {
  .block-container {
    padding-left: .75rem !important;
    padding-right: .75rem !important;
    padding-top: 1rem !important;
  }
  .stButton > button,
  .stDownloadButton > button,
  .stFormSubmitButton > button {
    min-height: 2.7rem;
    font-size: .88rem !important;
  }
  .metric-card { padding: 14px; gap: 12px; }
  .metric-icon {
    width: 44px;
    height: 44px;
    font-size: 1.3rem;
  }
}

/* GRAFICAS VERTICALES (estilo Supabase) */
.sb-card { border:1px solid var(--line); border-radius:12px; background:var(--card);
  padding:14px 16px 10px; margin:6px 0 16px; box-shadow:0 3px 12px rgba(38,59,64,.035); }
.sb-title { font:600 .68rem ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  letter-spacing:.08em; color:#6b7280; text-transform:uppercase; }
.sb-total { font-size:1.6rem; font-weight:600; color:#0B3B45; line-height:1.2; margin-bottom:6px; }
.sb-scroll { overflow-x:auto; padding-bottom:4px; }
.sb-plot { display:flex; align-items:flex-end; gap:14px; height:150px; min-width:100%;
  width:max-content; border-bottom:1px solid var(--line); padding:0 6px; }
.sb-col { display:flex; flex-direction:column; justify-content:flex-end; align-items:center;
  height:100%; min-width:46px; flex:1 1 46px; }
.sb-val { font:.7rem ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; color:#6b7280; margin-bottom:3px; }
.sb-bar { width:10px; min-height:2px; border-radius:2px 2px 0 0; transition:height .4s ease, opacity .2s; }
.sb-col:hover .sb-bar { opacity:.75; }
.sb-labels { display:flex; gap:14px; width:max-content; min-width:100%; padding:6px 6px 0; }
.sb-lab { min-width:46px; flex:1 1 46px; text-align:center; font:.66rem ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  color:#6b7280; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; max-width:90px; }

/* TARJETAS DE RESUMEN: icono arriba, etiqueta debajo, mismo tamaño */
.metric-card {
  flex-direction: column;
  justify-content: center;
  text-align: center;
  gap: 8px;
  min-height: 150px;
}
.metric-info { width: 100%; }
.metric-info .label { overflow-wrap: anywhere; line-height: 1.25; }

/* GRAFICAS HORIZONTALES (solo celular, nombres completos) */
.sb-h { display: block; }
.sb-hrow { padding: 8px 0; border-bottom: 1px solid var(--line); }
.sb-hrow:last-child { border-bottom: 0; }
.sb-hname { font: .74rem ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; color:#374151;
  overflow-wrap: anywhere; line-height: 1.3; margin-bottom: 5px; }
.sb-hbar { display: flex; align-items: center; gap: 10px; }
.sb-htrack { flex: 1; height: 8px; background: #DDF1F6; border-radius: 999px; overflow: hidden; }
.sb-hfill { height: 100%; min-width: 2px; border-radius: 999px; transition: width .4s ease; }
.sb-hval { font: .75rem ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; color:#6b7280;
  min-width: 1.6em; text-align: right; }

/* Laptop / pantalla ancha: nombre completo a la izquierda y barra a la derecha */
@media (min-width: 641px) and (pointer: fine) {
  .sb-hrow { display: grid; grid-template-columns: minmax(200px, 34%) 1fr;
    align-items: center; column-gap: 16px; padding: 7px 0; }
  .sb-hname { margin-bottom: 0; text-align: right; }
  .sb-htrack { height: 12px; }
}

@media (max-width: 640px), (pointer: coarse) {
  /* Tarjetas de resumen en 2 x 2 (celular, tambien en "modo escritorio") */
  [data-testid="stHorizontalBlock"]:has(.metric-card) {
    flex-wrap: wrap !important;
    gap: 12px !important;
  }
  [data-testid="stHorizontalBlock"]:has(.metric-card) > [data-testid="stColumn"],
  [data-testid="stHorizontalBlock"]:has(.metric-card) > [data-testid="column"] {
    flex: 1 1 calc(50% - 12px) !important;
    min-width: calc(50% - 12px) !important;
    width: calc(50% - 12px) !important;
  }
  .metric-card { min-height: 165px; padding: 14px 10px; }
  .metric-info .label { min-height: 2.5em; display: flex; align-items: center; justify-content: center; }

  /* Graficas: en celular se muestran horizontales y legibles */
  .sb-scroll { display: none; }
  .sb-h { display: block; }
}

/* ===== FORZAR MODO CLARO (el celular en modo oscuro volvia todo negro) ===== */
html, body, .stApp { color-scheme: light !important; }
.stApp, .stApp p, .stApp label, .stApp span, .stApp li,
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] * { color: var(--text); }
[data-testid="stAlert"] { background: #FFF8E1 !important; }
[data-testid="stAlert"] * { color: #0B3B45 !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) { background: #E8F3FC !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) { background: #E6F7EE !important; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) { background: #FDECEE !important; }
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea,
[data-baseweb="select"] *, [data-testid="stNumberInput"] input {
  background-color: #FFFFFF !important; color: #0B3B45 !important; -webkit-text-fill-color: #0B3B45 !important; }
input::placeholder, textarea::placeholder { color: #7FA3AD !important; -webkit-text-fill-color: #7FA3AD !important; }
[data-baseweb="input"] > div, [data-baseweb="base-input"] { background: #FFFFFF !important; }
[data-baseweb="popover"] *, [data-baseweb="menu"], [role="listbox"], [role="option"] { background: #FFFFFF !important; color: #0B3B45 !important; }
[data-baseweb="select"] svg { fill: #4C7A85 !important; }
[data-testid="stFileUploader"] section, [data-testid="stFileUploaderDropzone"] { background: #F2FBFE !important; border: 1px dashed var(--line) !important; }
[data-testid="stFileUploader"] * { color: #0B3B45 !important; }
[data-testid="stFileUploader"] button { background: #FFFFFF !important; border: 1px solid var(--line) !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] * { color: #0B3B45 !important; }
[data-testid="stCheckbox"] label, [data-testid="stRadio"] label { color: #0B3B45 !important; }

/* ===== Menú lateral teal: letras claras ===== */
[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] label * { color: #E6F9FC !important; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  background: rgba(255,255,255,.12) !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover,
[data-testid="stSidebar"] [role="radiogroup"] label:hover * { color: #FFFFFF !important; }
[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background: #FFFFFF !important;
  border-color: #FFFFFF !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"] *,
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * { color: #0B5663 !important; }
.sidebar-brand .title { color: #FFFFFF !important; }
.sidebar-brand .sub { color: #A6E9F2 !important; }
.sidebar-section-label { color: #7FDCE8 !important; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.22) !important; }
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] svg { color: #FFFFFF !important; fill: #FFFFFF !important; }
/* cuadros blancos dentro del menú (memoria, cerrar sesión): letra oscura */
[data-testid="stSidebar"] [data-testid="stExpander"] *,
[data-testid="stSidebar"] .stButton button,
[data-testid="stSidebar"] .stButton button * { color: #0B3B45 !important; }
</style>
""", unsafe_allow_html=True)

# Color de la barra del navegador en el celular (Chrome Android). Si no lo admite, se ignora.
import streamlit.components.v1 as _components
_components.html(
    "<script>try{var d=window.parent.document,m=d.querySelector('meta[name=\"theme-color\"]');"
    "if(!m){m=d.createElement('meta');m.name='theme-color';d.head.appendChild(m);}"
    "m.content='#0B5663';}catch(e){}</script>", height=0)
st.markdown("""<style>
[data-testid="stElementContainer"]:has(iframe[height="0"]) { position:absolute; height:0; margin:0; overflow:hidden; }
</style>""", unsafe_allow_html=True)

# ---------------------------------------------------------------------
# CONFIGURACION Y CONEXION
# ---------------------------------------------------------------------
@st.cache_resource
def conectar_supabase():
    url = st.secrets["SUPABASE_URL"].strip()
    # En Streamlit Cloud configura SUPABASE_KEY con la clave service_role
    # SOLO en Secrets del servidor. Nunca la publiques en GitHub ni en el navegador.
    key = st.secrets["SUPABASE_KEY"].strip()
    return create_client(url, key)
 
try:
    supabase = conectar_supabase()
except Exception:
    st.error("No se pudo conectar con Supabase. Revisa SUPABASE_URL y SUPABASE_KEY en Secrets.")
    st.stop()
 
BUCKET_FOTOS = "fotos_integrantes"
BUCKET_PLANTILLAS = "plantillas_credenciales"
APP_PUBLIC_URL = st.secrets.get("APP_PUBLIC_URL", "").strip().rstrip("/")
# Consulta publica del QR: False = solo se ve la credencial. True = tambien foto, nombre, cargo y bases arriba.
MOSTRAR_DATOS_EN_VERIFICACION = False
 
# ---------------------------------------------------------------------
# GEOGRAFIA PUNO
# ---------------------------------------------------------------------
DISTRITOS_PUNO = {
    "Az\u00e1ngaro": ["Achaya", "Arapa", "Asillo", "Az\u00e1ngaro", "Caminaca", "Chupa", "Jos\u00e9 Domingo Choquehuanca", "Mu\u00f1ani", "Potoni", "Sam\u00e1n", "San Ant\u00f3n", "San Jos\u00e9", "San Juan de Salinas", "Santiago de Pupuja", "Tirapata"],
    "Carabaya": ["Ajoyani", "Ayapata", "Coasa", "Corani", "Crucero", "Ituata", "Macusani", "Ollachea", "San Gab\u00e1n", "Usicayos"],
    "Chucuito": ["Desaguadero", "Huacullani", "Juli", "Kelluyo", "Pisacoma", "Pomata", "Zepita"],
    "El Collao": ["Capazo", "Ilave", "Pilcuyo", "Santa Rosa"],
    "Huancan\u00e9": ["Cojata", "Huancan\u00e9", "Huatasani", "Inchupalla", "Pusi", "Rosaspata", "Taraco", "Vilque Chico"],
    "Lampa": ["Cabanilla", "Calapuja", "Lampa", "Nicasio", "Ocuviri", "Palca", "Parat\u00eda", "Pucar\u00e1", "Santa Luc\u00eda", "Vilavila"],
    "Melgar": ["Antauta", "Ayaviri", "Cupi", "Llalli", "Macari", "Nu\u00f1oa", "Orurillo", "Santa Rosa", "Umachiri"],
    "Moho": ["Conima", "Huayrapata", "Moho", "Tilali"],
    "Puno": ["Acora", "Amantan\u00ed", "Atuncolla", "Capachica", "Chucuito", "Coata", "Huata", "Ma\u00f1azo", "Paucarcolla", "Pichacani", "Plater\u00eda", "Puno", "San Antonio", "Tiquillaca", "Vilque"],
    "San Antonio de Putina": ["Ananea", "Pedro Vilca Apaza", "Putina", "Quilcapuncu", "Sina"],
    "San Rom\u00e1n": ["Cabana", "Cabanillas", "Caracoto", "Juliaca"],
    "Sandia": ["Alto Inambari", "Cuyocuyo", "Limbani", "Patambuco", "Phara", "Quiaca", "San Juan del Oro", "San Pedro de Putina Punco", "Sandia", "Yanahuaya"],
    "Yunguyo": ["Anapia", "Copani", "Cuturapi", "Ollaraya", "Tinicachi", "Unicachi", "Yunguyo"],
}
PROVINCIAS = sorted(DISTRITOS_PUNO.keys())
CARGOS = [
    "SECRETARIO(a) GENERAL",
    "SECRETARIO(a) DE ORGANIZACIÓN Y MOVILIZACION",
    "SECRETARIO(a) DE PRENSA Y PROPAGANDA",
    "SECRETARIO(a) DE LA MUJER",
    "SECRETARIO(a) DE JUVENTUDES",
    "SECRETARIO(a) DE ECONOMIA",
    "SECRETARIO(a) DE SERIGRAFIADO",
    "SECRETARIO(a) DE PERIFONEO Y VOLANTEO",
    "SECRETARIO(a) DE ASESORIA ELECTORAL Y DEFENSA DEL VOTO",
    "SECRETARIO(a) DE INTERVENCION GRAFICA TERRITORIAL",
    "MILITANTE",
    "Otro"
]
 
# ---------------------------------------------------------------------
# SEGURIDAD Y SESION
# ---------------------------------------------------------------------
def crear_hash(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 310000).hex()
    return f"{salt}${digest}"
 
def verificar_password(password: str, guardada: str) -> bool:
    try:
        salt, digest = guardada.split("$", 1)
        calculado = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 310000).hex()
        return hmac.compare_digest(calculado, digest)
    except (ValueError, TypeError, AttributeError):
        return False
 
def hash_texto(valor: str) -> str:
    return hashlib.sha256(valor.encode("utf-8")).hexdigest()
 
def _clave_hmac() -> bytes:
    # Recomendado: define CLAVE_HMAC (texto largo y aleatorio) en Secrets.
    # Si no existe, se deriva de SUPABASE_KEY para no romper la app.
    secreto = str(st.secrets.get("CLAVE_HMAC", "")).strip()
    if not secreto:
        secreto = "persona_key:" + str(st.secrets["SUPABASE_KEY"])
    return secreto.encode("utf-8")
 
def clave_persona(dni) -> str:
    # HMAC con clave secreta: no se puede revertir por fuerza bruta sin la clave.
    return hmac.new(_clave_hmac(), str(dni).strip().encode("utf-8"), hashlib.sha256).hexdigest()
 
def clave_persona_legacy(dni) -> str:
    # Formato anterior (SHA-256 sin clave). Solo se usa para encontrar credenciales ya emitidas.
    return hash_texto(str(dni).strip())
 
def token_credencial(dni, cred_id) -> str:
    # El codigo del QR no es aleatorio: se calcula con la clave secreta, el DNI y el id de la
    # credencial. Asi se puede volver a descargar la misma credencial sin guardar el codigo.
    mac = hmac.new(_clave_hmac(), f"token:{str(dni).strip()}:{cred_id}".encode("utf-8"),
                   hashlib.sha256).digest()
    return base64.urlsafe_b64encode(mac).decode("ascii").rstrip("=")
 
SESION_BASE_MINUTOS = 30   # cuanto dura la sesion del responsable de base al refrescar la pagina

def _firma_sesion_base(base_id, exp, password_hash) -> str:
    # La firma depende de la clave secreta y de la contrasena guardada: si cambian la contrasena, el token deja de valer.
    msg = f"sesionbase:{base_id}:{exp}:{hash_texto(str(password_hash))}"
    mac = hmac.new(_clave_hmac(), msg.encode("utf-8"), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(mac).decode("ascii").rstrip("=")

def crear_token_sesion_base(base_id, password_hash) -> str:
    exp = int(time.time()) + SESION_BASE_MINUTOS * 60
    return f"{base_id}.{exp}.{_firma_sesion_base(base_id, exp, password_hash)}"

def restaurar_sesion_base(token):
    """Devuelve la fila de la base si el token es valido y no vencio; si no, None."""
    try:
        if len(token) > 300:
            return None
        base_id, exp, firma = str(token).split(".", 2)
        if int(exp) < time.time():
            return None
        r = (supabase.table("bases_campana")
             .select("id,nombre_base,provincia,distrito,direccion,password_hash")
             .eq("id", base_id).limit(1).execute().data or [])
        if not r:
            return None
        esperada = _firma_sesion_base(r[0]["id"], exp, r[0].get("password_hash", ""))
        return r[0] if hmac.compare_digest(esperada, firma) else None
    except Exception:
        return None

def token_reproducible(dni, cred) -> bool:
    # True si la credencial se emitio con este sistema (su huella coincide con el codigo calculado).
    try:
        calculado = hash_texto(token_credencial(dni, cred["id"]))
        return hmac.compare_digest(calculado, str(cred.get("token_hash", "")))
    except Exception:
        return False
 
def admin_valido(usuario: str, password: str) -> bool:
    # Compatibilidad con los Secrets de la aplicacion anterior:
    # se acepta ADMIN_PASSWORD (texto en Secrets) o ADMIN_PASSWORD_HASH.
    esperado_usuario = str(st.secrets.get("ADMIN_USER", "")).strip()
    esperado_hash = str(st.secrets.get("ADMIN_PASSWORD_HASH", "")).strip()
    esperado_password = str(st.secrets.get("ADMIN_PASSWORD", ""))
    if not esperado_usuario or not hmac.compare_digest(usuario.strip().encode(), esperado_usuario.encode()):
        return False
    if esperado_hash:
        return verificar_password(password, esperado_hash)
    return bool(esperado_password) and hmac.compare_digest(password.encode(), esperado_password.encode())
 
MAX_INTENTOS = 5
VENTANA_SEG = 15 * 60
# Hash de relleno para que el tiempo de respuesta sea similar si el usuario no existe.
HASH_FICTICIO = "0" * 32 + "$" + "0" * 64
 
@st.cache_resource
def _registro_intentos():
    return {}
 
def segundos_bloqueo(clave: str) -> int:
    ahora = time.time()
    registro = _registro_intentos()
    recientes = [t for t in registro.get(clave, []) if ahora - t < VENTANA_SEG]
    registro[clave] = recientes
    if len(recientes) >= MAX_INTENTOS:
        return int(VENTANA_SEG - (ahora - recientes[0]))
    return 0
 
def registrar_fallo(clave: str):
    _registro_intentos().setdefault(clave, []).append(time.time())
 
def limpiar_fallos(clave: str):
    _registro_intentos().pop(clave, None)
 
def _fijar_seccion(estado, valor):
    st.session_state[estado] = valor
 
def selector(opciones, clave):
    # Botones de seccion. El activo es el de tipo "primary". Devuelve la opcion elegida.
    estado = f"{clave}_sel"
    if st.session_state.get(estado) not in opciones:
        st.session_state[estado] = opciones[0]
    try:
        contenedor = st.container(key=f"nav_{clave}")
    except TypeError:                  # Streamlit antiguo, sin claves en contenedores
        contenedor = st.container()
    with contenedor:
        cols = st.columns(len(opciones))
        for n, op in enumerate(opciones):
            cols[n].button(op, key=f"{clave}_btn_{n}", on_click=_fijar_seccion, args=(estado, op),
                           type="primary" if st.session_state[estado] == op else "secondary")
    return st.session_state[estado]
 
def _liberar_lote():
    # Se ejecuta al pulsar cualquier boton de descarga de la tanda: borra de la memoria los
    # archivos pesados (ZIP y PDF). Se conservan los contactos de WhatsApp y el resumen.
    # Los QR no se afectan: viven en la base de datos, no en estos archivos.
    archivos = st.session_state.get("lote_archivos")
    if archivos:
        for k in ("pdfs_ind", "zip", "zip_jpg", "pdf", "a4"):
            archivos.pop(k, None)
        archivos["liberado"] = True
    gc.collect()

def limpiar_sesion():
    for clave in list(st.session_state.keys()):
        if clave.startswith(("base_", "admin_", "mostrar_", "credencial_", "lote_")):
            del st.session_state[clave]
    st.session_state.base_id = None
    st.session_state.base_nombre = ""
    st.session_state.base_provincia = ""
    st.session_state.base_distrito = ""
    st.session_state.base_direccion = ""
    st.session_state.admin_autenticado = False
    st.session_state.es_admin = False
    try:
        if "s" in st.query_params:
            del st.query_params["s"]
    except Exception:
        pass
 
for k, v in {
    "base_id": None, "base_nombre": "", "base_provincia": "",
    "base_distrito": "", "base_direccion": "", "admin_autenticado": False,
    "es_admin": False
}.items():
    if k not in st.session_state:
        st.session_state[k] = v
 
# ---------------------------------------------------------------------
# DATOS
# ---------------------------------------------------------------------
def traer_todo(construir, tam=1000):
    # Supabase devuelve como maximo 1000 filas por consulta; se pide por paginas.
    filas, ini = [], 0
    while True:
        bloque = construir().range(ini, ini + tam - 1).execute().data or []
        filas.extend(bloque)
        if len(bloque) < tam:
            return filas
        ini += tam
 
def cargar_bases():
    return traer_todo(lambda: supabase.table("bases_campana")
                      .select("id,nombre_base,provincia,distrito,direccion,usuario,fecha_registro")
                      .order("nombre_base").order("id"))
 
def cargar_integrantes(base_id=None):
    def construir():
        q = (supabase.table("integrantes_base")
             .select("id,base_id,nombres,apellidos,dni,celular,cargo,fecha_registro,foto_url")
             .order("apellidos").order("id"))
        if base_id is not None:
            q = q.eq("base_id", base_id)
        return q
    return traer_todo(construir)
 
def nombre_completo(f):
    return f'{f.get("nombres", "")} {f.get("apellidos", "")}'.strip()
 
def dataframe_integrantes(filas, incluir_base=False):
    filas_salida = []
    for f in filas:
        item = {
            "Nombres": f.get("nombres", ""),
            "Apellidos": f.get("apellidos", ""),
            "DNI": f.get("dni", ""),
            "Celular": f.get("celular", ""),
            "Cargo / condici\u00f3n": f.get("cargo") or "",
            "Fecha de registro": str(f.get("fecha_registro", ""))[:10],
        }
        if incluir_base:
            item["Base ID"] = f.get("base_id", "")
        filas_salida.append(item)
    return pd.DataFrame(filas_salida)
 
MIME_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
 
def nombre_archivo_seguro(texto):
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9_-]+", "_", t).strip("_")[:60] or "sin_nombre"
 
def ubicacion_texto(base):
    texto = " / ".join(x for x in (base.get("provincia"), base.get("distrito")) if x)
    direccion = str(base.get("direccion") or "").strip()
    if direccion:
        texto = f"{texto} \u00b7 Direcci\u00f3n: {direccion}" if texto else f"Direcci\u00f3n: {direccion}"
    return texto
 
def excel_multihoja(hojas, titulo=None):
    # hojas: {nombre: DataFrame}. Encabezado con estilo, filtros, panel fijo y columnas ajustadas.
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    archivo = io.BytesIO()
    fila_ini = 2 if titulo else 0
    with pd.ExcelWriter(archivo, engine="openpyxl") as writer:
        for nombre, df in hojas.items():
            nombre = re.sub(r"[\[\]\*\?/\\:]", "-", nombre)[:31]
            df.to_excel(writer, index=False, sheet_name=nombre, startrow=fila_ini)
            ws = writer.sheets[nombre]
            enc = fila_ini + 1
            ncols = max(1, len(df.columns))
            if titulo:
                ws["A1"] = titulo
                ws["A1"].font = Font(bold=True, size=14, color="163B65")
            for c in range(1, ncols + 1):
                celda = ws.cell(row=enc, column=c)
                celda.font = Font(bold=True, color="FFFFFF")
                celda.fill = PatternFill("solid", fgColor="163B65")
                celda.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            ws.freeze_panes = f"A{enc + 1}"
            if len(df) > 0:
                ws.auto_filter.ref = f"A{enc}:{get_column_letter(ncols)}{enc + len(df)}"
            for i, col in enumerate(df.columns, start=1):
                largo = max([len(str(col))] + [len(str(v)) for v in df[col].head(500)])
                ws.column_dimensions[get_column_letter(i)].width = min(max(12, largo + 3), 50)
            for fila in ws.iter_rows(min_row=enc + 1):
                for celda in fila:
                    if isinstance(celda.value, str):
                        if celda.value.startswith("="):
                            celda.data_type = "s"   # texto, nunca formula
                        celda.number_format = "@"
    archivo.seek(0)
    return archivo.getvalue()
 
def excel_bytes(df, hoja="Registros", titulo=None):
    return excel_multihoja({hoja: df}, titulo)
 
COLUMNAS_DETALLE = ["N.\u00ba", "Base", "Provincia", "Distrito", "Direcci\u00f3n de la base", "Apellidos", "Nombres",
                    "DNI", "Celular", "Cargo / condici\u00f3n", "Fecha de registro"]
 
def dataframe_detallado(filas, mapa_bases):
    def orden(f):
        b = mapa_bases.get(f.get("base_id"), {})
        return (str(b.get("nombre_base", "")).lower(), str(f.get("apellidos", "")).lower(),
                str(f.get("nombres", "")).lower())
    salida = []
    for i, f in enumerate(sorted(filas, key=orden), start=1):
        b = mapa_bases.get(f.get("base_id"), {})
        salida.append({
            "N.\u00ba": i, "Base": b.get("nombre_base", ""), "Provincia": b.get("provincia") or "",
            "Distrito": b.get("distrito") or "", "Direcci\u00f3n de la base": b.get("direccion") or "",
            "Apellidos": f.get("apellidos", ""),
            "Nombres": f.get("nombres", ""), "DNI": f.get("dni", ""),
            "Celular": f.get("celular", ""), "Cargo / condici\u00f3n": f.get("cargo") or "",
            "Fecha de registro": str(f.get("fecha_registro", ""))[:10],
        })
    return pd.DataFrame(salida, columns=COLUMNAS_DETALLE)
 
def pdf_lista(titulo, subtitulo, miembros, con_firma=False):
    # Lista imprimible de una base. con_firma=True anade columna de firma (asistencia).
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from xml.sax.saxutils import escape
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.5*cm, rightMargin=1.5*cm,
                            topMargin=1.5*cm, bottomMargin=1.8*cm, title=titulo)
    est = getSampleStyleSheet()
    t_titulo = ParagraphStyle("t", parent=est["Title"], fontSize=15, leading=18, alignment=0,
                              textColor=colors.HexColor("#163B65"))
    t_sub = ParagraphStyle("s", parent=est["Normal"], fontSize=9.5, leading=12,
                           textColor=colors.HexColor("#444444"))
    t_celda = ParagraphStyle("c", parent=est["Normal"], fontSize=8.5, leading=10)
    t_enc = ParagraphStyle("e", parent=t_celda, textColor=colors.white, fontName="Helvetica-Bold")
 
    def p(texto, estilo=t_celda):
        return Paragraph(escape(str(texto if texto is not None else "")), estilo)
 
    ordenados = sorted(miembros, key=lambda m: (str(m.get("apellidos", "")).lower(),
                                                str(m.get("nombres", "")).lower()))
    if con_firma:
        cabecera = ["N.\u00ba", "Apellidos y nombres", "DNI", "Cargo", "Firma"]
        anchos = [1.0*cm, 6.2*cm, 2.2*cm, 3.6*cm, 5.0*cm]
    else:
        cabecera = ["N.\u00ba", "Apellidos y nombres", "DNI", "Celular", "Cargo"]
        anchos = [1.0*cm, 6.6*cm, 2.2*cm, 2.8*cm, 5.4*cm]
    filas = [[p(h, t_enc) for h in cabecera]]
    for i, m in enumerate(ordenados, start=1):
        nombre = f'{m.get("apellidos", "")}, {m.get("nombres", "")}'.strip(", ")
        if con_firma:
            filas.append([p(i), p(nombre), p(m.get("dni")), p(m.get("cargo") or ""), ""])
        else:
            filas.append([p(i), p(nombre), p(m.get("dni")), p(m.get("celular")), p(m.get("cargo") or "")])
    alturas = ([None] + [0.95*cm] * len(ordenados)) if con_firma else None
    tabla = Table(filas, colWidths=anchos, rowHeights=alturas, repeatRows=1)
    estilo = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#163B65")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]
    if not con_firma:
        estilo.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F7FB")]))
    tabla.setStyle(TableStyle(estilo))
    elementos = [p(titulo, t_titulo)]
    if subtitulo:
        elementos.append(p(subtitulo, t_sub))
    elementos.append(p(f"Total: {len(ordenados)} integrantes \u00b7 {date.today().strftime('%d/%m/%Y')}", t_sub))
    elementos += [Spacer(1, 0.4*cm), tabla]
 
    def pie(canvas, doc_):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawString(1.5*cm, 0.9*cm, "Documento con datos personales: uso interno.")
        canvas.drawRightString(A4[0] - 1.5*cm, 0.9*cm, f"P\u00e1gina {doc_.page}")
        canvas.restoreState()
 
    doc.build(elementos, onFirstPage=pie, onLaterPages=pie)
    return buf.getvalue()
 
def botones_lista(base, miembros, clave):
    # Tres descargas de la lista de una base: Excel, PDF y PDF con columna de firma.
    nombre = base.get("nombre_base", "base")
    archivo = nombre_archivo_seguro(nombre)
    ubic = ubicacion_texto(base)
    titulo = f"Lista de integrantes \u2014 {nombre}"
    df = dataframe_detallado(miembros, {base.get("id"): base})
    c1, c2, c3 = st.columns(3)
    c1.download_button("Descargar Excel",
                       excel_bytes(df, "Integrantes", titulo=f"{titulo} \u00b7 {ubic}" if ubic else titulo),
                       f"integrantes_{archivo}.xlsx", MIME_XLSX, key=f"xl_{clave}")
    try:
        c2.download_button("Descargar PDF (lista)", pdf_lista(titulo, ubic, miembros),
                           f"lista_{archivo}.pdf", "application/pdf", key=f"pdf_{clave}")
        c3.download_button("PDF para firmas / asistencia",
                           pdf_lista(titulo, ubic, miembros, con_firma=True),
                           f"firmas_{archivo}.pdf", "application/pdf", key=f"pdff_{clave}")
    except ImportError:
        st.caption("Los PDF requieren instalar reportlab (agr\u00e9galo a requirements.txt).")
    except Exception as e:
        logger.warning("PDF de lista no disponible: %r", e)
        st.caption("El PDF no est\u00e1 disponible en este momento.")
    st.caption("Estos archivos contienen datos personales (DNI y celular). Man\u00e9jalos con cuidado.")
 
logger = logging.getLogger("registro_bases")
 
# Degradados de tres colores para las barras del Resumen. Cada vez que entras a
# "Resumen" se eligen dos distintos al azar (uno por gráfica).
DEGRADADOS_BARRAS = [
    "linear-gradient(90deg,#0E7480,#3DD6E8,#27AE4B)",  # Teal, celeste y verde
    "linear-gradient(90deg,#22D3EE,#818CF8,#E879F9)",  # Aurora boreal
    "linear-gradient(90deg,#FBBF24,#FB7185,#C084FC)",  # Atardecer
    "linear-gradient(90deg,#2DD4BF,#38BDF8,#6366F1)",  # Océano profundo
    "linear-gradient(90deg,#A3E635,#34D399,#22D3EE)",  # Primavera
    "linear-gradient(90deg,#F472B6,#C084FC,#60A5FA)",  # Chicle
    "linear-gradient(90deg,#FACC15,#FB923C,#F43F5E)",  # Fuego
    "linear-gradient(90deg,#60A5FA,#8B5CF6,#EC4899)",  # Galaxia
    "linear-gradient(90deg,#34D399,#FBBF24,#FB7185)",  # Tropical
]

def grafica_supabase(titulo, items, color="#3ecf8e"):
    """Grafica de barras horizontales con el nombre COMPLETO de cada base.
    items = [(etiqueta, valor), ...]. Se muestra ordenada de mayor a menor."""
    items = sorted(items, key=lambda t: t[1], reverse=True)
    total = sum(v for _, v in items)
    mx = max([v for _, v in items] or [0])
    filas = []
    for etiqueta, valor in items:
        nombre = _html.escape(str(etiqueta))
        ancho = (valor / mx * 100) if mx else 0
        filas.append(
            f'<div class="sb-hrow" title="{nombre}: {valor}"><div class="sb-hname">{nombre}</div><div class="sb-hbar">'
            f'<div class="sb-htrack"><div class="sb-hfill" style="width:{ancho:.2f}%;background:{color}"></div></div>'
            f'<div class="sb-hval">{valor}</div></div></div>')
    st.markdown(
        f'<div class="sb-card"><div class="sb-title">{_html.escape(titulo)}</div>'
        f'<div class="sb-total">{total}</div>'
        f'<div class="sb-h">{"".join(filas)}</div></div>', unsafe_allow_html=True)


def error_supabase(mensaje, error=None):
    ref = uuid.uuid4().hex[:8]
    logger.error("[%s] %s | %r", ref, mensaje, error)
    st.error(f"{mensaje} (ref. {ref})")
    if error and st.session_state.get("es_admin"):
        st.caption(f"Detalle t\u00e9cnico (solo visible para el administrador): {str(error)[:500]}")
    st.caption("Si el problema contin\u00faa, comunica la referencia al administrador.")
 
def subir_archivo(bucket, path, contenido, content_type):
    supabase.storage.from_(bucket).upload(
        path=path, file=contenido,
        file_options={"content-type": content_type, "upsert": "true"}
    )
    return supabase.storage.from_(bucket).get_public_url(path)
 
MAX_IMG_BYTES = 8 * 1024 * 1024
FOTO_LADO_MAX = 800     # lado mas largo (px) con el que se guarda cada foto
FOTO_CALIDAD = 85       # calidad JPEG (1-100)

try:
    import cv2
    import numpy as np
except Exception:
    cv2 = None

@lru_cache(maxsize=1)
def _detector_rostros():
    return cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

def rostro_detectado(datos_jpeg):
    # True / False; None si no se pudo comprobar (por ejemplo, OpenCV no esta instalado).
    if cv2 is None:
        return None
    try:
        img = cv2.imdecode(np.frombuffer(datos_jpeg, np.uint8), cv2.IMREAD_GRAYSCALE)
        if img is None:
            return None
        img = cv2.equalizeHist(img)
        caras = _detector_rostros().detectMultiScale(img, scaleFactor=1.1, minNeighbors=3, minSize=(50, 50))
        return len(caras) > 0
    except Exception:
        return None

def memoria_servidor():
    # Memoria que usa esta app (en MB). Solo funciona en servidores Linux, como Streamlit Cloud.
    datos = {"proceso": None, "pico": None, "contenedor": None, "limite": None}
    try:
        with open("/proc/self/status") as f:
            for linea in f:
                if linea.startswith("VmRSS:"):
                    datos["proceso"] = int(linea.split()[1]) / 1024
                elif linea.startswith("VmHWM:"):
                    datos["pico"] = int(linea.split()[1]) / 1024
    except Exception:
        pass
    for ruta_uso, ruta_limite in (("/sys/fs/cgroup/memory.current", "/sys/fs/cgroup/memory.max"),
                                  ("/sys/fs/cgroup/memory/memory.usage_in_bytes", "/sys/fs/cgroup/memory/memory.limit_in_bytes")):
        try:
            with open(ruta_uso) as f:
                datos["contenedor"] = int(f.read().strip()) / 1048576
            with open(ruta_limite) as f:
                bruto = f.read().strip()
            if bruto.isdigit() and int(bruto) / 1048576 < 100000:
                datos["limite"] = int(bruto) / 1048576
            break
        except Exception:
            continue
    return datos

def _texto_foto_pendiente(estado, motivo):
    # Mensaje amable para quien falta o debe cambiar su foto (sin reproches).
    consejo = "de frente, con buena luz y fondo claro"
    if estado == "rechazada":
        m = (motivo or "").strip()
        if not m or m == "Foto inadecuada o no es un rostro":
            return f"Necesita una foto nueva: {consejo}"
        return f"Necesita una foto nueva ({m[0].lower() + m[1:]})"
    return "A\u00fan no tiene su fotograf\u00eda tama\u00f1o carnet"

def aviso_de_rostro(datos_jpeg):
    return "Sin rostro detectado" if rostro_detectado(datos_jpeg) is False else ""

_REVISION_OK = False
def foto_revision_disponible():
    # Comprueba (una vez) si ya existen en Supabase las columnas de revision de fotos.
    global _REVISION_OK
    if _REVISION_OK:
        return True
    try:
        supabase.table("integrantes_base").select("foto_estado,foto_aviso,foto_motivo").limit(1).execute()
        _REVISION_OK = True
    except Exception:
        _REVISION_OK = False
    return _REVISION_OK
 
SQL_CONFIGURACION = ("create table if not exists configuracion (clave text primary key, valor text);\n"
                     "notify pgrst, 'reload schema';")

from datetime import timedelta, time as dt_time
ZONA_PE = timezone(timedelta(hours=-5))   # Peru: UTC-5, sin horario de verano

def _config_registro():
    r = (supabase.table("configuracion").select("clave,valor")
         .in_("clave", ["registro_cerrado", "registro_cierra_en", "bases_habilitadas"]).execute().data or [])
    return {x["clave"]: x.get("valor") for x in r}

def _leer_fecha_cierre(texto):
    try:
        dt = datetime.fromisoformat(str(texto).strip())
        return dt if dt.tzinfo else dt.replace(tzinfo=ZONA_PE)
    except Exception:
        return None

def _cerrado_general(cfg):
    cerrado = str(cfg.get("registro_cerrado")) == "1"
    cierre = _leer_fecha_cierre(cfg.get("registro_cierra_en")) if cfg.get("registro_cierra_en") else None
    if cierre and datetime.now(timezone.utc) >= cierre:
        cerrado = True
    return cerrado

def _bases_hab(cfg):
    try:
        return {str(x) for x in json.loads(cfg.get("bases_habilitadas") or "[]")}
    except Exception:
        return set()

def estado_registro_base(base_id):
    """(cerrado_para_esta_base, habilitada_por_excepcion). Con el registro cerrado en general, una base
    que el administrador dejo habilitada puede seguir agregando y editando integrantes."""
    try:
        cfg = _config_registro()
    except Exception:
        return False, False
    if not _cerrado_general(cfg):
        return False, False
    if str(base_id) in _bases_hab(cfg):
        return False, True
    return True, False

def bases_habilitadas():
    try:
        return _bases_hab(_config_registro())
    except Exception:
        return set()

def fijar_bases_habilitadas(ids):
    supabase.table("configuracion").upsert(
        {"clave": "bases_habilitadas", "valor": json.dumps(sorted(str(i) for i in ids))}).execute()

def estado_registro():
    """(cerrado, disponible). 'cerrado' = cerrado a mano por el administrador, o ya llego la hora programada.
    'disponible' = existe la tabla de configuracion; si no existe, el registro sigue abierto como siempre."""
    try:
        cfg = _config_registro()
    except Exception:
        return False, False
    cerrado = str(cfg.get("registro_cerrado")) == "1"
    cierre = _leer_fecha_cierre(cfg.get("registro_cierra_en")) if cfg.get("registro_cierra_en") else None
    if cierre and datetime.now(timezone.utc) >= cierre:
        cerrado = True
    return cerrado, True

def registro_cerrado():
    return estado_registro()[0]

def cierre_programado():
    """Fecha y hora (con zona) a la que se cerrara solo el registro, o None si no hay nada programado."""
    try:
        txt = _config_registro().get("registro_cierra_en")
        return _leer_fecha_cierre(txt) if txt else None
    except Exception:
        return None

def texto_fecha_pe(dt):
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    d = dt.astimezone(ZONA_PE)
    return f"{dias[d.weekday()]} {d.strftime('%d/%m/%Y')} a las {d.strftime('%H:%M')}"

def fijar_registro_cerrado(cerrado):
    supabase.table("configuracion").upsert({"clave": "registro_cerrado", "valor": "1" if cerrado else "0"}).execute()

def programar_cierre(dt=None):
    """Programa el cierre automatico en 'dt'. Con None, quita la programacion."""
    valor = dt.astimezone(ZONA_PE).isoformat() if dt else ""
    supabase.table("configuracion").upsert({"clave": "registro_cierra_en", "valor": valor}).execute()

SQL_CARNET_DATOS = ("alter table credenciales add column if not exists datos_en_carnet text;\n"
                    "notify pgrst, 'reload schema';")
_CARNET_DATOS_OK = False
def carnet_datos_disponible():
    # Comprueba (una vez) si existe la columna que guarda con que datos se descargo cada carnet.
    global _CARNET_DATOS_OK
    if _CARNET_DATOS_OK:
        return True
    try:
        supabase.table("credenciales").select("datos_en_carnet").limit(1).execute()
        _CARNET_DATOS_OK = True
    except Exception:
        _CARNET_DATOS_OK = False
    return _CARNET_DATOS_OK

def huella_datos_carnet(persona, bases_dni):
    """Resumen corto de los datos que lleva el carnet (nombres, apellidos, DNI, cargo, base(s), provincia y distrito).
    Si alguno cambia, la huella cambia: asi se sabe que un carnet ya descargado quedo desactualizado."""
    bases_dni = bases_dni or []
    principal = next((b for b in bases_dni if b.get("id") == persona.get("base_id")), bases_dni[0] if bases_dni else {})
    partes = [persona.get("nombres"), persona.get("apellidos"), persona.get("dni"), persona.get("cargo"),
              " + ".join(sorted(str(b.get("nombre_base") or "") for b in bases_dni)),
              principal.get("provincia"), principal.get("distrito")]
    texto = "\x1f".join(" ".join(str(x or "").split()).upper() for x in partes)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]

_CARNET_FOTOS_OK = False
SQL_CARNET_FOTOS = ("alter table integrantes_base add column if not exists foto_fecha timestamptz;\n"
                    "alter table credenciales add column if not exists foto_url_en_carnet text;\n"
                    "notify pgrst, 'reload schema';")
def carnet_fotos_disponible():
    # Comprueba (una vez) si existen las columnas que registran cuando se subio cada foto
    # y con que foto se descargo cada carnet.
    global _CARNET_FOTOS_OK
    if _CARNET_FOTOS_OK:
        return True
    try:
        supabase.table("integrantes_base").select("foto_fecha").limit(1).execute()
        supabase.table("credenciales").select("foto_url_en_carnet").limit(1).execute()
        _CARNET_FOTOS_OK = True
    except Exception:
        _CARNET_FOTOS_OK = False
    return _CARNET_FOTOS_OK

def rechazar_foto(integrante, motivo):
    # Marca la foto como rechazada y la elimina del almacenamiento para liberar espacio.
    # Los datos de la persona (nombres, DNI, etc.) se conservan.
    supabase.table("integrantes_base").update(
        {"foto_url": None, "foto_estado": "rechazada", "foto_motivo": motivo, "foto_aviso": None}
    ).eq("id", integrante["id"]).execute()
    borrar_fotos([integrante.get("foto_url")])

def estado_fotos_base(base_id):
    # {id_integrante: (estado, motivo)} de una base. Vacío si aún no existen las columnas de revisión.
    if not foto_revision_disponible():
        return {}
    try:
        filas = traer_todo(lambda: supabase.table("integrantes_base")
                           .select("id,foto_estado,foto_motivo").eq("base_id", base_id))
        return {f["id"]: (f.get("foto_estado") or "pendiente", f.get("foto_motivo")) for f in filas}
    except Exception:
        return {}

def ext_imagen(archivo) -> str:
    return "png" if getattr(archivo, "type", "") == "image/png" else "jpg"
 
def procesar_foto(archivo, lado_max=None) -> bytes:
    # Valida que sea una imagen real, corrige la orientacion, reduce el tamano
    # y la guarda como JPEG nuevo (asi se eliminan metadatos EXIF/GPS).
    try:
        im = Image.open(io.BytesIO(archivo.getvalue()))
        im.load()
    except Exception:
        raise ValueError("La fotograf\u00eda no es una imagen v\u00e1lida.")
    im = ImageOps.exif_transpose(im).convert("RGB")
    lado_max = lado_max or FOTO_LADO_MAX
    im.thumbnail((lado_max, lado_max))
    salida = io.BytesIO()
    im.save(salida, format="JPEG", quality=FOTO_CALIDAD, optimize=True)
    return salida.getvalue()
 
def descargar_imagen(url):
    r = requests.get(url, timeout=25)
    r.raise_for_status()
    im = Image.open(io.BytesIO(r.content))
    im.load()
    return im.convert("RGBA")
 
# ---------------------------------------------------------------------
# PLANTILLAS
# ---------------------------------------------------------------------
def listar_plantillas():
    return (supabase.table("plantillas_credenciales")
            .select("id,nombre,frontal_path,posterior_path,activa,ancho,alto,created_at")
            .order("created_at", desc=True).execute().data or [])
 
def url_plantilla(path):
    return supabase.storage.from_(BUCKET_PLANTILLAS).get_public_url(path)
 
def guardar_plantilla(nombre, frontal, posterior=None, activa=True, diseno=None):
    pid = str(uuid.uuid4())
    frontal_path = f"{pid}/frontal.{ext_imagen(frontal)}"
    frontal_type = frontal.type or "image/png"
    subir_archivo(BUCKET_PLANTILLAS, frontal_path, frontal.getvalue(), frontal_type)
    posterior_path = None
    if posterior is not None:
        posterior_path = f"{pid}/posterior.{ext_imagen(posterior)}"
        subir_archivo(BUCKET_PLANTILLAS, posterior_path, posterior.getvalue(),
                      posterior.type or "image/png")
    if activa:
        supabase.table("plantillas_credenciales").update({"activa": False}).neq("id", pid).execute()
    supabase.table("plantillas_credenciales").insert({
        "id": pid, "nombre": nombre.strip(), "frontal_path": frontal_path,
        "posterior_path": posterior_path, "activa": activa
    }).execute()
    if diseno:
        guardar_diseno(pid, diseno)
    return pid
 
def activar_plantilla(pid):
    supabase.table("plantillas_credenciales").update({"activa": False}).neq("id", pid).execute()
    supabase.table("plantillas_credenciales").update({"activa": True}).eq("id", pid).execute()
 
# ---------------------------------------------------------------------
# CREDENCIALES QR
# ---------------------------------------------------------------------
def credencial_de_dni(dni):
    # Busca con la clave nueva (HMAC) y con la anterior, para no duplicar credenciales ya emitidas.
    claves = list({clave_persona(dni), clave_persona_legacy(dni)})
    filas = (supabase.table("credenciales")
             .select("id,integrante_id,estado,emitida_en,token_hash,descargas").in_("persona_key", claves)
             .limit(1).execute().data or [])
    return filas[0] if filas else None
 
def escribir_credencial(existente_id, fila):
    # "fila" trae un id nuevo: asi el codigo del QR cambia y el anterior deja de valer.
    if existente_id:
        try:
            supabase.table("credenciales").update(fila).eq("id", existente_id).execute()
            return
        except Exception as e:
            logger.warning("No se pudo actualizar la credencial %s; se reemplaza: %r", existente_id, e)
            supabase.table("credenciales").delete().eq("id", existente_id).execute()
    supabase.table("credenciales").insert(fila).execute()
 
def emitir_credencial(integrante, plantilla_id, cred_id, token):
    # Un DNI = una credencial.
    dni = str(integrante["dni"]).strip()
    existente = credencial_de_dni(dni)
    fila = {
        "id": cred_id,
        "integrante_id": integrante["id"],
        "persona_key": clave_persona(dni),
        "token_hash": hash_texto(token),
        "estado": "vigente",
        "plantilla_id": plantilla_id,
        "emitida_en": datetime.now(timezone.utc).isoformat()
    }
    escribir_credencial(existente["id"] if existente else None, fila)
 
def datos_bases_por_dni(dni):
    regs = (supabase.table("integrantes_base").select("base_id")
            .eq("dni", dni).execute().data or [])
    ids = list({x["base_id"] for x in regs})
    if not ids:
        return []
    return (supabase.table("bases_campana").select("id,nombre_base,provincia,distrito")
            .in_("id", ids).execute().data or [])
 
def generar_clave(n=12):
    # Sin caracteres que se confunden (0/O, 1/l/I). Siempre con letras y numeros.
    alfabeto = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789"
    while True:
        clave = "".join(secrets.choice(alfabeto) for _ in range(n))
        if re.search(r"[A-Za-z]", clave) and re.search(r"\d", clave):
            return clave
 
def ruta_de_foto(url):
    # De la URL publica de la foto saca su ruta dentro del bucket.
    if not url:
        return None
    marca = f"/{BUCKET_FOTOS}/"
    if marca not in str(url):
        return None
    return unquote(str(url).split(marca, 1)[1].split("?", 1)[0]) or None
 
def borrar_fotos(urls):
    rutas = [r for r in (ruta_de_foto(u) for u in urls) if r]
    if rutas:
        try:
            supabase.storage.from_(BUCKET_FOTOS).remove(rutas)
        except Exception as e:
            logger.warning("No se pudieron borrar fotos: %r", e)
 
def liberar_credencial(integrante):
    # Se usa cuando a una persona se le cambia el DNI: su credencial (ligada al DNI anterior)
    # pasa a otro registro de la misma persona si existe; si no, se elimina.
    dni = str(integrante["dni"]).strip()
    cred = credencial_de_dni(dni)
    if not cred or cred.get("integrante_id") != integrante["id"]:
        return
    otros = (supabase.table("integrantes_base").select("id").eq("dni", dni)
             .neq("id", integrante["id"]).limit(1).execute().data or [])
    if otros:
        supabase.table("credenciales").update({"integrante_id": otros[0]["id"]}).eq("id", cred["id"]).execute()
    else:
        supabase.table("credenciales").delete().eq("id", cred["id"]).execute()
 
def eliminar_integrantes(integrantes):
    # Elimina uno o muchos integrantes con todo lo que depende de ellos.
    if not integrantes:
        return
    ids = [i["id"] for i in integrantes]
    ids_set = set(ids)
    dni_de = {i["id"]: str(i.get("dni", "")).strip() for i in integrantes}
    # Otros registros de la misma persona que se conservan (otra base con el mismo DNI).
    conservados = {}
    dnis = [d for d in set(dni_de.values()) if d]
    for k in range(0, len(dnis), 50):
        filas = (supabase.table("integrantes_base").select("id,dni")
                 .in_("dni", dnis[k:k + 50]).execute().data or [])
        for f in filas:
            if f["id"] not in ids_set:
                conservados.setdefault(str(f["dni"]).strip(), f["id"])
    # Credenciales: pasan a otro registro de la misma persona o se eliminan.
    for k in range(0, len(ids), 100):
        creds = (supabase.table("credenciales").select("id,integrante_id")
                 .in_("integrante_id", ids[k:k + 100]).execute().data or [])
        for c in creds:
            destino = conservados.get(dni_de.get(c["integrante_id"]))
            if destino:
                supabase.table("credenciales").update({"integrante_id": destino}).eq("id", c["id"]).execute()
            else:
                supabase.table("credenciales").delete().eq("id", c["id"]).execute()
    for k in range(0, len(ids), 100):
        lote = ids[k:k + 100]
        supabase.table("asistencias").delete().in_("integrante_id", lote).execute()
        supabase.table("integrantes_base").delete().in_("id", lote).execute()
    borrar_fotos([i.get("foto_url") for i in integrantes])
 
def guardar_edicion_integrante(orig, datos, foto=None, quitar_foto=False):
    datos = dict(datos)
    foto_vieja = orig.get("foto_url")
    if foto is not None:
        path = f'{datos["base_id"]}/{uuid.uuid4().hex}.jpg'
        _bytes = procesar_foto(foto)
        datos["foto_url"] = subir_archivo(BUCKET_FOTOS, path, _bytes, "image/jpeg")
        if foto_revision_disponible():
            datos.update({"foto_estado": "pendiente", "foto_aviso": aviso_de_rostro(_bytes), "foto_motivo": None})
        if carnet_fotos_disponible():
            datos["foto_fecha"] = datetime.now(timezone.utc).isoformat()
    elif quitar_foto:
        datos["foto_url"] = None
    supabase.table("integrantes_base").update(datos).eq("id", orig["id"]).execute()
    if datos["dni"] != str(orig["dni"]).strip():
        liberar_credencial(orig)
    if foto is not None or quitar_foto:
        borrar_fotos([foto_vieja])
 
def obtener_credencial(token):
    token_hash = hash_texto(token)
    filas = (supabase.table("credenciales")
             .select("id,integrante_id,persona_key,estado,plantilla_id,emitida_en")
             .eq("token_hash", token_hash).limit(1).execute().data or [])
    return filas[0] if filas else None
 
def descargar_bytes(url):
    r = requests.get(url, timeout=25)
    r.raise_for_status()
    return r.content
 
@st.cache_data(ttl=600, show_spinner=False)
def bytes_plantilla(path):
    # La plantilla se descarga una sola vez y se reutiliza.
    return descargar_bytes(url_plantilla(path))
 
def imagen_plantilla(path):
    im = Image.open(io.BytesIO(bytes_plantilla(path)))
    im.load()
    return im.convert("RGBA")
 
def precargar_fotos(urls, max_hilos=8):
    # Descarga las fotos en paralelo (sin tocar Streamlit dentro de los hilos).
    def bajar(u):
        try:
            im = Image.open(io.BytesIO(descargar_bytes(u)))
            im.load()
            im = im.convert("RGB")
            im.thumbnail((600, 600))
            return u, im
        except Exception:
            return u, None
    with ThreadPoolExecutor(max_workers=max_hilos) as ex:
        return dict(ex.map(bajar, urls))
 
def mapa_estados_credenciales():
    filas = traer_todo(lambda: supabase.table("credenciales")
                       .select("id,persona_key,estado,token_hash").order("id"))
    return {f["persona_key"]: f for f in filas}
 
def plantilla_activa():
    activas = [p for p in listar_plantillas() if p.get("activa")]
    if activas:
        return activas[0]
    return {"id": None, "nombre": "Plantilla predeterminada",
            "frontal_path": None, "posterior_path": None}
 
def _png(imagen):
    b = io.BytesIO()
    imagen.save(b, format="PNG")
    return b.getvalue()
 
def generar_lote(personas, plantilla, dni_bases, progreso=None, existentes=None):
    # Genera las imagenes en memoria. No toca la base de datos: eso se hace despues.
    fotos = precargar_fotos(list({p["foto_url"] for p in personas if p.get("foto_url")}))
    resultados, errores = [], []
    for i, p in enumerate(personas, start=1):
        try:
            dni_p = str(p["dni"]).strip()
            if existentes is not None:
                # Volver a descargar: se reconstruye el mismo codigo de la credencial existente.
                cred = existentes[dni_p]
                if not token_reproducible(dni_p, cred):
                    raise ValueError("credencial emitida con una versi\u00f3n anterior")
                cred_id = cred["id"]
            else:
                cred_id = str(uuid.uuid4())
            token = token_credencial(dni_p, cred_id)
            url_qr = f"{APP_PUBLIC_URL}/?verificar={quote(token)}"
            info = dni_bases.get(dni_p, [])
            principal = next((b for b in info if b["id"] == p.get("base_id")), info[0] if info else {})
            datos = dict(p)
            datos["nombre_base"] = ", ".join(b["nombre_base"] for b in info)
            datos["provincia"] = principal.get("provincia") or ""
            datos["distrito"] = principal.get("distrito") or ""
            foto = fotos.get(p.get("foto_url"))
            frente = _png(componer_credencial(datos, plantilla, url_qr, "frontal", foto_img=foto))
            reverso = None
            if plantilla.get("posterior_path"):
                reverso = _png(componer_credencial(datos, plantilla, url_qr, "posterior", foto_img=foto))
            resultados.append({"persona": p, "token": token, "cred_id": cred_id,
                               "frente_png": frente, "reverso_png": reverso})
        except Exception as e:
            logger.warning("Credencial no generada (integrante %s): %r", p.get("id"), e)
            errores.append(p)
        if progreso:
            progreso(i, len(personas))
    return resultados, errores
 
def guardar_credenciales_lote(resultados, plantilla_id):
    ahora = datetime.now(timezone.utc).isoformat()
    por_dni = {str(r["persona"]["dni"]).strip(): r for r in resultados}
    claves = {}
    for d in por_dni:
        claves[clave_persona(d)] = d
        claves[clave_persona_legacy(d)] = d
    lista = list(claves.keys())
    existentes = {}
    for i in range(0, len(lista), 40):
        filas = (supabase.table("credenciales").select("id,persona_key")
                 .in_("persona_key", lista[i:i + 40]).execute().data or [])
        for f in filas:
            existentes[claves[f["persona_key"]]] = f["id"]
    nuevos = []
    for dni, r in por_dni.items():
        fila = {"id": r["cred_id"], "integrante_id": r["persona"]["id"], "persona_key": clave_persona(dni),
                "token_hash": hash_texto(r["token"]), "estado": "vigente",
                "plantilla_id": plantilla_id, "emitida_en": ahora}
        if dni in existentes:
            escribir_credencial(existentes[dni], fila)
        else:
            nuevos.append(fila)
    for i in range(0, len(nuevos), 100):
        supabase.table("credenciales").insert(nuevos[i:i + 100]).execute()
 
PDF_IMAGENES_JPG = True   # True: los PDF llevan las imagenes en JPG (mucho mas livianos). False: PNG sin perdida.
PDF_CALIDAD_JPG = 90

def _img_pdf(png_bytes):
    # Imagen que se incrusta en los PDF: JPG calidad 90 (o el PNG original si se desactiva arriba).
    return _png_a_jpg(png_bytes, PDF_CALIDAD_JPG) if PDF_IMAGENES_JPG else png_bytes

def _png_a_jpg(png_bytes, calidad=90):
    # Convierte una imagen PNG a JPG (sin transparencia). Calidad 90 y sin reducir el color del texto.
    b = io.BytesIO()
    Image.open(io.BytesIO(png_bytes)).convert("RGB").save(b, format="JPEG", quality=calidad,
                                                          optimize=True, subsampling=0)
    return b.getvalue()

def zip_credenciales(resultados, jpg=False, calidad_jpg=90):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:   # PNG y JPG ya vienen comprimidos
        for i, r in enumerate(resultados, start=1):
            p = r["persona"]
            nombre = (f'{i:03d}_{nombre_archivo_seguro(p.get("apellidos", ""))}_'
                      f'{nombre_archivo_seguro(p.get("nombres", ""))}_{nombre_archivo_seguro(p["dni"])}')
            ext = "jpg" if jpg else "png"
            conv = (lambda b: _png_a_jpg(b, calidad_jpg)) if jpg else (lambda b: b)
            z.writestr(f"{nombre}_frente.{ext}", conv(r["frente_png"]))
            if r.get("reverso_png"):
                z.writestr(f"{nombre}_reverso.{ext}", conv(r["reverso_png"]))
    return buf.getvalue()
 
def es_secretario_general(cargo):
    c = unicodedata.normalize("NFKD", str(cargo or "")).encode("ascii", "ignore").decode().upper()
    return "SECRETARI" in c and "GENERAL" in c
 
def celular_whatsapp(cel):
    d = re.sub(r"\D", "", str(cel or ""))
    return "51" + d if len(d) == 9 else d
 
def texto_celular(cel):
    d = celular_whatsapp(cel)
    if not d:
        return "sin celular"
    return f"[+{d}](https://wa.me/{d})"
 
def panel_contacto(titulo, personas):
    # Cuadro pequeno con nombre y celular (con enlace a WhatsApp).
    with st.container(border=True):
        st.caption(titulo)
        if not personas:
            st.write("Sin registrar")
        for f in personas:
            st.markdown(f"**{_html.escape(nombre_completo(f))}** \u00b7 \U0001f4f1 {texto_celular(f.get('celular'))}")
 
def secretarios_por_base(integrantes):
    # {base_id: [secretarios(as) generales]}
    d = {}
    for i in integrantes:
        if es_secretario_general(i.get("cargo")):
            d.setdefault(i.get("base_id"), []).append(i)
    return d

def enlace_whatsapp(cel, texto=""):
    d = celular_whatsapp(cel)
    if not d:
        return ""
    return f"https://wa.me/{d}" + (f"?text={quote(texto)}" if texto else "")

def dataframe_secretarios(bases, integrantes):
    # Una fila por secretario(a) general. Las bases sin secretario(a) salen como "Sin registrar".
    sg = secretarios_por_base(integrantes)
    filas = []
    for b in sorted(bases, key=lambda x: (str(x.get("provincia") or ""), str(x.get("nombre_base", "")).lower())):
        lista = sg.get(b["id"], [])
        base_datos = {"Base": b.get("nombre_base", ""), "Provincia": b.get("provincia") or "",
                      "Distrito": b.get("distrito") or "", "Direcci\u00f3n de la base": b.get("direccion") or ""}
        if not lista:
            filas.append({**base_datos, "Apellidos": "Sin registrar", "Nombres": "", "DNI": "", "Cargo / condici\u00f3n": "",
                          "Celular": "", "WhatsApp (con c\u00f3digo de pa\u00eds)": "", "Enlace de WhatsApp": ""})
        for f in lista:
            wa = celular_whatsapp(f.get("celular"))
            filas.append({**base_datos, "Apellidos": f.get("apellidos", ""), "Nombres": f.get("nombres", ""),
                          "DNI": f.get("dni", ""), "Cargo / condici\u00f3n": f.get("cargo") or "",
                          "Celular": f.get("celular", ""), "WhatsApp (con c\u00f3digo de pa\u00eds)": ("+" + wa) if wa else "",
                          "Enlace de WhatsApp": enlace_whatsapp(f.get("celular"))})
    return pd.DataFrame(filas)

def contactos_del_lote(resultados, mapa_bases, integrantes):
    # Por cada base que tiene credenciales en este lote: cantidad y secretario(a) general con su celular.
    sg = secretarios_por_base(integrantes)
    cuenta = {}
    for r in resultados:
        bid = r["persona"].get("base_id")
        cuenta[bid] = cuenta.get(bid, 0) + 1
    salida = []
    for bid, n in sorted(cuenta.items(), key=lambda kv: str(mapa_bases.get(kv[0], {}).get("nombre_base", "")).lower()):
        b = mapa_bases.get(bid, {})
        salida.append({
            "base_id": bid, "base": b.get("nombre_base", ""), "provincia": b.get("provincia") or "",
            "distrito": b.get("distrito") or "", "n": n,
            "sg": [{"nombre": nombre_completo(f), "celular": str(f.get("celular", "")).strip(),
                    "wa": celular_whatsapp(f.get("celular"))} for f in sg.get(bid, [])],
        })
    return salida

def mensaje_secretario_whatsapp(nombre, base):
    # Mensaje para el/la secretario(a) general: incluye el enlace general de descarga de carnets.
    base_limpia = re.sub(r'["\u201c\u201d]+', "", str(base or "")).strip()
    general = f"{APP_PUBLIC_URL}/?carnet=1" if APP_PUBLIC_URL else ""
    texto = f"Hola {nombre}, te env\u00edo los carnets de la base {base_limpia}."
    if general:
        texto += (" Para descargar su carnet, cada integrante debe entrar a este enlace "
                  f"y escribir su DNI: {general}")
    return texto

def dataframe_contactos_lote(contactos):
    filas = []
    for c in contactos:
        base = {"Base": c["base"], "Provincia": c["provincia"], "Distrito": c["distrito"], "Credenciales": c["n"]}
        if not c["sg"]:
            filas.append({**base, "Secretario(a) general": "Sin registrar", "Celular": "", "WhatsApp": "", "Enlace de WhatsApp": ""})
        for s_ in c["sg"]:
            msg = mensaje_secretario_whatsapp(s_["nombre"], c["base"])
            filas.append({**base, "Secretario(a) general": s_["nombre"], "Celular": s_["celular"],
                          "WhatsApp": ("+" + s_["wa"]) if s_["wa"] else "",
                          "Enlace de WhatsApp": enlace_whatsapp(s_["celular"], msg)})
    return pd.DataFrame(filas)

def texto_contacto_base(c):
    lineas = [f"Base: {c['base']}", f"Credenciales en esta carpeta: {c['n']}", ""]
    if not c["sg"]:
        lineas.append("Secretario(a) general: sin registrar")
    for s_ in c["sg"]:
        lineas.append(f"Secretario(a) general: {s_['nombre']}")
        lineas.append(f"Celular: {('+' + s_['wa']) if s_['wa'] else 'sin celular'}")
        if s_["wa"]:
            lineas.append(f"WhatsApp: https://wa.me/{s_['wa']}")
        lineas.append("")
    return "\n".join(lineas)

def mostrar_contactos_lote(contactos):
    # Tarjeta por base con el secretario(a) general y el enlace para escribirle por WhatsApp.
    with st.expander("Secretarios generales para enviar por WhatsApp", expanded=True):
        for c in contactos:
            with st.container(border=True):
                st.markdown(f"**{_html.escape(c['base'])}** \u00b7 {c['n']} credencial(es)")
                if not c["sg"]:
                    st.caption("Sin secretario(a) general registrado")
                for s_ in c["sg"]:
                    msg = mensaje_secretario_whatsapp(s_["nombre"], c["base"])
                    enlace = enlace_whatsapp(s_["celular"], msg)
                    if enlace:
                        st.markdown(f"{_html.escape(s_['nombre'])} \u00b7 +{s_['wa']} \u00b7 [Abrir WhatsApp]({enlace})")
                    else:
                        st.markdown(f"{_html.escape(s_['nombre'])} \u00b7 sin celular")

def zip_pdfs_individuales(resultados, nombres_bases=None, contactos=None):
    # Un PDF por persona (frente y reverso), dentro de una carpeta por base.
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    mm = 2.83465
    buf = io.BytesIO()
    carpetas_con_contacto = set()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for r in resultados:
            p = r["persona"]
            pdf = io.BytesIO()
            c = canvas.Canvas(pdf)
            for clave in ("frente_png", "reverso_png"):
                png = r.get(clave)
                if not png:
                    continue
                w_im, h_im = Image.open(io.BytesIO(png)).size
                pw = (85.6 if w_im >= h_im else 54) * mm
                ph = pw * h_im / w_im
                c.setPageSize((pw, ph))
                c.drawImage(ImageReader(io.BytesIO(_img_pdf(png))), 0, 0, width=pw, height=ph)
                c.showPage()
            c.save()
            nombre = (f'{nombre_archivo_seguro(p.get("apellidos", ""))}_'
                      f'{nombre_archivo_seguro(p.get("nombres", ""))}_{nombre_archivo_seguro(p["dni"])}.pdf')
            carpeta = ""
            if nombres_bases:
                nb = nombres_bases.get(p.get("base_id"))
                if nb:
                    carpeta = nombre_archivo_seguro(nb) + "/"
            z.writestr(carpeta + nombre, pdf.getvalue())
            if contactos and carpeta and carpeta not in carpetas_con_contacto:
                carpetas_con_contacto.add(carpeta)
                c_base = contactos.get(p.get("base_id"))
                if c_base:
                    z.writestr(carpeta + "LEEME_secretario_general.txt", texto_contacto_base(c_base))
    return buf.getvalue()
 
def pdf_credenciales(resultados, hoja_a4=False):
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    from reportlab.lib.pagesizes import A4
    mm = 2.83465
    cw, ch = 85.6 * mm, 54 * mm
    buf = io.BytesIO()
    if not hoja_a4:
        # Una credencial por pagina, respetando la proporcion de la imagen.
        c = canvas.Canvas(buf, pagesize=(cw, ch))
        for r in resultados:
            for clave in ("frente_png", "reverso_png"):
                png = r.get(clave)
                if not png:
                    continue
                w_im, h_im = Image.open(io.BytesIO(png)).size
                pw = (85.6 if w_im >= h_im else 54) * mm
                ph = pw * h_im / w_im
                c.setPageSize((pw, ph))
                c.drawImage(ImageReader(io.BytesIO(_img_pdf(png))), 0, 0, width=pw, height=ph)
                c.showPage()
        c.save()
        return buf.getvalue()
    # Hojas A4 con 8 credenciales (2 x 4). Primero los frentes y luego los reversos,
    # con las columnas invertidas para que coincidan al imprimir a doble cara.
    pw_a4, ph_a4 = A4
    cols, filas = 2, 4
    gap = 5 * mm
    x0 = (pw_a4 - (cols * cw + (cols - 1) * gap)) / 2
    alto_total = filas * ch + (filas - 1) * gap
    y_top = ph_a4 - (ph_a4 - alto_total) / 2
    c = canvas.Canvas(buf, pagesize=A4)
 
    def dibujar(imagenes, espejo):
        por_pagina = cols * filas
        for ini in range(0, len(imagenes), por_pagina):
            for k, png in enumerate(imagenes[ini:ini + por_pagina]):
                fila, col = divmod(k, cols)
                if espejo:
                    col = cols - 1 - col
                x = x0 + col * (cw + gap)
                y = y_top - (fila + 1) * ch - fila * gap
                c.drawImage(ImageReader(io.BytesIO(_img_pdf(png))), x, y, width=cw, height=ch,
                            preserveAspectRatio=True, anchor="c")
                c.setStrokeColorRGB(0.7, 0.7, 0.7)
                c.setLineWidth(0.3)
                c.rect(x, y, cw, ch)
            c.showPage()
 
    dibujar([r["frente_png"] for r in resultados], False)
    reversos = [r["reverso_png"] for r in resultados if r.get("reverso_png")]
    if reversos:
        dibujar(reversos, True)
    c.save()
    return buf.getvalue()
 
def crear_qr(url):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=8, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white").convert("RGB")
 
def crear_qr_ajustado(url, lado):
    # QR sin borde propio: ocupa casi todo el cuadro (deja un pequeno margen blanco) y se
    # escala con bordes nitidos (sin difuminar), para que encaje y se pueda escanear.
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=1, border=0)
    qr.add_data(url)
    qr.make(fit=True)
    matriz = qr.get_matrix()
    n = len(matriz)
    margen = max(3, int(lado * 0.06))
    area = max(n, lado - 2 * margen)
    escala = area // n
    lado_qr = escala * n if (escala >= 3 and escala * n >= 0.9 * area) else area
    base = Image.new("L", (n, n), 255)
    base.putdata([0 if celda else 255 for fila in matriz for celda in fila])
    base = base.resize((lado_qr, lado_qr), Image.NEAREST).convert("RGBA")
    fondo = Image.new("RGBA", (lado, lado), "white")
    fondo.paste(base, ((lado - lado_qr) // 2, (lado - lado_qr) // 2))
    return fondo

@lru_cache(maxsize=128)
def cargar_fuente(tamano, negrita=False):
    # Busca una fuente real en el sistema. Si el servidor no tiene ninguna, usa la
    # interna de Pillow con el tamano pedido (antes salia diminuta e ignoraba el tamano).
    def ruta(carpeta, normal, bold):
        return f"{carpeta}/{bold if negrita else normal}"
    candidatos = [
        ruta("/usr/share/fonts/truetype/dejavu", "DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
        ruta("/usr/share/fonts/truetype/liberation", "LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf"),
        ruta("/usr/share/fonts/truetype/liberation2", "LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf"),
        ruta("/usr/share/fonts/truetype/freefont", "FreeSans.ttf", "FreeSansBold.ttf"),
        ruta("/usr/share/fonts/truetype/noto", "NotoSans-Regular.ttf", "NotoSans-Bold.ttf"),
        ruta("/usr/share/fonts/opentype/noto", "NotoSans-Regular.ttf", "NotoSans-Bold.ttf"),
        "DejaVuSans-Bold.ttf" if negrita else "DejaVuSans.ttf",
        "LiberationSans-Bold.ttf" if negrita else "LiberationSans-Regular.ttf",
        "arialbd.ttf" if negrita else "arial.ttf",
    ]
    try:
        import matplotlib   # si esta instalado, trae DejaVu incluida
        base = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
        candidatos.append(os.path.join(base, "DejaVuSans-Bold.ttf" if negrita else "DejaVuSans.ttf"))
    except Exception:
        pass
    for r in candidatos:
        try:
            return ImageFont.truetype(r, tamano)
        except Exception:
            pass
    try:
        return ImageFont.load_default(size=tamano)   # Pillow 10.1 o superior
    except Exception:
        return ImageFont.load_default()
 
def ajustar_texto(dibujo, texto, fuente, ancho_max):
    texto = str(texto or "")
    palabras = texto.split()
    lineas, actual = [], ""
    for palabra in palabras:
        prueba = (actual + " " + palabra).strip()
        if dibujo.textbbox((0, 0), prueba, font=fuente)[2] <= ancho_max:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas or [""]
 
# Distribuciones predefinidas. Todas las medidas son proporciones (0 a 1) del ancho y
# del alto de la imagen, asi funcionan aunque la plantilla tenga otro tamano.
# En "campos", "y" es la altura de la linea sobre la que se escribe el dato.
DISENOS_PREDEFINIDOS = {
    # Medido sobre las plantillas "Credencial Tonconi" de 1264 x 843 px (fotos del marco y caja de QR).
    "Credencial Tonconi (segunda vuelta)": {
        "version": 1,
        "foto": {"x": 0.0411, "y": 0.3048, "w": 0.2041, "h": 0.3500},
        "qr": {"x": 0.8410, "y": 0.5101, "w": 0.1392, "h": 0.2088},
        "texto": {
            "color": "#111111", "tamano": 0.031, "negrita": True, "margen": 0.011,
            "campos": [
                {"campo": "nombres",   "x": 0.4217, "y": 0.3749, "ancho": 0.2850},
                {"campo": "apellidos", "x": 0.4217, "y": 0.4330, "ancho": 0.2850},
                {"campo": "dni",       "x": 0.4217, "y": 0.4899, "ancho": 0.2850},
                {"campo": "cargo",     "x": 0.4217, "y": 0.5480, "ancho": 0.2850},
                {"campo": "base",      "x": 0.4217, "y": 0.6062, "ancho": 0.2850},
                {"campo": "provincia", "x": 0.4217, "y": 0.6643, "ancho": 0.2850},
                {"campo": "distrito",  "x": 0.4217, "y": 0.7224, "ancho": 0.2850},
            ],
        },
    },
    "Credencial Tonconi (QR cuadrado 146)": {
        "version": 1,
        "foto": {"x": 0.0411, "y": 0.3048, "w": 0.2041, "h": 0.3500},
        "qr": {"x": 0.8512, "y": 0.5552, "w": 0.1155, "h": 0.1720},
        "texto": {
            "color": "#111111", "tamano": 0.031, "negrita": True, "margen": 0.011,
            "campos": [
                {"campo": "nombres",   "x": 0.4217, "y": 0.3749, "ancho": 0.2850},
                {"campo": "apellidos", "x": 0.4217, "y": 0.4330, "ancho": 0.2850},
                {"campo": "dni",       "x": 0.4217, "y": 0.4899, "ancho": 0.2850},
                {"campo": "cargo",     "x": 0.4217, "y": 0.5480, "ancho": 0.2850},
                {"campo": "base",      "x": 0.4217, "y": 0.6062, "ancho": 0.2850},
                {"campo": "provincia", "x": 0.4217, "y": 0.6643, "ancho": 0.2850},
                {"campo": "distrito",  "x": 0.4217, "y": 0.7224, "ancho": 0.2850},
            ],
        },
    },
    "Marcos y l\u00edneas (ejemplo Puno)": {
        "version": 1,
        "foto": {"x": 0.0410, "y": 0.3037, "w": 0.2201, "h": 0.3750},
        "qr": {"x": 0.8268, "y": 0.5381, "w": 0.1458, "h": 0.1992},
        "texto": {
            "color": "#111111", "tamano": 0.033, "negrita": True, "margen": 0.010,
            "campos": [
                {"campo": "nombres",   "x": 0.4557, "y": 0.4229, "ancho": 0.2975},
                {"campo": "apellidos", "x": 0.4557, "y": 0.4785, "ancho": 0.2975},
                {"campo": "dni",       "x": 0.4557, "y": 0.5322, "ancho": 0.2975},
                {"campo": "cargo",     "x": 0.4557, "y": 0.5879, "ancho": 0.2975},
                {"campo": "base",      "x": 0.4557, "y": 0.6406, "ancho": 0.2975},
                {"campo": "provincia", "x": 0.4557, "y": 0.6924, "ancho": 0.2975},
                {"campo": "distrito",  "x": 0.4557, "y": 0.7383, "ancho": 0.2975},
            ],
        },
    },
    # Carnet de afiliacion DIGITAL: foto a la izquierda, QR abajo a la derecha (con espacio libre al lado),
    # N\u00ba arriba a la izquierda y los datos en este orden: nombres, apellidos, DNI, cargo, base/comando,
    # provincia, distrito.
    "Carnet de afiliaci\u00f3n (Juntos por el Per\u00fa)": {
        "version": 1,
        "foto": {"x": 0.04, "y": 0.465, "w": 0.2762, "h": 0.4891},
        "qr": {"x": 0.819, "y": 0.6975, "w": 0.1524, "h": 0.2416},
        "texto": {
            "color": "#111111", "tamano": 0.034, "negrita": True, "margen": 0.004,
            "campos": [
                {"campo": "numero", "x": 0.1295, "y": 0.4046, "ancho": 0.181, "tamano": 0.06, "color": "#E85A1E"},
                {"campo": "nombres", "x": 0.4854, "y": 0.4514, "ancho": 0.467},
                {"campo": "apellidos", "x": 0.4985, "y": 0.5299, "ancho": 0.4539},
                {"campo": "dni", "x": 0.4452, "y": 0.6084, "ancho": 0.5072},
                {"campo": "cargo", "x": 0.4537, "y": 0.6869, "ancho": 0.3139},
                {"campo": "base", "x": 0.525, "y": 0.7654, "ancho": 0.2426},
                {"campo": "provincia", "x": 0.4985, "y": 0.8439, "ancho": 0.2691},
                {"campo": "distrito", "x": 0.4799, "y": 0.9224, "ancho": 0.2877},
            ],
        },
    },
}
 
# Nombres cortos SOLO para imprimir en la credencial (opcional). Clave: nombre de la base en
# MAYUSCULAS, tal como esta registrado; valor: el texto que saldra impreso. En el sistema
# la base conserva su nombre completo. Ejemplo (quita el "#" para activarlo):
NOMBRES_CORTOS_CREDENCIAL = {
    # "SECRETARIA DE SERIGRAFÍA FASE DE TONCONI": "SERIGRAFÍA TONCONI",
    # "IMAGEN INSTITUCIONAL, PROTOCOLO Y REDES SOCIALES": "IMAGEN Y REDES SOCIALES",
}

def nombre_base_credencial(nombre):
    texto = str(nombre or "").strip()
    return NOMBRES_CORTOS_CREDENCIAL.get(" ".join(texto.upper().split()), texto)

# Si una plantilla con imagen no tiene distribucion guardada, se usa esta.
DISENO_POR_DEFECTO = "Marcos y l\u00edneas (ejemplo Puno)"
 
@st.cache_data(ttl=300, show_spinner=False)
def cargar_diseno(plantilla_id):
    # La distribucion de cada plantilla se guarda como diseno.json junto a sus imagenes.
    if not plantilla_id:
        return None
    try:
        datos = supabase.storage.from_(BUCKET_PLANTILLAS).download(f"{plantilla_id}/diseno.json")
        return json.loads(datos.decode("utf-8")) or None
    except Exception:
        return None
 
def guardar_diseno(plantilla_id, diseno):
    ruta = f"{plantilla_id}/diseno.json"
    if not diseno:
        try:
            supabase.storage.from_(BUCKET_PLANTILLAS).remove([ruta])
        except Exception:
            pass
    else:
        contenido = json.dumps(diseno, ensure_ascii=False).encode("utf-8")
        try:
            subir_archivo(BUCKET_PLANTILLAS, ruta, contenido, "application/json")
        except Exception:
            subir_archivo(BUCKET_PLANTILLAS, ruta, contenido, "text/plain")
    cargar_diseno.clear()
 
def partir_texto(draw, texto, fuente, ancho_max):
    # Divide por palabras; si una palabra sola no cabe, la corta por letras.
    def mide(t):
        return draw.textbbox((0, 0), t, font=fuente)[2]
    lineas, actual = [], ""
    for palabra in str(texto).split():
        while mide(palabra) > ancho_max and len(palabra) > 1:
            if actual:
                lineas.append(actual)
                actual = ""
            corte = len(palabra) - 1
            while corte > 1 and mide(palabra[:corte]) > ancho_max:
                corte -= 1
            lineas.append(palabra[:corte])
            palabra = palabra[corte:]
        prueba = (actual + " " + palabra).strip()
        if mide(prueba) <= ancho_max:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas or [""]

def escribir_en_linea(draw, texto, x, y_base, ancho_max, tam, color, negrita=True,
                      ajuste="compacto", max_lineas=3):
    # Devuelve los pixeles extra que ocupo hacia abajo (0 si cupo en una sola linea).
    # ajuste="compacto" (por defecto): si cabe, una linea con la letra normal. Si no cabe,
    #   se escribe en DOS lineas mas pequenas dentro del mismo renglon (nada se corre de lugar);
    #   solo si ni asi cabe se corta con "...".
    # ajuste="cortar": una sola linea y la letra conserva SIEMPRE su tamano;
    #   si el texto llega al final de la linea se corta y termina en "...".
    # ajuste="envolver": la letra conserva su tamano y el texto pasa a la linea siguiente
    #   (maximo max_lineas; lo que sobre termina en "..."). Los campos de abajo bajan.
    # ajuste="reducir": achica la letra hasta el 55 %.
    if ajuste == "compacto":
        t = tam
        fuente = cargar_fuente(t, negrita)
        lineas = [str(texto)]
        if draw.textbbox((0, 0), lineas[0], font=fuente)[2] > ancho_max:
            cabe = False
            # Primero una sola linea con la letra apenas mas chica; luego dos lineas.
            for factor, max_l in ((0.92, 1), (0.85, 1), (0.78, 1), (0.72, 2), (0.66, 2), (0.60, 2)):
                t = max(10, int(tam * factor))
                fuente = cargar_fuente(t, negrita)
                lineas = partir_texto(draw, texto, fuente, ancho_max)
                if len(lineas) <= max_l:
                    cabe = True
                    break
            if not cabe:
                lineas = lineas[:2]
                ultima = lineas[-1]
                while len(ultima) > 1 and draw.textbbox((0, 0), ultima + "\u2026", font=fuente)[2] > ancho_max:
                    ultima = ultima[:-1]
                lineas[-1] = ultima.rstrip() + "\u2026"
        interlinea = int(t * 1.12)
        n = len(lineas)
        # Con dos lineas, la de abajo se acerca a la raya del renglon y la de arriba queda libre.
        baja = int(tam * 0.12) if n > 1 else 0
        for i, linea in enumerate(lineas):
            y = y_base + baja - (n - 1 - i) * interlinea
            try:
                draw.text((x, y), linea, fill=color, font=fuente, anchor="ls")
            except Exception:
                alto = draw.textbbox((0, 0), linea, font=fuente)[3]
                draw.text((x, y - alto), linea, fill=color, font=fuente)
        return 0
    if ajuste == "cortar":
        fuente = cargar_fuente(tam, negrita)
        if draw.textbbox((0, 0), texto, font=fuente)[2] > ancho_max:
            while len(texto) > 1 and draw.textbbox((0, 0), texto + "\u2026", font=fuente)[2] > ancho_max:
                texto = texto[:-1]
            texto = texto.rstrip() + "\u2026"
        lineas = [texto]
    elif ajuste == "reducir":
        t = tam
        fuente = cargar_fuente(t, negrita)
        minimo = max(10, int(tam * 0.55))
        while t > minimo and draw.textbbox((0, 0), texto, font=fuente)[2] > ancho_max:
            t -= 1
            fuente = cargar_fuente(t, negrita)
        lineas = [texto]
        if draw.textbbox((0, 0), texto, font=fuente)[2] > ancho_max:
            while len(texto) > 1 and draw.textbbox((0, 0), texto + "\u2026", font=fuente)[2] > ancho_max:
                texto = texto[:-1]
            lineas = [texto.rstrip() + "\u2026"]
    else:
        fuente = cargar_fuente(tam, negrita)
        lineas = partir_texto(draw, texto, fuente, ancho_max)
        if len(lineas) > max_lineas:
            lineas = lineas[:max_lineas]
            ultima = lineas[-1]
            while len(ultima) > 1 and draw.textbbox((0, 0), ultima + "\u2026", font=fuente)[2] > ancho_max:
                ultima = ultima[:-1]
            lineas[-1] = ultima.rstrip() + "\u2026"
    interlinea = int(tam * 1.15)
    for n, linea in enumerate(lineas):
        y = y_base + n * interlinea
        try:
            draw.text((x, y), linea, fill=color, font=fuente, anchor="ls")
        except Exception:
            alto = draw.textbbox((0, 0), linea, font=fuente)[3]
            draw.text((x, y - alto), linea, fill=color, font=fuente)
    return (len(lineas) - 1) * interlinea

def aplicar_diseno(lienzo, integrante, qr_url, diseno, foto_img=None):
    w, h = lienzo.size
    draw = ImageDraw.Draw(lienzo)
    f = diseno.get("foto")
    if f:
        fx, fy = int(f["x"] * w), int(f["y"] * h)
        fw, fh = max(1, int(f["w"] * w)), max(1, int(f["h"] * h))
        foto = None
        try:
            if foto_img is not None:
                foto = foto_img.convert("RGB")
            elif integrante.get("foto_url"):
                foto = descargar_imagen(integrante["foto_url"]).convert("RGB")
        except Exception:
            foto = None
        # Sin foto se conserva el dibujo de la plantilla (por ejemplo, la silueta).
        if foto is not None:
            lienzo.paste(ImageOps.fit(foto, (fw, fh), centering=(0.5, 0.35)), (fx, fy))
    q = diseno.get("qr")
    if q:
        bx, by = int(q["x"] * w), int(q["y"] * h)
        bw, bh = max(1, int(q["w"] * w)), max(1, int(q["h"] * h))
        lado_qr = min(bw, bh)
        qr = crear_qr_ajustado(qr_url, lado_qr)
        lienzo.alpha_composite(qr, (bx + (bw - lado_qr) // 2, by + (bh - lado_qr) // 2))
    t = diseno.get("texto") or {}
    color = t.get("color", "#111111")
    tam = max(10, int(float(t.get("tamano", 0.033)) * h))
    margen = int(float(t.get("margen", 0.006)) * h)
    valores = {
        "nombres": integrante.get("nombres"), "apellidos": integrante.get("apellidos"),
        "nombre_completo": nombre_completo(integrante), "dni": integrante.get("dni"),
        "cargo": integrante.get("cargo") or "Sin cargo", "base": nombre_base_credencial(integrante.get("nombre_base")),
        "provincia": integrante.get("provincia"), "distrito": integrante.get("distrito"),
        # N\u00ba correlativo: el id del integrante con 6 cifras (si el id no es un numero, queda vacio).
        "numero": (str(integrante.get("id")).zfill(6) if str(integrante.get("id") or "").isdigit() else ""),
    }
    ajuste = t.get("ajuste", "compacto")  # "compacto", "cortar", "envolver" o "reducir"
    desplazamiento = {}  # px que bajan los campos de una misma columna tras un texto largo
    for c in t.get("campos", []):
        texto = str(valores.get(c.get("campo")) or "").strip()
        if texto:
            columna = round(float(c["x"]), 3)
            y_base = min(int(c["y"] * h) - margen + desplazamiento.get(columna, 0), h - 4)
            extra = escribir_en_linea(draw, texto, int(c["x"] * w), y_base,
                                      max(10, int(c["ancho"] * w)),
                                      (max(10, int(float(c["tamano"]) * h)) if c.get("tamano") else tam),
                                      c.get("color", color),
                                      t.get("negrita", True), ajuste)
            desplazamiento[columna] = desplazamiento.get(columna, 0) + extra
    return lienzo.convert("RGB")
 
def foto_demo():
    im = Image.new("RGB", (400, 500), "#9DB7D5")
    d = ImageDraw.Draw(im)
    d.ellipse((130, 90, 270, 260), fill="#D9A877")
    d.ellipse((60, 290, 340, 640), fill="#35506E")
    return im
 
def eliminar_plantilla(p):
    pid = p["id"]
    # Las credenciales ya emitidas se conservan: solo dejan de apuntar a esta plantilla.
    supabase.table("credenciales").update({"plantilla_id": None}).eq("plantilla_id", pid).execute()
    supabase.table("plantillas_credenciales").delete().eq("id", pid).execute()
    rutas = [r for r in (p.get("frontal_path"), p.get("posterior_path"), f"{pid}/diseno.json") if r]
    try:
        supabase.storage.from_(BUCKET_PLANTILLAS).remove(rutas)
    except Exception as e:
        logger.warning("No se pudieron borrar los archivos de la plantilla %s: %r", pid, e)
    cargar_diseno.clear()
    bytes_plantilla.clear()
 
def bloque_eliminar(p):
    aviso = ("Se borrar\u00e1n la plantilla, sus im\u00e1genes y su distribuci\u00f3n. Las credenciales ya emitidas "
             "y sus QR siguen funcionando, pero no podr\u00e1s volver a generarlas con este dise\u00f1o.")
    if p.get("activa"):
        aviso += " Esta es la plantilla activa: mientras no actives otra, se usar\u00e1 el dise\u00f1o predeterminado."
    st.warning(f'\u00bfEliminar la plantilla \u00ab{p["nombre"]}\u00bb? ' + aviso)
    k1, k2 = st.columns(2)
    if k1.button("S\u00ed, eliminar", key=f"del_si_{p['id']}", type="primary"):
        try:
            eliminar_plantilla(p)
            st.session_state.pop(f"mostrar_del_{p['id']}", None)
            st.session_state["mostrar_msg_plantilla"] = f'Plantilla \u00ab{p["nombre"]}\u00bb eliminada.'
            st.rerun()
        except Exception as e:
            error_supabase("No se pudo eliminar la plantilla.", e)
    if k2.button("Cancelar", key=f"del_no_{p['id']}"):
        st.session_state.pop(f"mostrar_del_{p['id']}", None)
        st.rerun()
 
DISENO_AUTO = "Autom\u00e1tico (distribuci\u00f3n est\u00e1ndar)"
DISENO_JSON = "Personalizado (avanzado)"
 
def editor_diseno(p):
    actual = cargar_diseno(p["id"])
    opciones = list(DISENOS_VISIBLES)
    if actual is None:
        _def = DISENO_AFILIACION if es_plantilla_afiliacion(p) else DISENO_POR_DEFECTO
        indice = opciones.index(_def)
        st.caption("Esta plantilla a\u00fan no tiene una distribuci\u00f3n guardada: se est\u00e1 usando "
                   f"\u00ab{_def}\u00bb. Pulsa \u00abGuardar distribuci\u00f3n\u00bb para fijarla.")
    else:
        indice = 0
        coincide = False
        for i, nombre in enumerate(opciones):
            if DISENOS_PREDEFINIDOS[nombre] == actual:
                indice, coincide = i, True
        if not coincide:
            st.caption("Esta plantilla tiene guardada otra distribuci\u00f3n (antigua o autom\u00e1tica). Se conserva tal cual; "
                       "si eliges una de la lista y pulsas \u00abGuardar distribuci\u00f3n\u00bb, se reemplaza.")
    sel = st.selectbox("Distribuci\u00f3n", opciones, index=indice, key=f"dis_sel_{p['id']}")
    if sel == DISENO_AUTO:
        diseno = {"modo": "auto"}
    elif sel in DISENOS_PREDEFINIDOS:
        diseno = copy.deepcopy(DISENOS_PREDEFINIDOS[sel])
    else:
        base_json = actual if (actual and "modo" not in actual) else next(iter(DISENOS_PREDEFINIDOS.values()))
        texto = st.text_area("Dise\u00f1o (JSON, medidas entre 0 y 1)",
                             value=json.dumps(base_json, indent=1, ensure_ascii=False),
                             height=320, key=f"dis_json_{p['id']}")
        try:
            diseno = json.loads(texto)
        except ValueError:
            st.error("El JSON no es v\u00e1lido.")
            return
    c1, c2 = st.columns(2)
    if c1.button("Vista previa", key=f"dis_prev_{p['id']}"):
        muestra = {"nombres": "Juan Carlos", "apellidos": "Quispe Mamani", "dni": "12345678",
                   "cargo": "Coordinador de base", "nombre_base": "Base Los Andes Juliaca",
                   "provincia": "San Rom\u00e1n", "distrito": "Juliaca"}
        try:
            img = componer_credencial(muestra, dict(p, diseno=diseno), "https://ejemplo.pe/?verificar=demo",
                                      "frontal", foto_img=foto_demo())
            st.image(img, caption="Vista previa con datos de ejemplo")
        except Exception as e:
            error_supabase("No se pudo generar la vista previa.", e)
    if c2.button("Guardar distribuci\u00f3n", key=f"dis_guardar_{p['id']}"):
        try:
            guardar_diseno(p["id"], diseno)
            st.success("Distribuci\u00f3n guardada. Se usar\u00e1 en las pr\u00f3ximas credenciales.")
        except Exception as e:
            error_supabase("No se pudo guardar la distribuci\u00f3n.", e)
 
DISENO_AFILIACION = "Carnet de afiliaci\u00f3n (Juntos por el Per\u00fa)"
# Distribuciones que se ofrecen en pantalla. Las demas siguen en el codigo, pero ya no se muestran.
DISENOS_VISIBLES = [DISENO_AFILIACION, DISENO_POR_DEFECTO]

def es_plantilla_afiliacion(plantilla):
    # Las plantillas cuyo nombre lleva "afiliacion" (o [REVERSO FIJO]) usan la distribucion del carnet
    # de afiliacion cuando no tienen otra guardada, y su reverso se respeta tal cual.
    nombre = str((plantilla or {}).get("nombre") or "").upper()
    return "[REVERSO FIJO]" in nombre or "AFILIACI" in nombre

def componer_credencial(integrante, plantilla, qr_url, lado="frontal", foto_img=None):
    path = plantilla.get("frontal_path") if lado == "frontal" else plantilla.get("posterior_path")
    if path:
        lienzo = imagen_plantilla(path)
    else:
        # Plantilla predeterminada si no se cargo una imagen.
        lienzo = Image.new("RGBA", (1011, 638), "#F4F7FB")
        d = ImageDraw.Draw(lienzo)
        d.rounded_rectangle((8, 8, 1003, 630), radius=28, outline="#163B65", width=12)
        d.rectangle((12, 12, 999, 125), fill="#163B65")
        d.text((45, 35), "CREDENCIAL DE IDENTIFICACI\u00d3N", fill="white",
               font=cargar_fuente(38, True))
        d.text((45, 82), "REGISTRO DE BASES Y COMANDOS", fill="#E7EEF7",
               font=cargar_fuente(20))
    lienzo = ImageOps.exif_transpose(lienzo).convert("RGBA")
    w, h = lienzo.size
    draw = ImageDraw.Draw(lienzo)
    diseno = None
    if lado == "frontal":
        diseno = plantilla["diseno"] if "diseno" in plantilla else cargar_diseno(plantilla.get("id"))
        if diseno is None and plantilla.get("frontal_path"):
            diseno = DISENOS_PREDEFINIDOS[DISENO_AFILIACION if es_plantilla_afiliacion(plantilla) else DISENO_POR_DEFECTO]
        elif diseno and diseno.get("modo") == "auto":
            diseno = None
 
    # Reverso ya terminado (con texto y firma): si el nombre de la plantilla lleva [REVERSO FIJO]
    # se usa tal cual y solo se escribe la fecha (la del registro) sobre las rayas de "Puno, __ de __".
    if lado == "posterior" and es_plantilla_afiliacion(plantilla):
        try:
            f_reg = date.fromisoformat(str(integrante.get("fecha_registro") or "")[:10])
        except Exception:
            f_reg = date.today()
        meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                 "septiembre", "octubre", "noviembre", "diciembre"]
        fuente_f = cargar_fuente(max(10, int(0.034 * h)), True)
        y_f = int(467 / 662.3 * h)
        for texto_f, cx_f in ((str(f_reg.day), 560 / 1050), (meses[f_reg.month - 1], 745 / 1050)):
            draw.text((int(cx_f * w), y_f), texto_f, fill="#111111", font=fuente_f, anchor="ms")
        # Firma del secretario general: si junto a este archivo existe firma_secretario.png (de preferencia
        # con fondo transparente), se pega sobre la raya de la firma. Sin ese archivo no se escribe nada.
        try:
            ruta_firma = os.path.join(os.path.dirname(os.path.abspath(__file__)), "firma_secretario.png")
            if os.path.exists(ruta_firma):
                firma_img = Image.open(ruta_firma).convert("RGBA")
                max_w, max_h = int(0.286 * w), int(0.1057 * h)
                esc = min(max_w / firma_img.width, max_h / firma_img.height)
                firma_img = firma_img.resize((max(1, int(firma_img.width * esc)), max(1, int(firma_img.height * esc))),
                                             Image.LANCZOS)
                pos = (int(0.5333 * w) - firma_img.width // 2, int(0.8395 * h) - firma_img.height)
                lienzo.paste(firma_img, pos, firma_img)
        except Exception:
            pass
        return lienzo.convert("RGB")

    if lado == "posterior":
        draw.text((int(w*.06), int(h*.18)), "VERIFICACI\u00d3N DE CREDENCIAL",
                  fill="#17324D", font=cargar_fuente(max(18, int(h*.045)), True))
        draw.text((int(w*.06), int(h*.30)),
                  "Escanea el c\u00f3digo QR para consultar su vigencia.",
                  fill="#202020", font=cargar_fuente(max(14, int(h*.027))))
        qr = crear_qr(qr_url)
        qsize = int(min(w, h) * .48)
        qr = qr.resize((qsize, qsize))
        lienzo.alpha_composite(qr.convert("RGBA"), (int(w*.66), int(h*.28)))
        return lienzo.convert("RGB")
 
    if diseno:
        return aplicar_diseno(lienzo, integrante, qr_url, diseno, foto_img)
 
    # Coordenadas relativas para adaptarse a plantillas horizontales o verticales.
    margen = int(w * .055)
    foto_size = int(min(w, h) * .36)
    foto_x, foto_y = margen, int(h * .29)
    foto_url = integrante.get("foto_url")
    if foto_url or foto_img is not None:
        try:
            foto = (foto_img if foto_img is not None else descargar_imagen(foto_url)).convert("RGB")
            foto = ImageOps.fit(foto, (foto_size, foto_size))
            lienzo.paste(foto, (foto_x, foto_y))
        except Exception:
            draw.rectangle((foto_x, foto_y, foto_x+foto_size, foto_y+foto_size),
                           outline="#777777", width=3)
    else:
        draw.rectangle((foto_x, foto_y, foto_x+foto_size, foto_y+foto_size),
                       outline="#777777", width=3)
        draw.text((foto_x+8, foto_y+foto_size//2), "SIN FOTO",
                  fill="#555555", font=cargar_fuente(max(12, int(h*.025)), True))
 
    qr = crear_qr(qr_url)
    qr_size = int(min(w, h) * .25)
    qr = qr.resize((qr_size, qr_size))
    qr_x, qr_y = w - qr_size - margen, h - qr_size - margen
    lienzo.alpha_composite(qr.convert("RGBA"), (qr_x, qr_y))
 
    texto_x = foto_x + foto_size + int(w*.035)
    ancho_texto = max(100, qr_x - texto_x - int(w*.025))
    tam_nombre = max(16, int(h*.055))
    fuente_nombre = cargar_fuente(tam_nombre, True)
    fuente = cargar_fuente(max(13, int(h*.036)))
    y = int(h*.29)
    for linea in ajustar_texto(draw, nombre_completo(integrante), fuente_nombre, ancho_texto)[:2]:
        draw.text((texto_x, y), linea, fill="#111111", font=fuente_nombre)
        y += int(tam_nombre*1.35)
    y += int(h*.025)
    campos = [
        f"DNI: {integrante.get('dni','')}",
        f"Cargo: {integrante.get('cargo') or 'Sin cargo'}",
        f"Base: {integrante.get('nombre_base') or 'No especificada'}",
        f"Ubicaci\u00f3n: {integrante.get('provincia') or ''} / {integrante.get('distrito') or ''}",
    ]
    for campo in campos:
        for linea in ajustar_texto(draw, campo, fuente, ancho_texto)[:2]:
            draw.text((texto_x, y), linea, fill="#222222", font=fuente)
            y += int(h*.052)
    return lienzo.convert("RGB")
 
# ---------------------------------------------------------------------
# VERIFICACION PUBLICA DEL QR
# ---------------------------------------------------------------------
st.markdown('<div class="top"><div class="av">\U0001f5f3\ufe0f</div><div class="tt"><div class="n">Registro de Bases y Comandos</div><div class="s">Gesti\u00f3n de bases, integrantes y credenciales verificables</div></div></div>', unsafe_allow_html=True)
@st.cache_data(ttl=600, show_spinner=False)
def credencial_publica_png(plantilla_id, persona_json, bases_json, url_qr):
    # Credencial frontal para la consulta publica del QR. Usa la plantilla con la que se emitio
    # y OCULTA el DNI (solo se ven los ultimos 3 digitos), igual que el resto de la consulta publica.
    filas = (supabase.table("plantillas_credenciales")
             .select("id,nombre,frontal_path,posterior_path")
             .eq("id", plantilla_id).limit(1).execute().data or [])
    if not filas:
        return None
    persona = json.loads(persona_json)
    bases = json.loads(bases_json)
    principal = next((b for b in bases if b.get("id") == persona.get("base_id")), bases[0] if bases else {})
    dni = str(persona.get("dni") or "")
    datos = dict(persona,
                 dni=("*" * max(0, len(dni) - 3)) + dni[-3:],
                 nombre_base=", ".join(b["nombre_base"] for b in bases),
                 provincia=principal.get("provincia") or "",
                 distrito=principal.get("distrito") or "")
    return _png(componer_credencial(datos, filas[0], url_qr, "frontal"))

# ---------------------------------------------------------------------
# Pagina publica "Descarga tu carnet": un solo enlace para todo el grupo (APP_PUBLIC_URL/?carnet=1).
# Cada persona escribe su DNI y los ultimos 4 digitos de su celular registrado; solo si coinciden
# se le entrega SU carnet (el mismo que ya genero el administrador, con el mismo QR).
# ---------------------------------------------------------------------
MAX_FALLOS_DNI = 5            # fallos permitidos por DNI en la ventana de abajo
VENTANA_FALLOS_SEG = 3600     # 1 hora
MAX_FALLOS_SESION = 2         # intentos fallidos por visita (sesion del navegador)
MAX_FALLOS_GLOBAL = 300       # fallos de todo el mundo en 10 minutos (freno contra adivinar en masa)

@st.cache_resource
def _registro_fallos_carnet():
    return {"dni": {}, "global": []}

def _ultimos_digitos(celular, n=4):
    d = re.sub(r"\D", "", str(celular or ""))
    return d[-n:] if len(d) >= 9 else ""     # sin celular valido registrado no se puede verificar

def _limpiar_fallos(reg, ahora):
    reg["global"] = [t for t in reg["global"] if ahora - t < 600]
    for k in list(reg["dni"].keys()):
        reg["dni"][k] = [t for t in reg["dni"][k] if ahora - t < VENTANA_FALLOS_SEG]
        if not reg["dni"][k]:
            del reg["dni"][k]

def _bloqueado_carnet(dni):
    reg = _registro_fallos_carnet(); ahora = time.time(); _limpiar_fallos(reg, ahora)
    if st.session_state.get("carnet_fallos", 0) >= MAX_FALLOS_SESION:
        return True
    if len(reg["dni"].get(dni, [])) >= MAX_FALLOS_DNI:
        return True
    return len(reg["global"]) >= MAX_FALLOS_GLOBAL

def _anotar_fallo_carnet(dni):
    reg = _registro_fallos_carnet(); ahora = time.time()
    reg["dni"].setdefault(dni, []).append(ahora)
    reg["global"].append(ahora)
    st.session_state["carnet_fallos"] = st.session_state.get("carnet_fallos", 0) + 1
    time.sleep(1.0)   # frena a quien prueba datos uno tras otro

def _pdf_de_carnet(frente_png, reverso_png):
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    pdf = io.BytesIO()
    img = Image.open(io.BytesIO(frente_png)).convert("RGB")
    pw = (85.6 if img.width >= img.height else 54) * 2.83465
    c = canvas.Canvas(pdf, pagesize=(pw, pw * img.height / img.width))
    c.drawImage(ImageReader(io.BytesIO(_img_pdf(frente_png))), 0, 0, width=pw, height=pw * img.height / img.width)
    c.showPage()
    if reverso_png:
        img2 = Image.open(io.BytesIO(reverso_png)).convert("RGB")
        ph2 = pw * img2.height / img2.width
        c.setPageSize((pw, ph2))
        c.drawImage(ImageReader(io.BytesIO(_img_pdf(reverso_png))), 0, 0, width=pw, height=ph2)
        c.showPage()
    c.save()
    return pdf.getvalue()

def _armar_carnet_propio(dni):
    """Devuelve (estado, datos): 'datos_incorrectos' (no hay carnet para ese DNI) o 'ok' con las imagenes."""
    claves = list({clave_persona(dni), clave_persona_legacy(dni)})
    cred = (supabase.table("credenciales")
            .select("id,integrante_id,estado,plantilla_id,token_hash,descargas")
            .in_("persona_key", claves).limit(1).execute().data or [])
    regs = (supabase.table("integrantes_base").select("*").eq("dni", dni).execute().data or [])
    # Solo se pide el DNI. Si el DNI no esta registrado o aun no tiene carnet, la respuesta es la misma
    # (asi nadie puede averiguar quien esta registrado probando numeros).
    if not regs or not cred or cred[0].get("estado") != "vigente" or not token_reproducible(dni, cred[0]):
        return "datos_incorrectos", None
    cred = cred[0]
    if int(cred.get("descargas") or 0) >= MAX_DESCARGAS:
        return "entregado", None
    persona = next((r for r in regs if r.get("id") == cred["integrante_id"]), regs[0])
    plantilla = (supabase.table("plantillas_credenciales")
                 .select("id,nombre,frontal_path,posterior_path")
                 .eq("id", cred["plantilla_id"]).limit(1).execute().data or [])
    if not plantilla or not APP_PUBLIC_URL:
        return "datos_incorrectos", None
    plantilla = plantilla[0]
    token = token_credencial(dni, cred["id"])
    url_qr = f"{APP_PUBLIC_URL}/?verificar={quote(token)}"
    info = datos_bases_por_dni(dni)
    principal = next((b for b in info if b["id"] == persona.get("base_id")), info[0] if info else {})
    datos = dict(persona)
    datos["nombre_base"] = ", ".join(b["nombre_base"] for b in info)
    datos["provincia"] = principal.get("provincia") or ""
    datos["distrito"] = principal.get("distrito") or ""
    foto = precargar_fotos([persona["foto_url"]]).get(persona["foto_url"]) if persona.get("foto_url") else None
    frente = _png(componer_credencial(datos, plantilla, url_qr, "frontal", foto_img=foto))
    reverso = (_png(componer_credencial(datos, plantilla, url_qr, "posterior", foto_img=foto))
               if plantilla.get("posterior_path") else None)
    nombre = (f'{nombre_archivo_seguro(persona.get("apellidos", ""))}_'
              f'{nombre_archivo_seguro(persona.get("nombres", ""))}_{nombre_archivo_seguro(dni)}')
    return "ok", {"frente": frente, "reverso": reverso, "nombre": nombre,
                  "cred_id": cred["id"], "descargas": int(cred.get("descargas") or 0),
                  "foto_url": persona.get("foto_url") or "", "huella": huella_datos_carnet(persona, info)}


# ---------------------------------------------------------------------
# Link personal de descarga: /?descargar=<id_credencial>.<codigo>
# El codigo se calcula con la clave secreta (HMAC), distinto del codigo del QR, asi que quien
# solo escanee el QR del carnet no puede usarlo para bajar el PDF. No se guarda nada nuevo en la BD.
# ---------------------------------------------------------------------
def token_descarga(dni, cred_id) -> str:
    mac = hmac.new(_clave_hmac(), f"descarga:{str(dni).strip()}:{cred_id}".encode("utf-8"),
                   hashlib.sha256).digest()
    return base64.urlsafe_b64encode(mac).decode("ascii").rstrip("=")

def enlace_descarga(dni, cred_id) -> str:
    if not APP_PUBLIC_URL:
        return ""
    return f"{APP_PUBLIC_URL}/?descargar={quote(str(cred_id))}.{token_descarga(dni, cred_id)}"

def mensaje_carnet_whatsapp(integrante, enlace):
    primer_nombre = (str(integrante.get("nombres") or "").split() or [""])[0].title()
    saludo = f"Hola {primer_nombre}" if primer_nombre else "Hola"
    return f"{saludo}, para descargar tu carnet entra a este enlace y escribe tu DNI: {enlace}"

def mensaje_carnet_actualizado_whatsapp(nombres, enlace):
    primer_nombre = (str(nombres or "").split() or [""])[0].title()
    saludo = f"Hola {primer_nombre}" if primer_nombre else "Hola"
    return (f"{saludo}, ya actualizamos tu carnet. "
            f"Para descargarlo entra a este enlace y escribe tu DNI: {enlace}")

MAX_DESCARGAS = 2   # veces que cada persona puede descargar su carnet. Al llegar a este numero queda ENTREGADO y todo se bloquea.

def registro_entregas(base_id=None):
    """Una fila por integrante con su estado de entrega. Se alimenta sola: cada descarga actualiza la credencial."""
    from datetime import timedelta
    bases = {b["id"]: b for b in cargar_bases()}
    personas = cargar_integrantes(base_id)
    creds = traer_todo(lambda: supabase.table("credenciales")
                       .select("id,persona_key,estado,descargas,ultima_descarga,fallos_enlace").order("id"))
    por_clave = {c["persona_key"]: c for c in creds}
    filas = []
    for p_ in personas:
        d = str(p_.get("dni", "")).strip()
        c = por_clave.get(clave_persona(d)) or por_clave.get(clave_persona_legacy(d))
        n = int((c or {}).get("descargas") or 0)
        if not c:
            estado = "Sin carnet"
        elif c.get("estado") != "vigente":
            estado = "Revocado"
        elif n >= 1:
            estado = "Entregado"
        elif int(c.get("fallos_enlace") or 0) >= MAX_FALLOS_ENLACE:
            estado = "Bloqueado"
        else:
            estado = "Pendiente"
        fecha = ""
        raw = (c or {}).get("ultima_descarga")
        if raw:
            try:
                dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
                fecha = dt.astimezone(timezone(timedelta(hours=-5))).strftime("%d/%m/%Y %H:%M")
            except Exception:
                fecha = str(raw)[:16]
        b = bases.get(p_.get("base_id"), {})
        filas.append({"Base": b.get("nombre_base", ""), "Provincia": b.get("provincia") or "",
                      "Distrito": b.get("distrito") or "", "Apellidos": p_.get("apellidos", ""),
                      "Nombres": p_.get("nombres", ""), "DNI": d, "Cargo": p_.get("cargo") or "",
                      "Estado": estado, "Descargas": f"{n} de {MAX_DESCARGAS}" if c else "",
                      "Última descarga": fecha, "_cred": (c or {}).get("id")})
    return filas

def envios_whatsapp_base(base_id):
    """Integrantes de una base con carnet vigente: links y enlaces de WhatsApp listos para enviar."""
    personas = cargar_integrantes(base_id)
    foto_ok = carnet_fotos_disponible()
    datos_ok = carnet_datos_disponible()
    campos_c = "id,integrante_id,persona_key,estado,token_hash,descargas,fallos_enlace,habilitaciones,ultima_descarga"
    if foto_ok:
        campos_c += ",foto_url_en_carnet"
    if datos_ok:
        campos_c += ",datos_en_carnet"
    # Bases de cada DNI (una persona puede estar en varias): hacen falta para comparar los datos del carnet.
    bases_por_dni = {}
    if datos_ok and personas:
        try:
            mapa_bases = {b["id"]: b for b in cargar_bases()}
            dnis_b = list({str(x.get("dni", "")).strip() for x in personas if x.get("dni")})
            for i in range(0, len(dnis_b), 100):
                regs_d = (supabase.table("integrantes_base").select("dni,base_id")
                          .in_("dni", dnis_b[i:i + 100]).execute().data or [])
                for r_ in regs_d:
                    b_ = mapa_bases.get(r_["base_id"])
                    if b_:
                        bases_por_dni.setdefault(str(r_["dni"]).strip(), []).append(b_)
        except Exception:
            datos_ok = False   # si falla, solo se comparan las fotos
    creds = traer_todo(lambda: supabase.table("credenciales").select(campos_c).order("id"))
    por_clave = {c["persona_key"]: c for c in creds}
    salida = []
    for p_ in personas:
        d = str(p_.get("dni", "")).strip()
        c = por_clave.get(clave_persona(d)) or por_clave.get(clave_persona_legacy(d))
        if not c or c.get("estado") != "vigente" or not token_reproducible(d, c):
            continue
        enlace = enlace_descarga(d, c["id"])
        if not enlace:
            continue
        general = f"{APP_PUBLIC_URL}/?carnet=1"
        # Por actualizar: ya bajo su carnet alguna vez y ahora tiene una foto distinta a la que llevaba.
        cambio_foto = bool(foto_ok and p_.get("foto_url") and c.get("ultima_descarga")
                           and (c.get("foto_url_en_carnet") or "") != p_["foto_url"])
        cambio_datos = bool(datos_ok and c.get("ultima_descarga") and c.get("datos_en_carnet")
                            and str(c.get("integrante_id")) == str(p_.get("id"))
                            and c["datos_en_carnet"] != huella_datos_carnet(p_, bases_por_dni.get(d, [])))
        por_act = cambio_foto or cambio_datos
        salida.append({"cred_id": c["id"], "por_actualizar": por_act,
                       "wa_act": enlace_whatsapp(p_.get("celular"), mensaje_carnet_actualizado_whatsapp(p_.get("nombres"), enlace)), "habilitaciones": int(c.get("habilitaciones") or 0), "nombre": nombre_completo(p_), "entregado": int(c.get("descargas") or 0) >= 1,
                       "cerrado": int(c.get("descargas") or 0) >= MAX_DESCARGAS,
                       "bloqueado": int(c.get("fallos_enlace") or 0) >= MAX_FALLOS_ENLACE,
                       "wa": enlace_whatsapp(p_.get("celular"), mensaje_carnet_whatsapp(p_, enlace)),
                       "wa_g": enlace_whatsapp(p_.get("celular"), mensaje_carnet_whatsapp(p_, general))})
    return salida

MAX_HABILITACIONES_BASE = 1   # veces que el responsable de base puede habilitar de nuevo a una misma persona
MAX_FALLOS_ENLACE = 2   # DNI incorrectos permitidos en un link personal; luego el link se bloquea (queda guardado)

def _verificar_enlace(valor, dni):
    """Devuelve (estado, intentos_restantes). estado: 'ok', 'incorrecto' o 'bloqueado'.
    Un link personal genuino se bloquea de forma permanente tras MAX_FALLOS_ENLACE DNI incorrectos."""
    try:
        cred_id, _, tok = str(valor).partition(".")
        if not cred_id or not tok or len(valor) > 200:
            return "incorrecto", None
        cred = (supabase.table("credenciales").select("id,integrante_id,estado,fallos_enlace,descargas")
                .eq("id", cred_id).limit(1).execute().data or [])
        if not cred or cred[0].get("estado") != "vigente":
            return "incorrecto", None
        fila = (supabase.table("integrantes_base").select("dni")
                .eq("id", cred[0]["integrante_id"]).limit(1).execute().data or [])
        if not fila:
            return "incorrecto", None
        dni_reg = str(fila[0]["dni"]).strip()
        if not hmac.compare_digest(token_descarga(dni_reg, cred_id), tok):
            return "incorrecto", None            # link inventado o alterado: no hay nada que bloquear
        if int(cred[0].get("descargas") or 0) >= MAX_DESCARGAS:
            return "entregado", 0
        fallos = int(cred[0].get("fallos_enlace") or 0)
        if fallos >= MAX_FALLOS_ENLACE:
            return "bloqueado", 0
        if not hmac.compare_digest(dni_reg, str(dni)):
            fallos += 1
            supabase.table("credenciales").update({"fallos_enlace": fallos}).eq("id", cred_id).execute()
            return ("bloqueado", 0) if fallos >= MAX_FALLOS_ENLACE else ("incorrecto", MAX_FALLOS_ENLACE - fallos)
        if fallos:
            supabase.table("credenciales").update({"fallos_enlace": 0}).eq("id", cred_id).execute()
        return "ok", None
    except Exception:
        logger.warning("No se pudo verificar el link personal")
        return "incorrecto", None

def _habilitar_desde_base(cred_id):
    """Habilitacion hecha por el responsable de base: maximo MAX_HABILITACIONES_BASE por persona."""
    try:
        act = (supabase.table("credenciales").select("habilitaciones").eq("id", cred_id).limit(1).execute().data or [])
        h = int((act[0].get("habilitaciones") if act else 0) or 0)
        if not act or h >= MAX_HABILITACIONES_BASE:
            return False
        r = (supabase.table("credenciales")
             .update({"descargas": 0, "fallos_enlace": 0, "habilitaciones": h + 1})
             .eq("id", cred_id).eq("habilitaciones", h).execute())
        return bool(r.data)
    except Exception:
        logger.exception("No se pudo habilitar de nuevo")
        return False

def _contar_descarga(cred_id, clave):
    # Se ejecuta al tocar el boton de descarga: suma 1 en la base de datos y en la sesion.
    try:
        act = (supabase.table("credenciales").select("descargas").eq("id", cred_id).limit(1).execute().data or [])
        n = int((act[0].get("descargas") if act else 0) or 0)
        cambios = {"descargas": n + 1, "ultima_descarga": datetime.now(timezone.utc).isoformat()}
        d_ = st.session_state.get(clave)
        if d_ is not None and carnet_fotos_disponible():
            # "" = se descargo sin foto; si no, la URL de la foto que llevaba el carnet.
            cambios["foto_url_en_carnet"] = d_.get("foto_url") or ""
        if d_ is not None and d_.get("huella") and carnet_datos_disponible():
            cambios["datos_en_carnet"] = d_["huella"]
        supabase.table("credenciales").update(cambios).eq("id", cred_id).execute()
    except Exception:
        logger.exception("No se pudo registrar la descarga del carnet")
    d = st.session_state.get(clave)
    if d is not None:
        d["descargas"] = int(d.get("descargas") or 0) + 1

def _mostrar_entrega(clave):
    datos = st.session_state.get(clave)
    if not datos:
        return
    usadas = int(datos.get("descargas") or 0)
    if usadas >= MAX_DESCARGAS:
        st.session_state.pop(clave, None)
        st.success("\u2705 \u00a1Listo! Tu carnet ya fue entregado. Si necesitas ayuda con \u00e9l, "
                   "escr\u00edbele a tu responsable. \U0001f60a")
        return
    restantes = MAX_DESCARGAS - usadas
    st.success("Este es tu carnet. Desc\u00e1rgalo y gu\u00e1rdalo en tu celular.")
    st.image(datos["frente"], caption="Frente", use_container_width=True)
    if datos.get("reverso"):
        st.image(datos["reverso"], caption="Reverso", use_container_width=True)
    try:
        st.download_button("Descargar mi carnet (PDF)", _pdf_de_carnet(datos["frente"], datos.get("reverso")),
                           f'carnet_{datos["nombre"]}.pdf', "application/pdf", key=f"{clave}_pdf",
                           on_click=_contar_descarga, args=(datos["cred_id"], clave))
        st.caption("\u00a1Listo! Gu\u00e1rdalo en tu celular apenas lo bajes. \U0001f60a")
    except Exception:
        logger.warning("PDF no disponible en la descarga del carnet")
        st.error("No pudimos preparar el PDF. Int\u00e9ntalo de nuevo en unos minutos.")

def _pagina_carnet(clave, valor_enlace=None):
    st.subheader("\U0001faaa Descarga tu carnet")
    st.write("Escribe tu **DNI** para ver y descargar tu carnet. Tienes **2 intentos**.")
    with st.form(f"form_{clave}"):
        dni_in = st.text_input("DNI", max_chars=8, placeholder="8 d\u00edgitos")
        enviar = st.form_submit_button("Ver mi carnet")
    if enviar:
        dni = re.sub(r"\D", "", dni_in or "")
        st.session_state.pop(clave, None)
        if _bloqueado_carnet(dni):
            st.warning("Ya usaste tus 2 intentos. Comun\u00edcate con tu responsable para recibir tu carnet.")
        elif len(dni) != 8:
            st.error("Revisa que tu DNI tenga 8 d\u00edgitos.")
        else:
            estado, datos, quedan_enlace = "error", None, None
            try:
                with st.spinner("Preparando tu carnet..."):
                    if valor_enlace is not None:
                        ve, quedan_enlace = _verificar_enlace(valor_enlace, dni)
                        if ve == "entregado":
                            estado = "entregado"
                        elif ve == "bloqueado":
                            estado = "enlace_bloqueado"
                        elif ve != "ok":
                            estado = "datos_incorrectos"
                        else:
                            estado, datos = _armar_carnet_propio(dni)
                    else:
                        estado, datos = _armar_carnet_propio(dni)
            except Exception:
                logger.exception("Descarga de carnet fall\u00f3")
                st.error("No pudimos preparar tu carnet en este momento. Int\u00e9ntalo de nuevo en unos minutos.")
            if estado == "datos_incorrectos":
                _anotar_fallo_carnet(dni)
                quedan = max(0, MAX_FALLOS_SESION - st.session_state.get("carnet_fallos", 0))
                if valor_enlace is not None and quedan_enlace is not None:
                    quedan = min(quedan, quedan_enlace)
                que = "El enlace o el DNI no coinciden" if valor_enlace is not None else "No encontramos un carnet con ese DNI"
                if quedan:
                    st.error(f"{que}. Revisa el n\u00famero. Te queda {quedan} intento.")
                else:
                    st.error(f"{que} y ya usaste tus 2 intentos. Comun\u00edcate con tu responsable.")
            elif estado == "enlace_bloqueado":
                st.error("\U0001f512 Este enlace se bloque\u00f3 por demasiados intentos con DNI incorrecto. "
                         "Comun\u00edcate con tu responsable para que lo habilite.")
            elif estado == "entregado":
                st.success("\u2705 \u00a1Listo! Tu carnet ya fue entregado. Si necesitas ayuda con \u00e9l, "
                           "escr\u00edbele a tu responsable. \U0001f60a")
            elif estado == "ok":
                st.session_state[clave] = datos
    _mostrar_entrega(clave)
    st.caption("Tus datos solo se usan para entregarte tu carnet.")

def pagina_mi_carnet():
    _pagina_carnet("mi_carnet")

_valor_descarga = st.query_params.get("descargar")
if _valor_descarga:
    _pagina_carnet("carnet_directo", str(_valor_descarga))
    st.stop()

token_qr = st.query_params.get("verificar")
def banner_verificacion(tipo, titulo, detalle=""):
    # Aviso para la consulta publica del QR: barra de todo el ancho pero baja (poco grosor).
    # tipo: "ok", "aviso" o "error".
    estilos = {
        "ok":    ("#C6F2D6", "#2FB866", "#0B5B2E", "#1E9E52", "\u2714"),
        "aviso": ("#FFEDB8", "#E5A323", "#6B4A00", "#D18F0E", "!"),
        "error": ("#F9D0D5", "#DC3545", "#7A1420", "#C42B3B", "\u2716"),
    }
    fondo, borde, texto, circulo, icono = estilos.get(tipo, estilos["ok"])
    det = (f'<div style="font-size:.8rem;color:{texto};margin-top:1px">{_html.escape(detalle)}</div>'
           if detalle else "")
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:8px;background:{fondo};border:1.5px solid {borde};'
        f'border-radius:10px;padding:6px 10px;margin:6px 0 10px 0">'
        f'<div style="flex:0 0 auto;width:24px;height:24px;border-radius:50%;background:{circulo};color:#fff;'
        f'display:flex;align-items:center;justify-content:center;font-size:.9rem;font-weight:700">{icono}</div>'
        f'<div><div style="font-size:1rem;font-weight:700;color:{texto};letter-spacing:.5px;line-height:1.2">'
        f'{_html.escape(titulo)}</div>{det}</div></div>', unsafe_allow_html=True)

if token_qr:
    st.subheader("Verificaci\u00f3n de carnet")
    try:
        cred = obtener_credencial(str(token_qr))
        if not cred:
            banner_verificacion("error", "C\u00f3digo no v\u00e1lido", "No se encontr\u00f3 este carnet.")
        elif cred["estado"] != "vigente":
            banner_verificacion("aviso", "Carnet no vigente", "Este carnet ya no est\u00e1 activo.")
        else:
            fila = (supabase.table("integrantes_base")
                    .select("id,nombres,apellidos,cargo,base_id,dni,foto_url")
                    .eq("id", cred["integrante_id"]).limit(1).execute().data or [])
            if not fila:
                st.warning("No se encontr\u00f3 el registro asociado.")
            else:
                persona = fila[0]
                nombres_bases = [b["nombre_base"] for b in datos_bases_por_dni(persona["dni"])]
                banner_verificacion("ok", "VIGENTE")
                png = None
                if cred.get("plantilla_id") and APP_PUBLIC_URL:
                    try:
                        png = credencial_publica_png(
                            cred["plantilla_id"],
                            json.dumps(persona, ensure_ascii=False, sort_keys=True),
                            json.dumps(datos_bases_por_dni(persona["dni"]), ensure_ascii=False, sort_keys=True),
                            f"{APP_PUBLIC_URL}/?verificar={quote(str(token_qr))}")
                    except Exception:
                        logger.exception("No se pudo mostrar la credencial en la verificacion publica")
                # Datos en texto (foto, nombre, cargo y bases): DESACTIVADOS por ahora porque la
                # credencial ya los muestra. Para reactivarlos pon MOSTRAR_DATOS_EN_VERIFICACION = True
                # en config. Si la credencial no se pudo generar, se muestran como respaldo.
                if MOSTRAR_DATOS_EN_VERIFICACION or not png:
                    if persona.get("foto_url"):
                        try:
                            st.image(persona["foto_url"], width=220, caption="Fotograf\u00eda registrada")
                        except Exception:
                            pass
                    st.write(f"**Integrante:** {nombre_completo(persona)}")
                    st.write(f"**Cargo:** {persona.get('cargo') or 'Sin cargo'}")
                    st.write(f"**Bases:** {', '.join(nombres_bases) if nombres_bases else 'No especificadas'}")
                if png:
                    st.image(png, caption="Carnet", use_container_width=True)
                st.caption(f"Emitida el {str(cred.get('emitida_en', ''))[:10]}. "
                           "Por privacidad, esta consulta p\u00fablica no muestra el DNI ni el tel\u00e9fono.")
    except Exception as e:
        error_supabase("No se pudo verificar la credencial.", e)
    st.stop()

if st.query_params.get("carnet"):
    pagina_mi_carnet()
    st.stop()
 
 
# ---------------------------------------------------------------------
# ACCESO
# ---------------------------------------------------------------------
if st.session_state.base_id is None and not st.session_state.admin_autenticado:
    _tok_s = st.query_params.get("s")
    if _tok_s:
        _fila_b = restaurar_sesion_base(str(_tok_s))
        if _fila_b:
            st.session_state.base_id = _fila_b["id"]
            st.session_state.base_nombre = _fila_b["nombre_base"]
            st.session_state.base_provincia = _fila_b.get("provincia") or ""
            st.session_state.base_distrito = _fila_b.get("distrito") or ""
            st.session_state.base_direccion = _fila_b.get("direccion") or ""
        else:
            try:
                del st.query_params["s"]
            except Exception:
                pass

if st.session_state.base_id is None and not st.session_state.admin_autenticado:
    st.subheader("Acceso al sistema")
    modo = st.radio("Tipo de acceso", ["Responsable de base", "Administrador"], horizontal=True)
    if modo == "Responsable de base":
        with st.form("login_base"):
            usuario_login = st.text_input("Usuario").strip()
            password_login = st.text_input("Contrase\u00f1a", type="password")
            entrar = st.form_submit_button("Ingresar", use_container_width=True)
        clave_rl = "base:" + usuario_login.lower()
        espera = segundos_bloqueo(clave_rl) if entrar else 0
        if entrar and espera:
            st.error(f"Demasiados intentos fallidos. Intenta de nuevo en {espera // 60 + 1} minuto(s).")
        elif entrar:
            try:
                r = (supabase.table("bases_campana")
                     .select("id,nombre_base,provincia,distrito,direccion,usuario,password_hash")
                     .eq("usuario", usuario_login).limit(1).execute())
                hash_guardado = r.data[0].get("password_hash", "") if r.data else HASH_FICTICIO
                if verificar_password(password_login, hash_guardado) and r.data:
                    limpiar_fallos(clave_rl)
                    b = r.data[0]
                    st.session_state.base_id = b["id"]
                    st.session_state.base_nombre = b["nombre_base"]
                    st.session_state.base_provincia = b.get("provincia") or ""
                    st.session_state.base_distrito = b.get("distrito") or ""
                    st.session_state.base_direccion = b.get("direccion") or ""
                    st.query_params["s"] = crear_token_sesion_base(b["id"], b.get("password_hash", ""))
                    st.rerun()
                else:
                    registrar_fallo(clave_rl)
                    st.error("Usuario o contrase\u00f1a incorrectos.")
            except Exception as e:
                error_supabase("No se pudo comprobar el acceso.", e)
    else:
        with st.form("login_admin"):
            u = st.text_input("Usuario administrador")
            p = st.text_input("Contrase\u00f1a de administrador", type="password")
            entrar_admin = st.form_submit_button("Ingresar como administrador", use_container_width=True)
        if entrar_admin:
            espera = segundos_bloqueo("admin")
            if espera:
                st.error(f"Demasiados intentos fallidos. Intenta de nuevo en {espera // 60 + 1} minuto(s).")
            elif admin_valido(u, p):
                limpiar_fallos("admin")
                st.session_state.admin_autenticado = True
                st.session_state.es_admin = True
                st.rerun()
            else:
                registrar_fallo("admin")
                st.error("Credenciales incorrectas o Secrets de administrador no configurados.")
 
# ---------------------------------------------------------------------
# PANEL ADMINISTRADOR
# ---------------------------------------------------------------------
if st.session_state.admin_autenticado and st.session_state.es_admin:

    # ------------------------------------------------------------------
    # SIDEBAR NAVIGATION
    # ------------------------------------------------------------------
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-brand">
          <div class="logo">🏛️</div>
          <div>
            <div class="title">Registro de Bases</div>
            <div class="sub">Panel de administración</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="sidebar-section-label">Navegación</div>', unsafe_allow_html=True)

        menu_opciones = ["Resumen", "Bases", "Buscar", "Fotos", "Reuniones", "Credenciales", "Exportar", "Plantillas"]
        if st.session_state.get("admin_menu_actual") not in menu_opciones:
            st.session_state.admin_menu_actual = "Resumen"

        panel = st.radio(
            "Menú principal",
            menu_opciones,
            key="admin_menu_actual",
            format_func=lambda x: {
                "Resumen": "📊  Resumen",
                "Bases": "👥  Bases",
                "Buscar": "🔎  Buscar persona",
                "Fotos": "📷  Revisar fotos",
                "Reuniones": "📅  Reuniones",
                "Credenciales": "🪪  Credenciales",
                "Exportar": "📤  Exportar",
                "Plantillas": "🎨  Plantillas",
            }.get(x, x),
            label_visibility="collapsed",
        )

        sub = ""
        sub_opciones = {
            "Bases": ["Integrantes", "Crear base", "Administrar"],
            "Credenciales": ["Una persona", "Varias personas", "Generadas", "Entregas", "Actualizar carnets"],
        }
        if panel in sub_opciones:
            st.markdown('<div class="sidebar-section-label">Sección</div>', unsafe_allow_html=True)
            opciones_sub = sub_opciones[panel]
            clave_sub = "admin_sub_bases_actual" if panel == "Bases" else "admin_sub_cred_actual"
            if st.session_state.get(clave_sub) not in opciones_sub:
                st.session_state[clave_sub] = opciones_sub[0]
            iconos_sub = {
                "Integrantes": "👤  Integrantes",
                "Crear base": "➕  Crear base",
                "Administrar": "⚙️  Administrar",
                "Una persona": "🪪  Una persona",
                "Varias personas": "👥  Varias personas",
                "Generadas": "📋  Generadas",
                "Entregas": "📦  Entregas",
                "Actualizar carnets": "🔄  Actualizar carnets",
            }
            sub = st.radio(
                "Submenú",
                opciones_sub,
                key=clave_sub,
                format_func=lambda x: iconos_sub.get(x, x),
                label_visibility="collapsed",
            )

        with st.expander("🖥️ Memoria del servidor"):
            _m = memoria_servidor()
            if _m["proceso"] is None:
                st.caption("No se puede medir en este servidor.")
            else:
                _ref = _m["limite"] or 2700.0
                st.progress(min(1.0, _m["proceso"] / _ref))
                st.caption(f"App ahora: {_m['proceso']:.0f} MB · pico: {(_m['pico'] or _m['proceso']):.0f} MB")
                if _m["contenedor"] is not None:
                    st.caption(f"Contenedor completo: {_m['contenedor']:.0f} MB")
                st.caption(f"Referencia: hasta ~{_ref:.0f} MB. Si el pico pasa de ~1500 MB, avisa.")
                if _m["proceso"] > 1500:
                    st.warning("La memoria está alta. Evita generar muchas credenciales juntas o reinicia la app.")
            st.button("Actualizar", key="memoria_actualizar", use_container_width=True)

        st.markdown("---")
        if st.button("Cerrar sesión", use_container_width=True, key="sidebar_logout_admin"):
            limpiar_sesion()
            st.rerun()

    # ------------------------------------------------------------------
    # CONTENIDO PRINCIPAL
    # ------------------------------------------------------------------
    st.markdown('<div class="chip"><span class="dot"></span>Administrador · en línea</div>', unsafe_allow_html=True)
    if not str(st.secrets.get("ADMIN_PASSWORD_HASH", "")).strip():
        st.warning("Estás usando ADMIN_PASSWORD en texto plano. Conviene reemplazarlo por ADMIN_PASSWORD_HASH en Secrets.")

    # Detecta si acabas de entrar a este panel (no cuando solo cambias un filtro).
    _entra_panel = st.session_state.get("admin_panel_previo") != panel
    st.session_state["admin_panel_previo"] = panel

    if panel == "Resumen":
        if _entra_panel or "admin_degradados" not in st.session_state:
            st.session_state["admin_degradados"] = random.sample(DEGRADADOS_BARRAS, 2)
        st.subheader("📊 Resumen estadístico")
        try:
            bases_resumen = cargar_bases()
            integrantes_resumen = cargar_integrantes()
            if not bases_resumen:
                st.info("Todavía no hay bases registradas.")
            else:
                provincias_resumen = sorted({str(b.get("provincia") or "") for b in bases_resumen if b.get("provincia")})
                f1, f2 = st.columns(2)
                with f1:
                    provincia_filtro = st.selectbox("Filtrar por provincia", ["Todas"] + provincias_resumen, key="resumen_provincia")
                bases_filtradas = [b for b in bases_resumen if provincia_filtro == "Todas" or b.get("provincia") == provincia_filtro]
                distritos_resumen = sorted({str(b.get("distrito") or "") for b in bases_filtradas if b.get("distrito")})
                with f2:
                    distrito_filtro = st.selectbox("Filtrar por distrito", ["Todos"] + distritos_resumen, key=f"resumen_distrito_{provincia_filtro}")
                if distrito_filtro != "Todos":
                    bases_filtradas = [b for b in bases_filtradas if b.get("distrito") == distrito_filtro]
                ids_bases = {str(b.get("id")) for b in bases_filtradas}
                conteo_total = {bid: 0 for bid in ids_bases}
                conteo_militantes = {bid: 0 for bid in ids_bases}
                for integrante in integrantes_resumen:
                    bid = str(integrante.get("base_id"))
                    if bid in ids_bases:
                        conteo_total[bid] += 1
                        if str(integrante.get("cargo") or "").strip().upper() == "MILITANTE":
                            conteo_militantes[bid] += 1
                datos_resumen = []
                for base in bases_filtradas:
                    bid = str(base.get("id"))
                    datos_resumen.append({
                        "Base": base.get("nombre_base") or "Sin nombre",
                        "Provincia": base.get("provincia") or "—",
                        "Distrito": base.get("distrito") or "—",
                        "Militantes": conteo_militantes[bid],
                        "Total de integrantes": conteo_total[bid],
                    })
                datos_resumen.sort(key=lambda x: (x["Militantes"], x["Total de integrantes"], x["Base"]), reverse=True)
                total_militantes = sum(x["Militantes"] for x in datos_resumen)
                total_integrantes = sum(x["Total de integrantes"] for x in datos_resumen)

                # Tarjetas de métricas con glow
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.markdown(f"""
                    <div class="metric-card">
                      <div class="metric-icon green">🏛️</div>
                      <div class="metric-info">
                        <div class="label">Bases</div>
                        <div class="value">{len(datos_resumen)}</div>
                      </div>
                    </div>""", unsafe_allow_html=True)
                with c2:
                    st.markdown(f"""
                    <div class="metric-card">
                      <div class="metric-icon yellow">⭐</div>
                      <div class="metric-info">
                        <div class="label">Militantes</div>
                        <div class="value">{total_militantes}</div>
                      </div>
                    </div>""", unsafe_allow_html=True)
                with c3:
                    st.markdown(f"""
                    <div class="metric-card">
                      <div class="metric-icon blue">👥</div>
                      <div class="metric-info">
                        <div class="label">Integrantes</div>
                        <div class="value">{total_integrantes}</div>
                      </div>
                    </div>""", unsafe_allow_html=True)
                with c4:
                    prom = round(total_integrantes / len(datos_resumen), 1) if datos_resumen else 0
                    st.markdown(f"""
                    <div class="metric-card">
                      <div class="metric-icon red">📈</div>
                      <div class="metric-info">
                        <div class="label">Integrantes por base</div>
                        <div class="value">{prom}</div>
                      </div>
                    </div>""", unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("### Militantes por base")
                grafica_supabase("Militantes por base",
                                 [(x["Base"], x["Militantes"]) for x in datos_resumen], st.session_state["admin_degradados"][0])

                st.markdown("### Total de integrantes por base")
                grafica_supabase("Total de integrantes por base",
                                 [(x["Base"], x["Total de integrantes"]) for x in datos_resumen], st.session_state["admin_degradados"][1])
        except Exception as e:
            error_supabase("No se pudo generar el resumen estadístico.", e)

    if panel == "Bases" and sub == "Integrantes":
        cerrado_reg, cfg_ok = estado_registro()
        st.markdown("**Registro de integrantes por las bases**")
        if not cfg_ok:
            st.info("Para poder cerrar el registro, ejecuta una vez este SQL en Supabase (SQL Editor) y vuelve a abrir esta pantalla.")
            st.code(SQL_CONFIGURACION, language="sql")
        elif cerrado_reg:
            st.error("\U0001f512 El registro está CERRADO: los responsables de base ya no pueden agregar ni editar integrantes. "
                     "Siguen pudiendo enviar los enlaces de carnets y descargar sus listas. Tú puedes seguir editando desde aquí.")
            if st.button("Reabrir el registro para todas las bases", key="reg_reabrir"):
                try:
                    fijar_registro_cerrado(False)
                    programar_cierre(None)   # si no, volveria a cerrarse solo por la hora ya pasada
                    st.rerun()
                except Exception as e:
                    error_supabase("No se pudo reabrir el registro.", e)
        else:
            st.success("\U0001f7e2 El registro está ABIERTO: los responsables de base pueden agregar y editar integrantes.")
            if not st.session_state.get("reg_confirmar_cierre"):
                if st.button("Cerrar el registro para todas las bases", type="primary", key="reg_cerrar"):
                    st.session_state["reg_confirmar_cierre"] = True
                    st.rerun()
            else:
                st.warning("¿Seguro? Los responsables de base no podrán agregar ni editar integrantes hasta que lo reabras.")
                cc1, cc2 = st.columns(2)
                if cc1.button("Sí, cerrar ahora", type="primary", key="reg_cerrar_si"):
                    try:
                        fijar_registro_cerrado(True)
                        st.session_state.pop("reg_confirmar_cierre", None)
                        st.rerun()
                    except Exception as e:
                        error_supabase("No se pudo cerrar el registro.", e)
                if cc2.button("Cancelar", key="reg_cerrar_no"):
                    st.session_state.pop("reg_confirmar_cierre", None)
                    st.rerun()
            st.markdown("**Programar el cierre automático**")
            cierre_prog = cierre_programado()
            if cierre_prog:
                st.info(f"\u23f0 El registro se cerrará solo el {texto_fecha_pe(cierre_prog)} (hora de Perú).")
                if st.button("Quitar la programación", key="reg_quitar_prog"):
                    try:
                        programar_cierre(None)
                        st.rerun()
                    except Exception as e:
                        error_supabase("No se pudo quitar la programación.", e)
            ahora_pe = datetime.now(ZONA_PE)
            pf1, pf2 = st.columns(2)
            fecha_cierre = pf1.date_input("Fecha de cierre", value=(ahora_pe + timedelta(days=1)).date(), key="reg_prog_fecha")
            hora_cierre = pf2.time_input("Hora (Perú)", value=dt_time(12, 0), key="reg_prog_hora")
            if st.button("Programar cierre", key="reg_prog_ok"):
                dt_cierre = datetime.combine(fecha_cierre, hora_cierre, tzinfo=ZONA_PE)
                if dt_cierre <= ahora_pe:
                    st.error("Esa fecha y hora ya pasaron.")
                else:
                    try:
                        programar_cierre(dt_cierre)
                        st.rerun()
                    except Exception as e:
                        error_supabase("No se pudo programar el cierre.", e)
        if cfg_ok:
            with st.expander("Habilitar bases específicas aunque el registro esté cerrado", expanded=cerrado_reg):
                try:
                    mapa_bh = {str(b["id"]): b for b in sorted(cargar_bases(), key=lambda x: str(x.get("nombre_base", "")))}
                    actuales_bh = [i for i in sorted(bases_habilitadas()) if i in mapa_bh]
                    elegidas_bh = st.multiselect(
                        "Bases habilitadas", options=list(mapa_bh.keys()), default=actuales_bh, key="reg_bases_hab",
                        format_func=lambda i: f'{mapa_bh[i].get("nombre_base", "")} \u2014 {mapa_bh[i].get("provincia", "")}/{mapa_bh[i].get("distrito", "")}')
                    st.caption("Estas bases pueden agregar y editar integrantes aunque el registro general esté cerrado. "
                               "Quítalas de la lista cuando termine su plazo y guarda.")
                    if st.button("Guardar bases habilitadas", key="reg_bases_hab_ok"):
                        fijar_bases_habilitadas(elegidas_bh)
                        st.success(f"Guardado: {len(elegidas_bh)} base(s) habilitada(s).")
                except Exception as e:
                    error_supabase("No se pudo guardar las bases habilitadas.", e)
        st.divider()

    if panel == "Bases" and sub == "Crear base":
        st.subheader("Crear una base o comando")
        # Provincia y Distrito van FUERA de st.form: dentro de un formulario Streamlit no
        # vuelve a ejecutar la app al cambiar la provincia, y el distrito se quedaba sin opciones.
        n_cb = st.session_state.get("admin_crear_base_n", 0)
        msg_cb = st.session_state.pop("mostrar_msg_crear_base", None)
        if msg_cb:
            st.success(msg_cb)
        with st.container(border=True):
            nombre = st.text_input("Nombre de la base o comando", key=f"admin_cb_nombre_{n_cb}")
            provincia = st.selectbox("Provincia", ["Seleccionar provincia"] + PROVINCIAS,
                                     key=f"admin_cb_prov_{n_cb}")
            ds = sorted(DISTRITOS_PUNO.get(provincia, []))
            # La clave incluye la provincia: al cambiarla, el distrito se reinicia con sus opciones.
            distrito = st.selectbox("Distrito", ["Seleccionar distrito"] + ds,
                                    key=f"admin_cb_dist_{n_cb}_{provincia}", disabled=not ds)
            direccion = st.text_input("Direcci\u00f3n de la base o comando",
                                      placeholder="Ej.: Jr. Lima 123, a una cuadra de la plaza",
                                      key=f"admin_cb_dir_{n_cb}")
            usuario = st.text_input("Crear usuario de la base", key=f"admin_cb_user_{n_cb}").strip()
            password = st.text_input("Contrase\u00f1a inicial (m\u00ednimo 10 caracteres, con letras y n\u00fameros)",
                                     type="password", key=f"admin_cb_pw_{n_cb}")
            confirmar = st.text_input("Confirmar contrase\u00f1a", type="password", key=f"admin_cb_pw2_{n_cb}")
            acepta = st.checkbox("Confirmo que estoy autorizado para crear esta cuenta.",
                                 key=f"admin_cb_ok_{n_cb}")
            crear = st.button("Crear base", key=f"admin_cb_btn_{n_cb}")
        if crear:
            creada = False
            if (not nombre.strip() or provincia not in DISTRITOS_PUNO or distrito not in ds
                    or not direccion.strip()):
                st.warning("Completa el nombre, la provincia, el distrito y la direcci\u00f3n.")
            elif len(direccion.strip()) < 5:
                st.warning("Escribe una direcci\u00f3n m\u00e1s completa para poder ubicar la base.")
            elif not re.fullmatch(r"[A-Za-z0-9_.\-\u00F1\u00D1]{3,40}", usuario):
                st.warning("El usuario debe tener de 3 a 40 caracteres v\u00e1lidos.")
            elif not (10 <= len(password) <= 64 and re.search(r"[A-Za-z]", password) and re.search(r"\d", password)):
                st.warning("La contrase\u00f1a debe tener de 10 a 64 caracteres, con al menos una letra y un n\u00famero.")
            elif password != confirmar:
                st.warning("Las contrase\u00f1as no coinciden.")
            elif not acepta:
                st.warning("Confirma la autorizaci\u00f3n.")
            else:
                try:
                    existe = supabase.table("bases_campana").select("id").eq("usuario", usuario).limit(1).execute()
                    if existe.data:
                        st.error("Ese usuario ya est\u00e1 ocupado.")
                    else:
                        supabase.table("bases_campana").insert({
                            "nombre_base": nombre.strip(), "provincia": provincia,
                            "distrito": distrito, "direccion": direccion.strip(), "usuario": usuario,
                            "password_hash": crear_hash(password)
                        }).execute()
                        creada = True
                except Exception as e:
                    error_supabase("No se pudo crear la base.", e)
            if creada:
                # Se cambia el contador para que el formulario aparezca limpio.
                st.session_state["admin_crear_base_n"] = n_cb + 1
                st.session_state["mostrar_msg_crear_base"] = "Base creada correctamente."
                st.rerun()
 
 
    if panel == "Bases" and sub == "Integrantes":
        st.subheader("Bases e integrantes")
        try:
            bases = cargar_bases()
            if bases:
                mapa = {f'{b["nombre_base"]} \u2014 {b.get("provincia") or ""}/{b.get("distrito") or ""} (ID {b["id"]})': b for b in bases}
                label = st.selectbox("Seleccionar base", list(mapa.keys()))
                bsel = mapa[label]
                miembros = cargar_integrantes(bsel["id"])
                st.write(f'**Direcci\u00f3n de la base:** {bsel.get("direccion") or "Sin direcci\u00f3n registrada"}')
                st.write(f'**Integrantes:** {len(miembros)}')
                buscar = st.text_input("Buscar por nombre, apellido o DNI", key="buscar_admin")
                filtrados = [f for f in miembros if buscar.lower().strip() in
                             (nombre_completo(f) + " " + str(f.get("dni", ""))).lower()]
                if filtrados:
                    st.dataframe(dataframe_integrantes(filtrados), use_container_width=True, hide_index=True)
                    botones_lista(bsel, filtrados, "adm")
                else:
                    st.info("No hay coincidencias.")
            else:
                st.info("No hay bases registradas.")
        except Exception as e:
            error_supabase("No se pudieron consultar las bases e integrantes.", e)
 
    if panel == "Bases" and sub == "Administrar":
        st.subheader("Administrar bases")
        st.caption("Corrige datos, restablece contrase\u00f1as y elimina bases o integrantes.")
        try:
            msg_adm = st.session_state.pop("mostrar_msg_admin", None)
            if msg_adm:
                st.success(msg_adm)
            bases_adm = cargar_bases()
            if not bases_adm:
                st.info("Primero crea una base.")
            else:
                mapa_adm = {f'{b["nombre_base"]} \u2014 {b.get("provincia") or "sin provincia"} / {b.get("distrito") or "sin distrito"} (ID {b["id"]})': b
                            for b in bases_adm}
                bad = mapa_adm[st.selectbox("Base", list(mapa_adm.keys()), key="admin_adm_base")]
                bid = bad["id"]
                miembros = cargar_integrantes(bid)
 
                st.markdown("**Datos de la base**")
                nb = st.text_input("Nombre de la base o comando", value=bad["nombre_base"], key=f"admin_nb_{bid}")
                provs = ["Seleccionar provincia"] + PROVINCIAS
                pv = st.selectbox("Provincia", provs, key=f"admin_pv_{bid}",
                                  index=provs.index(bad["provincia"]) if bad.get("provincia") in PROVINCIAS else 0)
                dss = sorted(DISTRITOS_PUNO.get(pv, []))
                dops = ["Seleccionar distrito"] + dss
                ds = st.selectbox("Distrito", dops, key=f"admin_ds_{bid}_{pv}", disabled=not dss,
                                  index=dops.index(bad["distrito"]) if bad.get("distrito") in dss else 0)
                di = st.text_input("Direcci\u00f3n de la base o comando", value=bad.get("direccion") or "",
                                   key=f"admin_di_{bid}")
                us = st.text_input("Usuario de la base", value=bad["usuario"], key=f"admin_us_{bid}").strip()
                if st.button("Guardar datos de la base", key=f"admin_gb_{bid}"):
                    if not nb.strip() or pv not in DISTRITOS_PUNO or ds not in dss or not di.strip():
                        st.warning("Completa el nombre, la provincia, el distrito y la direcci\u00f3n.")
                    elif not re.fullmatch(r"[A-Za-z0-9_.-]{3,40}", us):
                        st.warning("El usuario debe tener de 3 a 40 caracteres v\u00e1lidos.")
                    elif (supabase.table("bases_campana").select("id").eq("usuario", us)
                          .neq("id", bid).limit(1).execute().data):
                        st.error("Ese usuario ya est\u00e1 ocupado por otra base.")
                    else:
                        supabase.table("bases_campana").update({
                            "nombre_base": nb.strip(), "provincia": pv, "distrito": ds,
                            "direccion": di.strip(), "usuario": us
                        }).eq("id", bid).execute()
                        st.session_state["mostrar_msg_admin"] = "Datos de la base actualizados."
                        st.rerun()
 
                st.divider()
                st.markdown("**Contrase\u00f1a del secretario general**")
                st.caption(f'Usuario: {bad["usuario"]}. \u00dasalo si perdieron la contrase\u00f1a; la anterior deja de funcionar.')
                if st.button("Generar contrase\u00f1a nueva", type="primary", key=f"admin_pw_{bid}"):
                    nueva = generar_clave()
                    supabase.table("bases_campana").update({"password_hash": crear_hash(nueva)}).eq("id", bid).execute()
                    limpiar_fallos("base:" + str(bad["usuario"]).lower())
                    st.success("Contrase\u00f1a restablecida. Entr\u00e9gasela al secretario general.")
                    st.code(nueva, language=None)
                    st.caption("C\u00f3piala ahora: no se vuelve a mostrar. Si la pierdes, genera otra.")
                with st.expander("Elegir yo la contrase\u00f1a"):
                    pa = st.text_input("Contrase\u00f1a nueva (m\u00ednimo 10 caracteres, con letras y n\u00fameros)",
                                       type="password", key=f"admin_pa_{bid}")
                    pb = st.text_input("Confirmar contrase\u00f1a", type="password", key=f"admin_pb_{bid}")
                    if st.button("Guardar contrase\u00f1a", key=f"admin_pg_{bid}"):
                        if not (10 <= len(pa) <= 64 and re.search(r"[A-Za-z]", pa) and re.search(r"\d", pa)):
                            st.warning("La contrase\u00f1a debe tener de 10 a 64 caracteres, con al menos una letra y un n\u00famero.")
                        elif pa != pb:
                            st.warning("Las contrase\u00f1as no coinciden.")
                        else:
                            supabase.table("bases_campana").update({"password_hash": crear_hash(pa)}).eq("id", bid).execute()
                            limpiar_fallos("base:" + str(bad["usuario"]).lower())
                            st.success("Contrase\u00f1a actualizada. La anterior ya no funciona.")
 
                st.divider()
                st.markdown(f"**Integrantes de la base** ({len(miembros)})")
                if not miembros:
                    st.info("Esta base no tiene integrantes.")
                else:
                    bq = st.text_input("Buscar por nombre o DNI", key=f"admin_bq_{bid}").strip().lower()
                    filtrados_adm = [f for f in miembros
                                     if bq in (nombre_completo(f) + " " + str(f.get("dni", ""))).lower()]
                    if not filtrados_adm:
                        st.info("No hay coincidencias.")
                    else:
                        etiquetas = {f'{f.get("apellidos", "")}, {f.get("nombres", "")} (DNI {f.get("dni", "")})': f
                                     for f in filtrados_adm}
                        m = etiquetas[st.selectbox("Integrante", list(etiquetas.keys()), key=f"admin_im_{bid}")]
                        mid = m["id"]
                        if m.get("foto_url"):
                            st.image(m["foto_url"], width=110)
                        if credencial_de_dni(m["dni"]):
                            st.caption("Esta persona tiene credencial. Si cambias el DNI, se elimina y hay que generar una nueva.")
                        destinos = {f'{b["nombre_base"]} (ID {b["id"]})': b["id"] for b in bases_adm}
                        cargo_act = m.get("cargo") or ""
                        with st.form(f"admin_form_ed_{mid}"):
                            e_nom = st.text_input("Nombres", value=m.get("nombres", ""), key=f"admin_en_{mid}")
                            e_ape = st.text_input("Apellidos", value=m.get("apellidos", ""), key=f"admin_ea_{mid}")
                            e_dni = st.text_input("DNI (8 d\u00edgitos)", value=str(m.get("dni", "")), key=f"admin_ed_{mid}")
                            e_cel = st.text_input("Celular (9 a 15 d\u00edgitos)", value=str(m.get("celular", "")),
                                                  key=f"admin_ec_{mid}")
                            e_csel = st.selectbox("Cargo o condici\u00f3n", CARGOS, key=f"admin_cs_{mid}",
                                                  index=CARGOS.index(cargo_act) if cargo_act in CARGOS else len(CARGOS) - 1)
                            e_otro = st.text_input("Si elegiste \u00abOtro\u00bb, especifica el cargo", key=f"admin_co_{mid}",
                                                   value="" if cargo_act in CARGOS else cargo_act)
                            e_base = st.selectbox("Base del integrante (c\u00e1mbiala para moverlo)", list(destinos.keys()),
                                                  index=list(destinos.values()).index(m["base_id"]) if m["base_id"] in destinos.values() else 0,
                                                  key=f"admin_eb_{mid}")
                            e_foto = st.file_uploader("Cambiar fotograf\u00eda (opcional)", type=["jpg", "jpeg", "png"],
                                                      key=f"admin_ef_{mid}")
                            e_quitar = st.checkbox("Quitar la fotograf\u00eda actual", key=f"admin_eq_{mid}")
                            guardar_ed = st.form_submit_button("Guardar cambios")
                        if guardar_ed:
                            cargo_final = e_otro.strip() if e_csel == "Otro" else e_csel
                            dni_n = e_dni.strip()
                            destino_id = destinos[e_base]
                            if not e_nom.strip() or not e_ape.strip():
                                st.warning("Completa nombres y apellidos.")
                            elif not re.fullmatch(r"\d{8}", dni_n):
                                st.warning("El DNI debe tener 8 d\u00edgitos.")
                            elif not re.fullmatch(r"\+?\d{9,15}", e_cel.strip()):
                                st.warning("Celular inv\u00e1lido.")
                            elif e_csel == "Otro" and not cargo_final:
                                st.warning("Especifica el cargo.")
                            elif e_foto is not None and e_foto.size > MAX_IMG_BYTES:
                                st.warning("La fotograf\u00eda debe pesar menos de 8 MB.")
                            elif (supabase.table("integrantes_base").select("id").eq("base_id", destino_id)
                                  .eq("dni", dni_n).neq("id", mid).limit(1).execute().data):
                                st.error("Ese DNI ya est\u00e1 registrado en esa base.")
                            else:
                                try:
                                    guardar_edicion_integrante(m, {
                                        "nombres": e_nom.strip(), "apellidos": e_ape.strip(), "dni": dni_n,
                                        "celular": e_cel.strip(), "cargo": cargo_final, "base_id": destino_id,
                                    }, e_foto, e_quitar)
                                    st.session_state["mostrar_msg_admin"] = "Datos del integrante actualizados."
                                    st.rerun()
                                except ValueError as ve:
                                    st.warning(str(ve))
                        with st.expander("Eliminar a este integrante"):
                            st.warning("Se eliminan sus datos, su fotograf\u00eda y su asistencia registrada. Si tiene credencial "
                                       "y no est\u00e1 registrado en otra base, esa credencial tambi\u00e9n se elimina. No se puede deshacer.")
                            ok_del = st.checkbox("Confirmo que quiero eliminar a esta persona", key=f"admin_delok_{mid}")
                            if st.button("Eliminar integrante", key=f"admin_delbtn_{mid}", disabled=not ok_del):
                                eliminar_integrantes([m])
                                st.session_state["mostrar_msg_admin"] = "Integrante eliminado."
                                st.rerun()
 
                st.divider()
                with st.expander("Eliminar esta base"):
                    st.warning(f'Se eliminan la base, sus {len(miembros)} integrantes, sus fotograf\u00edas y las credenciales '
                               'ligadas a ellos. No se puede deshacer.')
                    conf = st.text_input("Escribe el nombre exacto de la base para confirmar", key=f"admin_delb_{bid}")
                    if st.button("Eliminar base", type="primary", key=f"admin_delbtn_b_{bid}",
                                 disabled=conf.strip() != str(bad["nombre_base"]).strip()):
                        eliminar_integrantes(miembros)
                        supabase.table("bases_campana").delete().eq("id", bid).execute()
                        st.session_state["mostrar_msg_admin"] = "Base eliminada."
                        st.rerun()
        except Exception as e:
            error_supabase("No se pudo completar la acci\u00f3n de administraci\u00f3n.", e)
 
    if panel == "Buscar":
        st.subheader("🔎 Buscar persona")
        st.caption("Escribe un nombre, un apellido o el DNI. Verás a qué base(s) pertenece y con quiénes está en cada una.")

        def _norm_bp(t):
            t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode()
            return re.sub(r"\s+", " ", t).strip().lower()

        consulta_bp = st.text_input("Nombre, apellido o DNI", key="bp_texto",
                                    placeholder="Ej.: Lucano  ·  Yara Lucano  ·  01221079")
        texto_bp = _norm_bp(consulta_bp)
        if len(texto_bp) < 3:
            st.info("Escribe al menos 3 letras o números para buscar.")
        else:
            try:
                bases_bp = {b["id"]: b for b in cargar_bases()}
                todos_bp = cargar_integrantes()
                personas_bp, por_base_bp, bases_de_dni = {}, {}, {}
                for f in todos_bp:
                    dni_f = str(f.get("dni") or "").strip()
                    personas_bp.setdefault(dni_f or f"id-{f['id']}", []).append(f)
                    por_base_bp.setdefault(f.get("base_id"), []).append(f)
                    if dni_f:
                        bases_de_dni.setdefault(dni_f, set()).add(f.get("base_id"))
                palabras_bp = texto_bp.split()
                hallados = []
                for clave, regs in personas_bp.items():
                    junto = _norm_bp(" ".join(nombre_completo(r) + " " + str(r.get("dni") or "") for r in regs))
                    if all(p in junto for p in palabras_bp):
                        hallados.append(regs)
                hallados.sort(key=lambda regs: _norm_bp(f'{regs[0].get("apellidos", "")} {regs[0].get("nombres", "")}'))
                en_varias = sum(1 for regs in hallados if len({r.get("base_id") for r in regs}) > 1)
                if not hallados:
                    st.info("No se encontró a nadie con esos datos.")
                else:
                    m1, m2 = st.columns(2)
                    m1.metric("Personas encontradas", len(hallados))
                    m2.metric("En más de una base", en_varias)
                    MAX_BP = 25
                    if len(hallados) > MAX_BP:
                        st.caption(f"Se muestran las primeras {MAX_BP}. Escribe más datos (por ejemplo el nombre completo o el DNI) para afinar.")
                    mostrar = hallados[:MAX_BP]
                    for regs in mostrar:
                        p = regs[0]
                        ids_regs = {r["id"] for r in regs}
                        ids_base = []
                        for r in regs:
                            if r.get("base_id") not in ids_base:
                                ids_base.append(r.get("base_id"))
                        n_b = len(ids_base)
                        etiqueta = (f'{nombre_completo(p)} · DNI {p.get("dni") or "—"} · '
                                    + (f"⚠️ {n_b} bases" if n_b > 1 else "1 base"))
                        with st.expander(etiqueta, expanded=(len(mostrar) <= 3)):
                            cel = next((r.get("celular") for r in regs if r.get("celular")), "")
                            if cel:
                                st.write(f"📱 {cel}")
                            if n_b > 1:
                                st.warning(f"Esta persona está registrada en {n_b} bases.")
                            for bid in ids_base:
                                b = bases_bp.get(bid, {})
                                reg_b = next(r for r in regs if r.get("base_id") == bid)
                                compas = [r for r in por_base_bp.get(bid, []) if r["id"] not in ids_regs]
                                st.markdown(f'**🏠 {b.get("nombre_base") or "(base no encontrada)"}**')
                                ubic = ubicacion_texto(b) if b else ""
                                if ubic:
                                    st.caption(ubic)
                                st.write(f'Cargo en esta base: **{reg_b.get("cargo") or "—"}** · '
                                         f'Compañeros en la base: **{len(compas)}**')
                                if compas:
                                    df_c = dataframe_integrantes(compas)
                                    df_c["En otra base"] = [
                                        "Sí" if len(bases_de_dni.get(str(c.get("dni") or "").strip(), ())) > 1 else ""
                                        for c in compas]
                                    st.dataframe(df_c, use_container_width=True, hide_index=True)
                                else:
                                    st.caption("No hay más integrantes registrados en esta base.")
                                if bid != ids_base[-1]:
                                    st.divider()
            except Exception as e:
                error_supabase("No se pudo realizar la búsqueda.", e)

    if panel == "Fotos":
        st.subheader("Revisar fotos")
        if not foto_revision_disponible():
            st.info("Para usar la revisión de fotos, ejecuta una vez este SQL en Supabase (SQL Editor) y vuelve a abrir esta pantalla.")
            st.code("alter table integrantes_base\n  add column if not exists foto_estado text default 'pendiente',\n  add column if not exists foto_aviso text,\n  add column if not exists foto_motivo text;", language="sql")
        else:
            try:
                mapa_bases = {b["id"]: b["nombre_base"] for b in cargar_bases()}
                todas = traer_todo(lambda: supabase.table("integrantes_base")
                                   .select("id,base_id,nombres,apellidos,dni,foto_url,foto_estado,foto_aviso,foto_motivo")
                                   .or_("foto_url.not.is.null,foto_estado.eq.rechazada").order("id"))
                for f in todas:
                    f["foto_estado"] = f.get("foto_estado") or "pendiente"
                c1, c2, c3 = st.columns(3)
                c1.metric("Pendientes", sum(f["foto_estado"] == "pendiente" for f in todas))
                c2.metric("Aprobadas", sum(f["foto_estado"] == "aprobada" for f in todas))
                c3.metric("Rechazadas", sum(f["foto_estado"] == "rechazada" for f in todas))
                fc1, fc2 = st.columns(2)
                est = fc1.selectbox("Estado", ["Pendientes", "Aprobadas", "Rechazadas", "Todas"], key="fotos_f_estado")
                nombres_bases = ["Todas las bases"] + sorted(set(mapa_bases.values()))
                bsel = fc2.selectbox("Base", nombres_bases, key="fotos_f_base")
                solo_aviso = st.checkbox("Solo fotos con aviso (sin rostro detectado)", key="fotos_f_aviso")
                motivo = st.selectbox("Motivo al rechazar", ["Foto inadecuada o no es un rostro", "Foto borrosa u oscura",
                                      "Rostro tapado (lentes oscuros, gorra)", "Foto de otra persona"], key="fotos_motivo")
                clave = {"Pendientes": "pendiente", "Aprobadas": "aprobada", "Rechazadas": "rechazada"}.get(est)
                lista = [f for f in todas
                         if (clave is None or f["foto_estado"] == clave)
                         and (bsel == "Todas las bases" or mapa_bases.get(f["base_id"]) == bsel)
                         and (not solo_aviso or f.get("foto_aviso"))]
                msg_rech = st.session_state.pop("msg_fotos_rech", None)
                if msg_rech:
                    st.success(msg_rech)
                if est == "Rechazadas" and lista:
                    n_rech = st.session_state.get("fotos_rech_n", 0)
                    st.markdown("**Rechazados para depurar** (por si alguien solo hizo una broma)")
                    opc_rech = {f'{nombre_completo(f)} · DNI {f.get("dni", "")} · {mapa_bases.get(f["base_id"], "")}': f for f in lista}
                    elegidos = st.multiselect("Elegir a quienes eliminar", list(opc_rech.keys()), key=f"fotos_rech_sel_{n_rech}")
                    if elegidos:
                        st.warning(f"Se eliminarán {len(elegidos)} persona(s) con todos sus datos y, si es el caso, su credencial. No se puede deshacer.")
                        ok_rech = st.checkbox("Confirmo que quiero eliminar a estas personas", key=f"fotos_rech_ok_{n_rech}")
                        if st.button("Eliminar seleccionados", key=f"fotos_rech_btn_{n_rech}", disabled=not ok_rech):
                            eliminar_integrantes([opc_rech[k] for k in elegidos])
                            st.session_state["fotos_rech_n"] = n_rech + 1
                            st.session_state["msg_fotos_rech"] = f"Se eliminaron {len(elegidos)} persona(s)."
                            st.rerun()
                por_pag = 12
                paginas = max(1, -(-len(lista) // por_pag))
                pag = st.number_input("Página", min_value=1, max_value=paginas, value=1, step=1, key="fotos_pag") if paginas > 1 else 1
                if not lista:
                    st.info("No hay fotos con este filtro.")
                trozo = lista[(pag - 1) * por_pag: pag * por_pag]
                for i in range(0, len(trozo), 2):
                    cols = st.columns(2)
                    for col, f in zip(cols, trozo[i:i + 2]):
                        with col:
                            with st.container(border=True):
                                if f.get("foto_url"):
                                    st.image(f["foto_url"], use_container_width=True)
                                else:
                                    st.caption("Foto eliminada. Falta que suban una nueva.")
                                st.markdown(f"**{_html.escape(nombre_completo(f))}**")
                                st.caption(f"{mapa_bases.get(f['base_id'], '')} · DNI {f.get('dni', '')}")
                                if f.get("foto_aviso"):
                                    st.warning(f["foto_aviso"])
                                if f["foto_estado"] == "rechazada":
                                    st.error(f.get("foto_motivo") or "Rechazada")
                                if f["foto_estado"] == "pendiente":
                                    b1, b2 = st.columns(2)
                                    if b1.button("Aprobar", key=f"fa_{f['id']}", use_container_width=True):
                                        supabase.table("integrantes_base").update({"foto_estado": "aprobada", "foto_motivo": None}).eq("id", f["id"]).execute()
                                        st.rerun()
                                    if b2.button("Rechazar", key=f"fr_{f['id']}", use_container_width=True):
                                        st.session_state[f"fotos_conf_{f['id']}"] = True
                                        st.rerun()
                                    if st.session_state.get(f"fotos_conf_{f['id']}"):
                                        st.warning("Se eliminará esta fotografía para liberar espacio. Los datos de la persona se conservan.")
                                        k1, k2 = st.columns(2)
                                        if k1.button("Sí, rechazar", key=f"frs_{f['id']}", type="primary", use_container_width=True):
                                            rechazar_foto(f, motivo)
                                            st.session_state.pop(f"fotos_conf_{f['id']}", None)
                                            st.rerun()
                                        if k2.button("Cancelar", key=f"frc_{f['id']}", use_container_width=True):
                                            st.session_state.pop(f"fotos_conf_{f['id']}", None)
                                            st.rerun()
                                else:
                                    if f["foto_estado"] == "rechazada" and f.get("foto_url"):
                                        if st.button("Eliminar foto ahora", key=f"fe_{f['id']}", use_container_width=True):
                                            rechazar_foto(f, f.get("foto_motivo") or "Foto rechazada")
                                            st.rerun()
                                    if f.get("foto_url"):
                                        if st.button("Volver a pendiente", key=f"fp_{f['id']}", use_container_width=True):
                                            supabase.table("integrantes_base").update({"foto_estado": "pendiente", "foto_motivo": None}).eq("id", f["id"]).execute()
                                            st.rerun()
            except Exception as e:
                error_supabase("No se pudo cargar la revisión de fotos.", e)

    if panel == "Reuniones":
        st.subheader("Reuniones y asistencia")
        with st.form("crear_reunion"):
            nr = st.text_input("Nombre de la reuni\u00f3n")
            fr = st.date_input("Fecha de la reuni\u00f3n", value=date.today())
            lr = st.text_input("Lugar (opcional)")
            crear_r = st.form_submit_button("Crear reuni\u00f3n")
        if crear_r:
            if not nr.strip():
                st.warning("Escribe el nombre de la reuni\u00f3n.")
            else:
                try:
                    supabase.table("reuniones").insert({
                        "nombre": nr.strip(), "fecha": fr.isoformat(),
                        "lugar": lr.strip() or None
                    }).execute()
                    st.success("Reuni\u00f3n creada.")
                except Exception as e:
                    error_supabase("No se pudo crear la reuni\u00f3n.", e)
        st.divider()
        try:
            reuniones = (supabase.table("reuniones").select("id,nombre,fecha,lugar")
                         .order("fecha", desc=True).execute().data or [])
            bases = cargar_bases()
            if reuniones and bases:
                rm = {f'{r["fecha"]} \u2014 {r["nombre"]} (ID {r["id"]})': r for r in reuniones}
                bm = {f'{b["nombre_base"]} \u2014 {b.get("provincia") or ""}/{b.get("distrito") or ""} (ID {b["id"]})': b for b in bases}
                rsel = rm[st.selectbox("Seleccionar reuni\u00f3n", list(rm.keys()))]
                bsel = bm[st.selectbox("Seleccionar base para pasar lista", list(bm.keys()))]
                miembros = cargar_integrantes(bsel["id"])
                asistencia = (supabase.table("asistencias")
                              .select("integrante_id,presente")
                              .eq("reunion_id", rsel["id"]).execute().data or [])
                estado = {a["integrante_id"]: a.get("presente", False) for a in asistencia}
                presentes = 0
                if miembros:
                    for m in miembros:
                        c1, c2 = st.columns([4, 1])
                        c1.write(f'**{nombre_completo(m)}** \u00b7 {m.get("cargo") or "Sin cargo"}')
                        ya = estado.get(m["id"], False)
                        if ya:
                            presentes += 1
                            c2.button("\u2713 Presente", key=f"pres_{rsel['id']}_{m['id']}", disabled=True,
                                      use_container_width=True)
                            # Corregir un error: quita la asistencia de esta reunion (se puede volver a marcar).
                            if c2.button("Desmarcar", key=f"des_{rsel['id']}_{m['id']}",
                                         use_container_width=True):
                                supabase.table("asistencias").delete() \
                                    .eq("reunion_id", rsel["id"]).eq("integrante_id", m["id"]).execute()
                                st.rerun()
                        elif c2.button("Marcar presente", key=f"mar_{rsel['id']}_{m['id']}",
                                       use_container_width=True):
                            supabase.table("asistencias").upsert({
                                "reunion_id": rsel["id"], "integrante_id": m["id"],
                                "presente": True
                            }, on_conflict="reunion_id,integrante_id").execute()
                            st.rerun()
                    st.metric("Presentes registrados en esta base", presentes)
                else:
                    st.info("Esta base no tiene integrantes.")
                st.divider()
                st.subheader("Historial de la reuni\u00f3n")
                historial = (supabase.table("asistencias")
                             .select("integrante_id,presente,integrantes_base(nombres,apellidos,dni,cargo)")
                             .eq("reunion_id", rsel["id"]).eq("presente", True)
                             .execute().data or [])
                if historial:
                    historial_df = pd.DataFrame([{
                        "Integrante": nombre_completo(a.get("integrantes_base") or {}),
                        "DNI": (a.get("integrantes_base") or {}).get("dni", ""),
                        "Cargo": (a.get("integrantes_base") or {}).get("cargo", ""),
                        "Estado": "Presente"
                    } for a in historial])
                    st.dataframe(historial_df, use_container_width=True, hide_index=True)
                    st.download_button(
                        "Descargar asistencia de esta reuni\u00f3n (Excel)",
                        excel_bytes(historial_df, "Asistencia"),
                        f"asistencia_reunion_{rsel['id']}.xlsx",
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                else:
                    st.info("Todav\u00eda no se ha marcado a nadie como presente.")
            elif not reuniones:
                st.info("Primero crea una reuni\u00f3n.")
            else:
                st.info("Primero registra una base.")
        except Exception as e:
            error_supabase("No se pudo cargar el m\u00f3dulo de asistencia.", e)
 
    if panel == "Exportar":
        st.subheader("Exportar datos")
        try:
            bases = cargar_bases()
            integrantes = cargar_integrantes()
            prov = st.selectbox("Filtrar por provincia", ["Todas"] + PROVINCIAS, key="exp_prov")
            bases_f = [b for b in bases if prov == "Todas" or b.get("provincia") == prov]
            mapa = {b["id"]: b for b in bases_f}
            integ_f = [i for i in integrantes if i.get("base_id") in mapa]
            cuenta = {}
            for i in integ_f:
                cuenta[i["base_id"]] = cuenta.get(i["base_id"], 0) + 1
            if not bases_f:
                st.info("No hay bases para este filtro.")
            else:
                dfb = pd.DataFrame([{
                    "Base": b.get("nombre_base", ""),
                    "Provincia": b.get("provincia") or "",
                    "Distrito": b.get("distrito") or "",
                    "Direcci\u00f3n": b.get("direccion") or "",
                    "Usuario": b.get("usuario", ""),
                    "Integrantes": cuenta.get(b["id"], 0),
                    "Fecha de creaci\u00f3n": str(b.get("fecha_registro", ""))[:10],
                } for b in bases_f])
                resumen = (dfb.groupby("Provincia", as_index=False)
                           .agg(Bases=("Base", "count"), Integrantes=("Integrantes", "sum")))
                dfi = dataframe_detallado(integ_f, mapa)
                st.write(f"**{len(bases_f)}** bases \u00b7 **{len(integ_f)}** integrantes")
                st.download_button(
                    "Descargar Excel completo (Resumen, Bases e Integrantes)",
                    excel_multihoja({"Resumen": resumen, "Bases": dfb, "Integrantes": dfi},
                                    titulo=f"Registro de bases \u2014 {prov} \u2014 {date.today().strftime('%d/%m/%Y')}"),
                    f"registro_bases_{nombre_archivo_seguro(prov)}.xlsx", MIME_XLSX, key="xl_completo")
                sg_por_base = {}
                for i in integ_f:
                    if es_secretario_general(i.get("cargo")):
                        sg_por_base.setdefault(i["base_id"], []).append(i)
                filas_sg = []
                for b in bases_f:
                    sgs = sg_por_base.get(b["id"], [])
                    filas_sg.append({
                        "Base": b.get("nombre_base", ""), "Provincia": b.get("provincia") or "",
                        "Distrito": b.get("distrito") or "",
                        "Secretario(a) general": "; ".join(nombre_completo(f) for f in sgs) or "Sin registrar",
                        "Celular": "; ".join(str(f.get("celular", "")) for f in sgs),
                        "Celular con c\u00f3digo de pa\u00eds": "; ".join(
                            "+" + celular_whatsapp(f.get("celular")) for f in sgs if celular_whatsapp(f.get("celular"))),
                    })
                with st.expander("Secretarios generales por base", expanded=False):
                    df_sg = pd.DataFrame(filas_sg)[["Base", "Provincia", "Distrito", "Secretario(a) general", "Celular"]]
                    st.dataframe(df_sg.sort_values(["Provincia", "Base"]), use_container_width=True, hide_index=True)
                with st.expander("Enviar por WhatsApp a los secretarios generales", expanded=False):
                    if not APP_PUBLIC_URL:
                        st.warning("Falta configurar APP_PUBLIC_URL: el mensaje saldr\u00e1 sin enlace de descarga.")
                    _hay_sg = False
                    for b in sorted(bases_f, key=lambda x: str(x.get("nombre_base", "")).lower())[:300]:
                        for f in sg_por_base.get(b["id"], []):
                            _hay_sg = True
                            _msg = mensaje_secretario_whatsapp(nombre_completo(f), b.get("nombre_base", ""))
                            _enl = enlace_whatsapp(f.get("celular"), _msg)
                            _nom_b = _html.escape(str(b.get("nombre_base", "")).replace('"', ""))
                            if _enl:
                                st.markdown(f"**{_nom_b}** \u00b7 {_html.escape(nombre_completo(f))} \u00b7 [Abrir WhatsApp]({_enl})")
                            else:
                                st.markdown(f"**{_nom_b}** \u00b7 {_html.escape(nombre_completo(f))} \u00b7 sin celular v\u00e1lido")
                    if not _hay_sg:
                        st.info("No hay secretarios generales registrados en esta selecci\u00f3n.")
                st.download_button(
                    "Descargar Excel solo de secretarios generales",
                    excel_bytes(dataframe_secretarios(bases_f, integ_f), "Secretarios generales",
                                titulo=f"Secretarios generales \u2014 {prov} \u2014 {date.today().strftime('%d/%m/%Y')}"),
                    f"secretarios_generales_{nombre_archivo_seguro(prov)}.xlsx", MIME_XLSX, key="xl_sg")
                st.divider()
                st.write("**Un Excel y dos PDF por base** (lista y hoja de firmas), en un solo ZIP.")
                if st.button("Preparar ZIP por base", key="zip_bases_btn"):
                    with st.spinner("Preparando archivos\u2026"):
                        por_base = {}
                        for i in integ_f:
                            por_base.setdefault(i["base_id"], []).append(i)
                        buf = io.BytesIO()
                        pdf_ok = True
                        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
                            for b in bases_f:
                                ms = por_base.get(b["id"], [])
                                carpeta = f'{nombre_archivo_seguro(b["nombre_base"])}_{b["id"]}'
                                titulo = f'Lista de integrantes \u2014 {b["nombre_base"]}'
                                z.writestr(f"{carpeta}/integrantes.xlsx",
                                           excel_bytes(dataframe_detallado(ms, mapa), "Integrantes", titulo=titulo))
                                if pdf_ok:
                                    try:
                                        z.writestr(f"{carpeta}/lista.pdf",
                                                   pdf_lista(titulo, ubicacion_texto(b), ms))
                                        z.writestr(f"{carpeta}/firmas.pdf",
                                                   pdf_lista(titulo, ubicacion_texto(b), ms, con_firma=True))
                                    except ImportError:
                                        pdf_ok = False
                        st.session_state["mostrar_zip_bases"] = {"prov": prov, "datos": buf.getvalue(),
                                                                 "sin_pdf": not pdf_ok}
                zb = st.session_state.get("mostrar_zip_bases")
                if zb:
                    st.download_button(f'Descargar ZIP por base (provincia: {zb["prov"]})', zb["datos"],
                                       "listas_por_base.zip", "application/zip", key="dl_zip_bases")
                    if zb.get("sin_pdf"):
                        st.caption("El ZIP no incluye PDF porque falta instalar reportlab.")
                st.caption("Los archivos contienen datos personales (DNI y celular). Man\u00e9jalos con cuidado.")
        except Exception as e:
            error_supabase("No se pudieron preparar los archivos.", e)
 
    if panel == "Credenciales" and sub == "Una persona":
        st.subheader("\U0001faaa Generar credenciales QR")
        if not APP_PUBLIC_URL:
            st.warning("Configura APP_PUBLIC_URL en Secrets con la URL p\u00fablica de tu aplicaci\u00f3n para que los QR puedan abrir la verificaci\u00f3n.")
        try:
            todos = cargar_integrantes()
            unicos = {}
            for f in todos:
                dni = str(f.get("dni", "")).strip()
                if dni:
                    unicos[dni] = f
            if unicos:
                opciones = {f'{nombre_completo(f)} (DNI: {dni})': f for dni, f in unicos.items()}
                seleccion = st.selectbox("Selecciona al integrante", list(opciones.keys()))
                integrante = opciones[seleccion]
                # Recupera las bases asociadas al mismo DNI; no publica DNI en el QR.
                bases_info = datos_bases_por_dni(integrante["dni"])
                principal = next((b for b in bases_info if b["id"] == integrante.get("base_id")),
                                 bases_info[0] if bases_info else {})
                integrante_render = dict(integrante)
                integrante_render["nombre_base"] = ", ".join(b["nombre_base"] for b in bases_info)
                # Antes la provincia y el distrito salian vacios en la credencial.
                integrante_render["provincia"] = principal.get("provincia") or ""
                integrante_render["distrito"] = principal.get("distrito") or ""
                plantillas = listar_plantillas()
                activas = [p for p in plantillas if p.get("activa")]
                if activas:
                    plantilla = activas[0]
                else:
                    plantilla = {
                        "id": None, "nombre": "Plantilla predeterminada",
                        "frontal_path": None, "posterior_path": None
                    }
                st.write(f'**Integrante:** {nombre_completo(integrante)}')
                st.write(f'**Plantilla:** {plantilla["nombre"]}')
                cred_actual = credencial_de_dni(integrante["dni"])
                vigente = bool(cred_actual) and cred_actual.get("estado") == "vigente"
                accion = None
                if vigente:
                    st.write(f'**Estado de la credencial:** {cred_actual["estado"]} \u00b7 emitida el {str(cred_actual.get("emitida_en", ""))[:10]}')
                    if token_reproducible(integrante["dni"], cred_actual):
                        if st.button("Volver a descargar credencial", type="primary", key="redescargar_cred"):
                            accion = "descargar"
                        st.caption("Muestra la misma credencial, con el mismo QR. No cambia nada.")
                    else:
                        st.info("Esta credencial se emiti\u00f3 con una versi\u00f3n anterior y no se puede volver a descargar. "
                                "Elim\u00ednala y gen\u00e9rala de nuevo una sola vez; desde entonces ya podr\u00e1s volver a descargarla.")
                    confirma_borrar = st.checkbox("Confirmo que quiero eliminar esta credencial",
                                                  key=f'credencial_conf_{integrante["dni"]}')
                    if st.button("Eliminar credencial", key="eliminar_cred", disabled=not confirma_borrar):
                        supabase.table("credenciales").delete().eq("id", cred_actual["id"]).execute()
                        st.session_state.pop("credencial_generada", None)
                        st.session_state.pop("credencial_reverso", None)
                        st.success("Credencial eliminada. Su QR ya no es v\u00e1lido. Ahora puedes generar una nueva.")
                elif st.button("Generar credencial", type="primary", key="generar_cred"):
                    accion = "nueva"
                if accion:
                    if not APP_PUBLIC_URL:
                        st.error("No se puede emitir un QR funcional hasta configurar APP_PUBLIC_URL.")
                    else:
                        # Primero se generan las imagenes; solo se guarda en la base si todo salio bien.
                        cred_id = cred_actual["id"] if accion == "descargar" else str(uuid.uuid4())
                        token = token_credencial(integrante["dni"], cred_id)
                        url_qr = f"{APP_PUBLIC_URL}/?verificar={quote(token)}"
                        frente = componer_credencial(integrante_render, plantilla, url_qr, "frontal")
                        buffer = io.BytesIO()
                        frente.save(buffer, format="PNG")
                        reverso_bytes = None
                        if plantilla.get("posterior_path"):
                            reverso = componer_credencial(integrante_render, plantilla, url_qr, "posterior")
                            rb = io.BytesIO()
                            reverso.save(rb, format="PNG")
                            reverso_bytes = rb.getvalue()
                        if accion == "nueva":
                            emitir_credencial(integrante, plantilla.get("id"), cred_id, token)
                        st.session_state["credencial_generada"] = buffer.getvalue()
                        st.session_state["credencial_dni"] = str(integrante["dni"])
                        st.session_state["credencial_nombre"] = re.sub(r"[^A-Za-z0-9_-]", "_", str(integrante["dni"]))
                        if reverso_bytes:
                            st.session_state["credencial_reverso"] = reverso_bytes
                        else:
                            st.session_state.pop("credencial_reverso", None)
                        if accion == "descargar":
                            st.success("Credencial lista para descargar. Es la misma de siempre, con el mismo QR.")
                        else:
                            st.success("Credencial generada. Escanea el QR para probar la verificaci\u00f3n.")
                if (st.session_state.get("credencial_generada")
                        and st.session_state.get("credencial_dni") == str(integrante["dni"])):
                    panel_contacto("Persona de esta credencial", [integrante])
                    # El enlace del numero abre el chat VACIO (solo es para contactar). Este si lleva el mensaje
                    # con el enlace personal de descarga ya escrito.
                    try:
                        cred_wa = credencial_de_dni(integrante["dni"])
                        if cred_wa and cred_wa.get("estado") == "vigente" and token_reproducible(integrante["dni"], cred_wa):
                            enlace_p = enlace_descarga(integrante["dni"], cred_wa["id"])
                            url_wa = enlace_whatsapp(integrante.get("celular"), mensaje_carnet_whatsapp(integrante, enlace_p)) if enlace_p else ""
                            if url_wa:
                                st.markdown(f"\U0001f4f2 [**Enviar el carnet por WhatsApp (con mensaje y enlace)**]({url_wa})")
                                if int(cred_wa.get("descargas") or 0) >= MAX_DESCARGAS:
                                    st.caption("Esta persona ya agot\u00f3 sus descargas. Habil\u00edtala en Credenciales \u2192 Generadas para que el enlace funcione.")
                            else:
                                st.caption("No se puede armar el mensaje de WhatsApp: falta un celular v\u00e1lido.")
                    except Exception as e:
                        logger.warning("No se pudo armar el WhatsApp de la credencial: %r", e)
                    st.image(st.session_state["credencial_generada"], caption="Vista previa")
                    nombre_archivo = st.session_state.get("credencial_nombre", "credencial")
                    st.download_button("Descargar credencial frontal (PNG)",
                        st.session_state["credencial_generada"], f"carnet_{nombre_archivo}.png", "image/png")
                    if st.session_state.get("credencial_reverso"):
                        st.image(st.session_state["credencial_reverso"], caption="Reverso")
                        st.download_button("Descargar reverso (PNG)",
                            st.session_state["credencial_reverso"], f"carnet_{nombre_archivo}_reverso.png", "image/png")
                    try:
                        from reportlab.pdfgen import canvas
                        from reportlab.lib.utils import ImageReader
                        pdf = io.BytesIO()
                        img = Image.open(io.BytesIO(st.session_state["credencial_generada"])).convert("RGB")
                        pw = (85.6 if img.width >= img.height else 54) * 2.83465
                        ph = pw * img.height / img.width
                        c = canvas.Canvas(pdf, pagesize=(pw, ph))
                        c.drawImage(ImageReader(io.BytesIO(_img_pdf(st.session_state["credencial_generada"]))), 0, 0, width=pw, height=ph)
                        c.showPage()
                        if st.session_state.get("credencial_reverso"):
                            img2 = Image.open(io.BytesIO(st.session_state["credencial_reverso"])).convert("RGB")
                            ph2 = pw * img2.height / img2.width
                            c.setPageSize((pw, ph2))
                            c.drawImage(ImageReader(io.BytesIO(_img_pdf(st.session_state["credencial_reverso"]))), 0, 0, width=pw, height=ph2)
                            c.showPage()
                        c.save()
                        st.download_button("Descargar credencial (PDF)", pdf.getvalue(),
                                           f"carnet_{nombre_archivo}.pdf", "application/pdf")
                    except Exception as e:
                        logger.warning("PDF no disponible: %r", e)
                        st.caption("El PDF no est\u00e1 disponible en este momento. Puedes usar las im\u00e1genes PNG.")
            else:
                st.info("Todav\u00eda no hay integrantes registrados.")
        except Exception as e:
            error_supabase("No se pudo preparar la credencial.", e)
 
    if panel == "Credenciales" and sub == "Varias personas":
        st.subheader("\U0001faaa Credenciales de varias personas")
        st.caption("Genera varias credenciales a la vez y desc\u00e1rgalas en ZIP o en PDF listo para imprimir.")
        f_zip = "ZIP con im\u00e1genes PNG"
        f_zip_jpg = "ZIP con im\u00e1genes JPG (calidad 90)"
        f_pdf = "PDF (una credencial por p\u00e1gina)"
        f_a4 = "PDF A4 para imprimir (8 por hoja)"
        f_pdf_ind = "ZIP con un PDF por persona (para repartir)"
        M_FALTAN = "Generar las que a\u00fan no tienen credencial"
        M_DESCARGAR = "Volver a descargar las ya generadas"
        if not APP_PUBLIC_URL:
            st.warning("Configura APP_PUBLIC_URL en Secrets para que los QR abran la verificaci\u00f3n.")
        else:
            try:
                bases = cargar_bases()
                todos = cargar_integrantes()
                if not bases or not todos:
                    st.info("Primero registra bases e integrantes.")
                else:
                    mapa_bases = {b["id"]: b for b in bases}
                    dni_bases = {}
                    for f in todos:
                        d = str(f.get("dni", "")).strip()
                        b = mapa_bases.get(f.get("base_id"))
                        if d and b:
                            dni_bases.setdefault(d, []).append(b)
                    opciones = {"Todas las bases": None}
                    for b in bases:
                        opciones[f'{b["nombre_base"]} \u2014 {b.get("provincia") or ""}/{b.get("distrito") or ""} (ID {b["id"]})'] = b["id"]
                    sel = st.selectbox("Base", list(opciones.keys()), key="lote_base")
                    modo = st.radio("\u00bfQu\u00e9 quieres hacer?", [M_FALTAN, M_DESCARGAR], key="lote_modo")
                    id_base = opciones[sel]
                    if id_base is not None:
                        panel_contacto("Secretario(a) general de esta base",
                                       [f for f in todos if f.get("base_id") == id_base
                                        and es_secretario_general(f.get("cargo"))])
                    else:
                        with st.expander("Secretarios generales por base"):
                            filas_sg = []
                            for b in bases:
                                sgs = [f for f in todos if f.get("base_id") == b["id"]
                                       and es_secretario_general(f.get("cargo"))]
                                filas_sg.append({"Base": b["nombre_base"],
                                                 "Secretario(a) general": ", ".join(nombre_completo(f) for f in sgs) or "Sin registrar",
                                                 "Celular": ", ".join(f"+{celular_whatsapp(f.get('celular'))}" for f in sgs)})
                            st.dataframe(pd.DataFrame(filas_sg), use_container_width=True, hide_index=True)
                    unicos = {}
                    for f in todos:
                        d = str(f.get("dni", "")).strip()
                        if d and d not in unicos and (id_base is None or f["base_id"] == id_base):
                            unicos[d] = f
                    personas = sorted(unicos.values(), key=lambda x: (str(x.get("apellidos", "")).lower(),
                                                                       str(x.get("nombres", "")).lower()))
                    estados_cred = mapa_estados_credenciales()
                    estados, filas_cred = {}, {}
                    for p in personas:
                        d = str(p["dni"]).strip()
                        fila_c = estados_cred.get(clave_persona(d)) or estados_cred.get(clave_persona_legacy(d))
                        if fila_c:
                            filas_cred[d] = fila_c
                        estados[d] = fila_c["estado"] if fila_c else "sin credencial"
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Personas", len(personas))
                    m2.metric("Sin credencial", sum(1 for v in estados.values() if v == "sin credencial"))
                    m3.metric("Vigentes", sum(1 for v in estados.values() if v == "vigente"))
                    m4.metric("Revocadas", sum(1 for v in estados.values() if v == "revocada"))
                    if modo == M_FALTAN:
                        cola = [p for p in personas if estados[str(p["dni"]).strip()] == "sin credencial"]
                    else:
                        cola = [p for p in personas if estados[str(p["dni"]).strip()] == "vigente"]
                    if not cola:
                        st.info("No hay personas para esta opci\u00f3n con este filtro.")
                    else:
                        et_personas = {f'{nombre_completo(p)} (DNI {p["dni"]})': p for p in cola}
                        elegidas = st.multiselect(
                            "Elegir personas (opcional; si no eliges ninguna, se usan todas las de la lista)",
                            list(et_personas.keys()), key=f"lote_personas_{id_base}_{modo}")
                        if elegidas:
                            cola = [et_personas[e] for e in elegidas if e in et_personas] or cola
                        tam = st.selectbox("Credenciales por tanda", [25, 50, 100], index=1, key="lote_tam")
                        n_tandas = -(-len(cola) // tam)
                        if modo == M_FALTAN or n_tandas == 1:
                            tanda = 1
                        else:
                            tanda = st.number_input("Tanda", min_value=1, max_value=n_tandas,
                                                    value=1, step=1, key="lote_tanda")
                        lote = cola[(tanda - 1) * tam: tanda * tam]
                        extra = f", tanda {tanda} de {n_tandas}" if (modo != M_FALTAN and n_tandas > 1) else ""
                        st.write(f"Se preparar\u00e1n **{len(lote)}** credenciales ({len(cola)} en total{extra}).")
                        formatos = st.multiselect("Formatos de descarga", [f_pdf_ind, f_zip, f_zip_jpg, f_pdf, f_a4],
                                                  default=[f_pdf_ind], key="lote_formatos")
                        etiqueta = "Generar" if modo == M_FALTAN else "Descargar"
                        plantilla = plantilla_activa()
                        st.caption(f'Plantilla: {plantilla["nombre"]}')
                        if st.button(f"{etiqueta} {len(lote)} credenciales", type="primary",
                                     disabled=not formatos, key="lote_generar"):
                            barra = st.progress(0.0, text="Preparando\u2026")
 
                            def avance(i, total):
                                barra.progress(i / total, text=f"Generando credencial {i} de {total}\u2026")
 
                            existentes = ({str(p["dni"]).strip(): filas_cred[str(p["dni"]).strip()] for p in lote}
                                          if modo == M_DESCARGAR else None)
                            resultados, errores = generar_lote(lote, plantilla, dni_bases, avance, existentes)
                            if resultados:
                                if modo == M_FALTAN:
                                    barra.progress(1.0, text="Guardando en la base de datos\u2026")
                                    guardar_credenciales_lote(resultados, plantilla.get("id"))
                                archivos = {"sello": datetime.now().strftime("%Y%m%d_%H%M"),
                                            "n": len(resultados), "descarga": modo == M_DESCARGAR,
                                            "errores": [nombre_completo(p) for p in errores]}
                                archivos["contactos"] = contactos_del_lote(resultados, mapa_bases, todos)
                                if f_zip in formatos:
                                    archivos["zip"] = zip_credenciales(resultados)
                                if f_zip_jpg in formatos:
                                    archivos["zip_jpg"] = zip_credenciales(resultados, jpg=True, calidad_jpg=90)
                                try:
                                    if f_pdf_ind in formatos:
                                        archivos["pdfs_ind"] = zip_pdfs_individuales(
                                            resultados, {k: v["nombre_base"] for k, v in mapa_bases.items()},
                                            {c["base_id"]: c for c in archivos["contactos"]})
                                    if f_pdf in formatos:
                                        archivos["pdf"] = pdf_credenciales(resultados)
                                    if f_a4 in formatos:
                                        archivos["a4"] = pdf_credenciales(resultados, hoja_a4=True)
                                except ImportError:
                                    archivos["sin_pdf"] = True
                                st.session_state["lote_archivos"] = archivos
                            else:
                                st.session_state.pop("lote_archivos", None)
                                st.error("No se pudo generar ninguna credencial.")
                            barra.empty()
                    archivos = st.session_state.get("lote_archivos")
                    if archivos:
                        if archivos.get("descarga"):
                            st.success(f'{archivos["n"]} credenciales listas para descargar (mismos QR de siempre).')
                        else:
                            st.success(f'{archivos["n"]} credenciales generadas y registradas.')
                        if archivos["errores"]:
                            st.warning("No se pudieron preparar: " + ", ".join(archivos["errores"]))
                            if archivos.get("descarga"):
                                st.caption("Esas credenciales se emitieron con una versi\u00f3n anterior. Elim\u00ednalas desde "
                                           "\u00abCredenciales generadas\u00bb y gen\u00e9ralas de nuevo una sola vez.")
                        st.caption("Si pierdes los archivos, puedes volver a descargarlas con la opci\u00f3n "
                                   "\u00abVolver a descargar las ya generadas\u00bb.")
                        if archivos.get("liberado"):
                            st.info("Descarga iniciada y archivos liberados de la memoria. Si no se descarg\u00f3, usa "
                                    "\u00abVolver a descargar las ya generadas\u00bb: saldr\u00e1n los mismos carnets con el mismo QR.")
                        else:
                            st.caption("Al pulsar un bot\u00f3n de descarga, los archivos se borran de la memoria del servidor.")
                        d0, d1, d2, d3 = st.columns(4)
                        if archivos.get("pdfs_ind"):
                            d0.download_button("Descargar ZIP de PDFs (uno por persona)", archivos["pdfs_ind"],
                                               f'carnets_pdf_{archivos["sello"]}.zip', "application/zip",
                                               key="dl_lote_pdfs_ind", on_click=_liberar_lote)
                        if archivos.get("zip"):
                            d1.download_button("Descargar ZIP (PNG)", archivos["zip"],
                                               f'carnets_{archivos["sello"]}.zip', "application/zip",
                                               key="dl_lote_zip", on_click=_liberar_lote)
                        if archivos.get("zip_jpg"):
                            d1.download_button("Descargar ZIP (JPG 90)", archivos["zip_jpg"],
                                               f'carnets_jpg_{archivos["sello"]}.zip', "application/zip",
                                               key="dl_lote_zip_jpg", on_click=_liberar_lote)
                        if archivos.get("pdf"):
                            d2.download_button("Descargar PDF", archivos["pdf"],
                                               f'carnets_{archivos["sello"]}.pdf', "application/pdf",
                                               key="dl_lote_pdf", on_click=_liberar_lote)
                        if archivos.get("a4"):
                            d3.download_button("Descargar PDF A4 (imprimir)", archivos["a4"],
                                               f'carnets_A4_{archivos["sello"]}.pdf', "application/pdf",
                                               key="dl_lote_a4", on_click=_liberar_lote)
                        if archivos.get("sin_pdf"):
                            st.caption("Los PDF requieren instalar reportlab (agr\u00e9galo a requirements.txt).")
                        if archivos.get("contactos"):
                            mostrar_contactos_lote(archivos["contactos"])
                            st.download_button("Descargar contactos de este lote (Excel)",
                                               excel_bytes(dataframe_contactos_lote(archivos["contactos"]), "Contactos",
                                                           titulo="Secretarios generales del lote"),
                                               f'contactos_lote_{archivos["sello"]}.xlsx', MIME_XLSX, key="dl_lote_contactos")
            except Exception as e:
                error_supabase("No se pudo completar la generaci\u00f3n de varias credenciales.", e)
 
    if panel == "Credenciales" and sub == "Actualizar carnets":
        st.subheader("\U0001f504 Carnets por actualizar")
        st.caption("Aquí ves a quién hay que actualizarle el carnet porque cambió su foto o sus datos (nombres, apellidos, DNI, "
                   "cargo o nombre de la base). El carnet se arma con los datos actuales cada vez que se descarga, con el mismo QR de siempre.")
        if not carnet_fotos_disponible():
            st.info("Para usar esta sección, ejecuta una vez este SQL en Supabase (SQL Editor) y vuelve a abrir esta pantalla.")
            st.code(SQL_CARNET_FOTOS + "\n" + SQL_CARNET_DATOS, language="sql")
        else:
            datos_ok_af = carnet_datos_disponible()
            if not datos_ok_af:
                st.info("Por ahora solo avisa cuando cambia la foto. Para que también avise cuando cambien nombres, apellidos, DNI, "
                        "cargo o base, ejecuta este SQL una vez en Supabase:")
                st.code(SQL_CARNET_DATOS, language="sql")
            try:
                msg_af = st.session_state.pop("msg_act_foto", None)
                if msg_af:
                    st.success(msg_af)
                mapa_b = {b["id"]: b for b in cargar_bases()}
                gente = traer_todo(lambda: supabase.table("integrantes_base")
                                   .select("id,base_id,nombres,apellidos,dni,celular,cargo,foto_url,foto_estado,foto_fecha")
                                   .order("apellidos").order("id"))
                creds_af = traer_todo(lambda: supabase.table("credenciales")
                                      .select("id,integrante_id,persona_key,estado,token_hash,descargas,ultima_descarga,foto_url_en_carnet"
                                              + (",datos_en_carnet" if datos_ok_af else ""))
                                      .order("id"))
                por_clave_af = {c["persona_key"]: c for c in creds_af}
                por_id_af = {str(p_["id"]): p_ for p_ in gente}
                bases_dni_af = {}
                for p_ in gente:
                    b_ = mapa_b.get(p_.get("base_id"))
                    if b_:
                        bases_dni_af.setdefault(str(p_.get("dni", "")).strip(), []).append(b_)
                filas_af = []
                for p_ in gente:
                    d = str(p_.get("dni", "")).strip()
                    c = por_clave_af.get(clave_persona(d)) or por_clave_af.get(clave_persona_legacy(d))
                    n_desc = int((c or {}).get("descargas") or 0)
                    # El carnet se arma con los datos y la foto del registro con el que se emitió la credencial.
                    fila_cred_af = por_id_af.get(str((c or {}).get("integrante_id"))) or p_
                    cambios_af = []
                    if not c:
                        situacion = "Sin carnet"
                    elif c.get("estado") != "vigente":
                        situacion = "Carnet revocado"
                    elif fila_cred_af is not p_:
                        situacion = "Ver el otro registro"
                    elif n_desc == 0:
                        situacion = "Pendiente de descarga"
                    else:
                        if p_.get("foto_url") and (c.get("foto_url_en_carnet") or "") != p_["foto_url"]:
                            cambios_af.append("foto")
                        if (datos_ok_af and c.get("datos_en_carnet")
                                and c["datos_en_carnet"] != huella_datos_carnet(p_, bases_dni_af.get(d, []))):
                            cambios_af.append("datos")
                        situacion = "Actualizar" if cambios_af else "Al día"
                    fecha_f = ""
                    if p_.get("foto_fecha"):
                        try:
                            from datetime import timedelta
                            dt_f = datetime.fromisoformat(str(p_["foto_fecha"]).replace("Z", "+00:00"))
                            fecha_f = dt_f.astimezone(timezone(timedelta(hours=-5))).strftime("%d/%m/%Y %H:%M")
                        except Exception:
                            fecha_f = str(p_["foto_fecha"])[:16]
                    filas_af.append({
                        "_dni": d, "_cred": c, "_p": p_, "_ord": str(p_.get("foto_fecha") or ""),
                        "Foto": p_.get("foto_url") or None,
                        "Apellidos": p_.get("apellidos", ""), "Nombres": p_.get("nombres", ""), "DNI": d,
                        "Base": mapa_b.get(p_.get("base_id"), {}).get("nombre_base", ""),
                        "Foto subida": fecha_f or "—",
                        "Revisión de foto": (p_.get("foto_estado") or "pendiente").capitalize(),
                        "Situación del carnet": situacion,
                        "Qué cambió": " y ".join(cambios_af).capitalize(),
                        "Descargas": f"{n_desc} de {MAX_DESCARGAS}" if c else "",
                    })
                total_gente = len(gente)
                n_con = sum(1 for f in filas_af if f["Foto"])
                n_act = sum(1 for f in filas_af if f["Situación del carnet"] == "Actualizar")
                n_ok = sum(1 for f in filas_af if f["Situación del carnet"] == "Al día")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Con foto", n_con)
                m2.metric("Sin foto", total_gente - n_con)
                m3.metric("Carnet por actualizar", n_act)
                m4.metric("Carnet al día", n_ok)
                # ---- DNI repetidos en varias bases (se calcula con los datos ya cargados) ----
                por_dni_af = {}
                for p_ in gente:
                    d_ = str(p_.get("dni", "")).strip()
                    if d_:
                        por_dni_af.setdefault(d_, []).append(p_)
                repetidos_af = {d_: v for d_, v in por_dni_af.items() if len(v) > 1}
                st.caption(f"{total_gente} registros = {len(por_dni_af)} personas distintas (por DNI). "
                           "Las cifras de arriba cuentan registros: quien está en dos bases cuenta dos veces.")
                with st.expander(f"DNI repetidos en varias bases ({len(repetidos_af)})"):
                    if not repetidos_af:
                        st.success("No hay DNI repetidos entre bases.")
                    else:
                        st.caption("Una persona en dos bases tiene dos registros, pero un solo carnet. El carnet usa la foto del "
                                   "registro con el que se emitió. Si ese registro no tiene foto y el otro sí, saldrá sin foto.")
                        filas_rep = []
                        for d_, regs_ in repetidos_af.items():
                            c_ = por_clave_af.get(clave_persona(d_)) or por_clave_af.get(clave_persona_legacy(d_))
                            fila_c = next((r for r in regs_ if str(r.get("id")) == str((c_ or {}).get("integrante_id"))), None)
                            con_foto = [r for r in regs_ if r.get("foto_url")]
                            nombres_rep = {" ".join(f"{r.get('apellidos', '')} {r.get('nombres', '')}".upper().split()) for r in regs_}
                            if not c_:
                                sit_rep = "Aún sin carnet"
                            elif fila_c is not None and not fila_c.get("foto_url") and con_foto:
                                sit_rep = "⚠ Saldría sin foto"
                            elif not con_foto:
                                sit_rep = "Sin foto en ninguno"
                            else:
                                sit_rep = "Bien"
                            aviso_rep = "Nombres distintos: revisar el DNI" if len(nombres_rep) > 1 else ""
                            filas_rep.append({
                                "DNI": d_,
                                "Nombre": " / ".join(sorted(nombres_rep)),
                                "Bases": ", ".join(mapa_b.get(r.get("base_id"), {}).get("nombre_base", "?") for r in regs_),
                                "Con foto": f"{len(con_foto)} de {len(regs_)}",
                                "Base del carnet": mapa_b.get((fila_c or {}).get("base_id"), {}).get("nombre_base", "—"),
                                "Situación": sit_rep, "Aviso": aviso_rep,
                            })
                        filas_rep.sort(key=lambda f: (f["Situación"] != "⚠ Saldría sin foto", not f["Aviso"], f["DNI"]))
                        df_rep = pd.DataFrame(filas_rep)
                        st.dataframe(df_rep, use_container_width=True, hide_index=True)
                        st.download_button("Descargar DNI repetidos (Excel)",
                                           excel_bytes(df_rep, "DNI repetidos", titulo="DNI repetidos en varias bases"),
                                           "dni_repetidos.xlsx", MIME_XLSX, key="dl_dni_repetidos")
                if not filas_af:
                    st.info("Todavía no hay integrantes registrados.")
                else:
                    f1, f2 = st.columns(2)
                    base_af = f1.selectbox("Base", ["Todas"] + sorted({f["Base"] for f in filas_af}), key="af_base")
                    sit_af = f2.selectbox("Situación del carnet",
                                          ["Todas", "Actualizar", "Pendiente de descarga", "Al día", "Sin carnet", "Carnet revocado", "Ver el otro registro"],
                                          key="af_sit")
                    busca_af = st.text_input("Buscar por nombre o DNI", key="af_buscar").strip().lower()
                    vistas_af = [f for f in filas_af
                                 if (base_af == "Todas" or f["Base"] == base_af)
                                 and (sit_af == "Todas" or f["Situación del carnet"] == sit_af)
                                 and (not busca_af or busca_af in f"{f['Apellidos']} {f['Nombres']} {f['DNI']}".lower())]
                    # Primero los que hay que actualizar; luego las fotos subidas más recientemente.
                    vistas_af.sort(key=lambda f: f["_ord"], reverse=True)
                    vistas_af.sort(key=lambda f: f["Situación del carnet"] != "Actualizar")
                    cols_af = ["Foto", "Apellidos", "Nombres", "DNI", "Base", "Foto subida",
                               "Revisión de foto", "Situación del carnet", "Qué cambió", "Descargas"]
                    st.write(f"**{len(vistas_af)}** persona(s)")
                    if vistas_af:
                        df_af = pd.DataFrame(vistas_af)[cols_af]
                        st.dataframe(df_af.head(300), use_container_width=True, hide_index=True,
                                     column_config={"Foto": st.column_config.ImageColumn("Foto", width="small")})
                        if len(vistas_af) > 300:
                            st.caption("Se muestran las primeras 300. Usa los filtros para ver las demás.")
                        st.download_button("Descargar esta lista (Excel)",
                                           excel_bytes(df_af.drop(columns=["Foto"]), "Fotos y carnets",
                                                       titulo="Fotos subidas y estado del carnet"),
                                           "fotos_y_carnets.xlsx", MIME_XLSX, key="dl_fotos_carnets")
                    st.caption("«Actualizar»: ya descargó su carnet y desde entonces cambió su foto o sus datos (la columna «Qué cambió» lo dice). "
                               "«Pendiente de descarga»: aún no lo baja, así que saldrá con lo último sin hacer nada más. "
                               "«Sin carnet»: saldrá con lo último cuando generes su carnet. "
                               "Los cambios de datos solo se detectan en carnets descargados después de activar esta función.")

                    # ---- Habilitar de nuevo a quienes necesitan el carnet actualizado ----
                    por_actualizar = [f for f in vistas_af if f["Situación del carnet"] == "Actualizar"]
                    st.divider()
                    st.markdown("**Habilitar para que descarguen su carnet actualizado**")
                    if not por_actualizar:
                        st.info("No hay carnets por actualizar con este filtro.")
                    else:
                        et_act = {f'{f["Apellidos"]}, {f["Nombres"]} · DNI {f["DNI"]}': f for f in por_actualizar[:300]}
                        n_sel = st.session_state.get("af_sel_n", 0)
                        todos_act = st.checkbox(f"Seleccionar todos los que se muestran como «Actualizar» ({len(et_act)})",
                                                key=f"af_todos_{n_sel}")
                        elegidos_af = st.multiselect("Personas", list(et_act.keys()),
                                                     default=list(et_act.keys()) if todos_act else [],
                                                     key=f"af_multi_{n_sel}_{todos_act}")
                        st.caption("Al habilitar, se reinician sus descargas y se desbloquea su enlace. "
                                   "Después envíales el mensaje de WhatsApp de abajo.")
                        if st.button(f"Habilitar a {len(elegidos_af)} persona(s)", type="primary",
                                     disabled=not elegidos_af, key=f"af_hab_{n_sel}"):
                            ids_h = [et_act[e]["_cred"]["id"] for e in elegidos_af]
                            for k in range(0, len(ids_h), 100):
                                supabase.table("credenciales").update({"descargas": 0, "fallos_enlace": 0}) \
                                    .in_("id", ids_h[k:k + 100]).execute()
                            st.session_state["af_sel_n"] = n_sel + 1
                            st.session_state["msg_act_foto"] = (f"{len(ids_h)} persona(s) habilitadas. "
                                                                "Ya pueden descargar su carnet con la foto nueva.")
                            st.rerun()

                    # ---- Mensajes de WhatsApp ----
                    listos = [f for f in vistas_af
                              if f["Situación del carnet"] in ("Actualizar", "Pendiente de descarga")
                              and f["_cred"] and token_reproducible(f["_dni"], f["_cred"])]
                    with st.expander(f"Enviar aviso por WhatsApp ({len(listos)})"):
                        if not APP_PUBLIC_URL:
                            st.warning("Falta APP_PUBLIC_URL en Secrets: sin ella no se pueden crear los enlaces.")
                        elif not listos:
                            st.info("No hay personas con enlace disponible en este filtro.")
                        else:
                            st.caption("Habilita primero a quienes figuran como «Actualizar»; si no, su enlace puede decir que ya se entregó.")
                            filas_wa = []
                            for f in listos[:200]:
                                enlace_p = enlace_descarga(f["_dni"], f["_cred"]["id"])
                                texto_wa = (mensaje_carnet_actualizado_whatsapp(f["Nombres"], enlace_p)
                                            if f["_cred"].get("ultima_descarga")
                                            else mensaje_carnet_whatsapp(f["_p"], enlace_p))
                                url_wa = enlace_whatsapp(f["_p"].get("celular"), texto_wa)
                                etiqueta = f'{_html.escape(str(f["Apellidos"]))}, {_html.escape(str(f["Nombres"]))}'
                                st.markdown(f"{etiqueta} · " + (f"[Enviar por WhatsApp]({url_wa})" if url_wa else "sin celular válido"))
                                filas_wa.append({"Apellidos": f["Apellidos"], "Nombres": f["Nombres"], "DNI": f["DNI"],
                                                 "Base": f["Base"], "Celular": f["_p"].get("celular", ""),
                                                 "Situación del carnet": f["Situación del carnet"],
                                                 "Link personal": enlace_p, "WhatsApp": url_wa})
                            if len(listos) > 200:
                                st.caption("Se muestran las primeras 200. Usa los filtros para ver las demás.")
                            st.download_button("Descargar lista con enlaces (Excel)",
                                               excel_bytes(pd.DataFrame(filas_wa), "Enlaces", titulo="Aviso de carnet actualizado"),
                                               "avisos_carnet_actualizado.xlsx", MIME_XLSX, key="dl_avisos_carnet")
                            st.caption("Trata este Excel como confidencial.")
            except Exception as e:
                error_supabase("No se pudo cargar la sección de fotos y carnets.", e)

    if panel == "Credenciales" and sub == "Entregas":
        st.subheader("\U0001f4e6 Entrega de carnets")
        st.caption("Se llena sola: cuando alguien descarga su carnet queda como \u00abEntregado\u00bb, con fecha y hora.")
        try:
            msg_ent = st.session_state.pop("msg_entregas", None)
            if msg_ent:
                st.success(msg_ent)
            filas_e = registro_entregas()
            if not filas_e:
                st.info("A\u00fan no hay integrantes registrados.")
            else:
                df_e = pd.DataFrame(filas_e)
                f1, f2 = st.columns(2)
                base_e = f1.selectbox("Base", ["Todas"] + sorted(df_e["Base"].unique()), key="ent_base")
                est_e = f2.selectbox("Estado", ["Todos", "Entregado", "Pendiente", "Bloqueado", "Sin carnet", "Revocado"], key="ent_estado")
                df_b = df_e if base_e == "Todas" else df_e[df_e["Base"] == base_e]
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Personas", len(df_b))
                m2.metric("Entregados", int((df_b["Estado"] == "Entregado").sum()))
                m3.metric("Pendientes", int((df_b["Estado"] == "Pendiente").sum()))
                m4.metric("Sin carnet", int((df_b["Estado"] == "Sin carnet").sum()))
                res = (df_b.assign(E=df_b["Estado"].eq("Entregado"), P=df_b["Estado"].eq("Pendiente"),
                                   S=df_b["Estado"].eq("Sin carnet"))
                       .groupby("Base").agg(Total=("DNI", "size"), Entregados=("E", "sum"),
                                            Pendientes=("P", "sum"), **{"Sin carnet": ("S", "sum")}).reset_index())
                res["% entregado"] = (res["Entregados"] * 100 / res["Total"]).round(0).astype(int).astype(str) + "%"
                st.markdown("**Resumen por base**")
                st.dataframe(res, use_container_width=True, hide_index=True)
                vista_e = df_b if est_e == "Todos" else df_b[df_b["Estado"] == est_e]
                vista_vis = vista_e.drop(columns=["_cred"], errors="ignore")
                st.markdown(f"**Detalle** \u00b7 {len(vista_e)} persona(s)")
                st.dataframe(vista_vis, use_container_width=True, hide_index=True)
                st.download_button("Descargar este registro (Excel)",
                                   excel_bytes(vista_vis, "Entregas", titulo="Registro de entrega de carnets"),
                                   "registro_entregas.xlsx", MIME_XLSX, key="dl_entregas")

                # ---- Habilitar de una vez a quienes tienen el enlace bloqueado (respeta el filtro de Base) ----
                bloq_e = df_b[(df_b["Estado"] == "Bloqueado") & df_b["_cred"].notna()]
                st.divider()
                st.markdown("**Enlaces bloqueados**")
                if bloq_e.empty:
                    st.caption("No hay enlaces bloqueados" + ("" if base_e == "Todas" else f" en {base_e}") + ".")
                else:
                    st.caption(f"{len(bloq_e)} persona(s) con el enlace bloqueado por DNI incorrecto"
                               + ("" if base_e == "Todas" else f" en {base_e}") + ". "
                               "Al habilitar se borran sus intentos fallidos y podr\u00e1n escribir su DNI de nuevo con el mismo enlace.")
                    with st.expander("Ver qui\u00e9nes son"):
                        st.dataframe(bloq_e[["Base", "Apellidos", "Nombres", "DNI"]], use_container_width=True, hide_index=True)
                    if st.button(f"Habilitar a las {len(bloq_e)} persona(s) bloqueadas", type="primary", key="ent_hab_bloq"):
                        # pandas vuelve decimales los ids si hay filas sin carnet (12 -> 12.0): se devuelven a entero
                        ids_b = [int(x) if isinstance(x, float) else x for x in bloq_e["_cred"].tolist()]
                        for k in range(0, len(ids_b), 100):
                            supabase.table("credenciales").update({"descargas": 0, "fallos_enlace": 0}) \
                                .in_("id", ids_b[k:k + 100]).execute()
                        st.session_state["msg_entregas"] = (f"{len(ids_b)} persona(s) habilitadas. "
                                                            "Ya pueden escribir su DNI de nuevo con el mismo enlace.")
                        st.rerun()
        except Exception as e:
            error_supabase("No se pudo cargar el registro de entregas.", e)

    if panel == "Credenciales" and sub == "Generadas":
        st.subheader("\U0001f4cb Credenciales generadas")
        st.caption("Todas las credenciales emitidas. Marca las que quieras eliminar; las que no marques se conservan.")
        try:
            msg_cred = st.session_state.pop("mostrar_msg_cred", None)
            if msg_cred:
                st.success(msg_cred)
            creds = traer_todo(lambda: supabase.table("credenciales")
                               .select("id,integrante_id,estado,emitida_en,token_hash,descargas,fallos_enlace,habilitaciones")
                               .order("emitida_en", desc=True).order("id"))
            if not creds:
                st.info("A\u00fan no hay credenciales generadas.")
            else:
                integrantes_all = cargar_integrantes()
                nombres_base = {b["id"]: b["nombre_base"] for b in cargar_bases()}
                mapa_i = {i["id"]: i for i in integrantes_all}
                bases_de_dni = {}
                for i in integrantes_all:
                    d = str(i.get("dni", "")).strip()
                    nb = nombres_base.get(i["base_id"])
                    if d and nb and nb not in bases_de_dni.setdefault(d, []):
                        bases_de_dni[d].append(nb)
                filas = []
                for c in creds:
                    i = mapa_i.get(c["integrante_id"])
                    d = str(i.get("dni", "")).strip() if i else ""
                    filas.append({
                        "ID": c["id"],
                        "Integrante": nombre_completo(i) if i else "(integrante eliminado)",
                        "DNI": d,
                        "Base": ", ".join(bases_de_dni.get(d, [])),
                        "Estado": c.get("estado", ""),
                        "Descargas": int(c.get("descargas") or 0),
                        "Habilitaciones": int(c.get("habilitaciones") or 0),
                        "Enlace": "Bloqueado" if int(c.get("fallos_enlace") or 0) >= MAX_FALLOS_ENLACE else "",
                        "Emitida": str(c.get("emitida_en", ""))[:16].replace("T", " "),
                    })
                f1, f2 = st.columns(2)
                buscar = f1.text_input("Buscar por nombre o DNI", key="lote_cred_buscar").strip().lower()
                base_f = f2.selectbox("Base", ["Todas"] + sorted(set(nombres_base.values())),
                                      key="lote_cred_base")
                vistas = [f for f in filas
                          if (not buscar or buscar in f["Integrante"].lower() or buscar in f["DNI"])
                          and (base_f == "Todas" or base_f in bases_de_dni.get(f["DNI"], []))]
                st.write(f"**{len(vistas)}** de {len(filas)} credenciales \u00b7 "
                         f"vigentes: {sum(1 for f in filas if f['Estado'] == 'vigente')}")
                if not vistas:
                    st.info("No hay credenciales con ese filtro.")
                else:
                    limite = 300
                    if len(vistas) > limite:
                        st.caption(f"Se muestran las primeras {limite}. Usa el buscador o el filtro de base para ver las dem\u00e1s.")
                    mostradas = vistas[:limite]
                    n = st.session_state.get("lote_borrado_n", 0)
                    todas = st.checkbox("Marcar todas las que se muestran", key=f"lote_marcar_{n}")
                    df = pd.DataFrame(mostradas)
                    df.insert(0, "Eliminar", todas)
                    editado = st.data_editor(
                        df, hide_index=True, use_container_width=True,
                        disabled=[c for c in df.columns if c != "Eliminar"],
                        column_config={"Eliminar": st.column_config.CheckboxColumn("Eliminar"), "ID": None},
                        key=f"lote_editor_{n}_{todas}_{abs(hash((buscar, base_f)))}")
                    marcadas = editado.loc[editado["Eliminar"], "ID"].tolist()
                    st.write(f"Marcadas para eliminar: **{len(marcadas)}** \u00b7 las dem\u00e1s se conservan.")
                    ok = st.checkbox("Confirmo que quiero eliminar las credenciales marcadas. Sus QR dejar\u00e1n de funcionar.",
                                     key=f"lote_confirma_borrado_{n}")
                    if st.button("Eliminar credenciales marcadas", type="primary",
                                 disabled=not (marcadas and ok), key=f"lote_btn_borrar_{n}"):
                        for k in range(0, len(marcadas), 100):
                            supabase.table("credenciales").delete().in_("id", marcadas[k:k + 100]).execute()
                        st.session_state["lote_borrado_n"] = n + 1
                        st.session_state["mostrar_msg_cred"] = f"{len(marcadas)} credenciales eliminadas."
                        st.rerun()
                    # ---- Enviar el carnet por WhatsApp (link personal o link general; ambos piden DNI) ----
                    mapa_c = {c["id"]: c for c in creds}
                    envios = []
                    for f_ in vistas:
                        c_ = mapa_c.get(f_["ID"])
                        i_ = mapa_i.get(c_["integrante_id"]) if c_ else None
                        if not (c_ and i_ and c_.get("estado") == "vigente" and f_["DNI"]):
                            continue
                        if not token_reproducible(f_["DNI"], c_):
                            continue
                        enlace_d = enlace_descarga(f_["DNI"], c_["id"])
                        if not enlace_d:
                            continue
                        enlace_g = f"{APP_PUBLIC_URL}/?carnet=1"
                        envios.append({"fila": f_, "integrante": i_, "enlace": enlace_d, "enlace_g": enlace_g,
                                       "wa": enlace_whatsapp(i_.get("celular"), mensaje_carnet_whatsapp(i_, enlace_d)),
                                       "wa_g": enlace_whatsapp(i_.get("celular"), mensaje_carnet_whatsapp(i_, enlace_g))})
                    with st.expander("Enviar carnet por WhatsApp (mensaje con link)"):
                        if not APP_PUBLIC_URL:
                            st.warning("Falta APP_PUBLIC_URL en Secrets: sin ella no se pueden crear los links.")
                        elif not envios:
                            st.info("No hay credenciales vigentes con link disponible en esta lista.")
                        else:
                            st.caption(f"En ambos casos la persona debe escribir su DNI para ver el carnet y solo puede "
                                       f"descargarlo {MAX_DESCARGAS} vez(veces); despu\u00e9s queda como \u00abentregado\u00bb.")
                            tipo = st.radio("\u00bfQu\u00e9 link enviar?",
                                            ["Link personal (m\u00e1s seguro: solo sirve para esa persona)",
                                             "Link general (el mismo para todos)"], key="lote_wa_tipo")
                            personal = tipo.startswith("Link personal")
                            et_env = {f'{e["fila"]["Integrante"]} \u00b7 DNI {e["fila"]["DNI"]}': e for e in envios[:300]}
                            sel_env = st.selectbox("Persona", list(et_env.keys()), key="lote_wa_persona")
                            e_sel = et_env[sel_env]
                            url_wa = e_sel["wa"] if personal else e_sel["wa_g"]
                            if url_wa:
                                st.markdown(f"[\U0001f4ac Abrir WhatsApp con el mensaje]({url_wa})")
                            else:
                                st.warning("Esta persona no tiene un celular v\u00e1lido registrado.")
                            st.code(e_sel["enlace"] if personal else e_sel["enlace_g"], language=None)
                            usadas = e_sel["fila"].get("Descargas", 0)
                            st.caption(f"Descargas usadas por esta persona: {usadas} de {MAX_DESCARGAS}"
                                       + (" \u00b7 ENTREGADO" if usadas >= 1 else ""))
                            st.caption(f"Habilitaciones hechas por el responsable de base: {e_sel['fila'].get('Habilitaciones', 0)} de {MAX_HABILITACIONES_BASE}")
                            bloq = e_sel["fila"].get("Enlace") == "Bloqueado"
                            if bloq:
                                st.warning("\U0001f512 El link de esta persona est\u00e1 bloqueado por DNI incorrecto.")
                            if (usadas > 0 or bloq) and st.button("Habilitar de nuevo (reinicia descargas y desbloquea el link)",
                                                                  key=f"lote_wa_reset_{e_sel['fila']['ID']}"):
                                supabase.table("credenciales").update({"descargas": 0, "fallos_enlace": 0}).eq("id", e_sel["fila"]["ID"]).execute()
                                st.session_state["mostrar_msg_cred"] = "Esa persona ya puede intentar de nuevo."
                                st.rerun()
                            st.download_button(
                                "Descargar lista con links y enlaces de WhatsApp (Excel)",
                                excel_bytes(pd.DataFrame([{
                                    "Integrante": e["fila"]["Integrante"], "DNI": e["fila"]["DNI"], "Base": e["fila"]["Base"],
                                    "Celular": e["integrante"].get("celular", ""), "Descargas": e["fila"].get("Descargas", 0),
                                    "Link personal": e["enlace"], "WhatsApp (link personal)": e["wa"],
                                    "WhatsApp (link general)": e["wa_g"]} for e in envios]),
                                    "Links", titulo="Links de carnet"),
                                "links_carnet_whatsapp.xlsx", MIME_XLSX, key="dl_links_carnet")
                            st.caption("Trata este Excel como confidencial.")
                    st.download_button("Descargar esta lista (Excel)",
                                       excel_bytes(pd.DataFrame(vistas).drop(columns=["ID"]), "Credenciales",
                                                   titulo="Credenciales generadas"),
                                       "credenciales_generadas.xlsx", MIME_XLSX, key="dl_creds_xlsx")
        except Exception as e:
            error_supabase("No se pudo cargar la lista de credenciales.", e)
 
    if panel == "Plantillas":
        st.subheader("\U0001f3a8 Administrar plantillas")
        st.info("Puedes subir una imagen ya dise\u00f1ada o usar la plantilla predeterminada. La imagen se utiliza como fondo; el sistema a\u00f1ade los datos y el QR.")
        with st.form("form_plantilla", clear_on_submit=True):
            nombre_plantilla = st.text_input("Nombre de la plantilla")
            frontal = st.file_uploader("Imagen frontal (PNG o JPG)", type=["png", "jpg", "jpeg"])
            posterior = st.file_uploader("Imagen posterior (opcional)", type=["png", "jpg", "jpeg"])
            distribucion = st.selectbox("Distribuci\u00f3n de datos, foto y QR",
                                        list(DISENOS_VISIBLES), index=0,
                                        help="Para el carnet amarillo elige \u00abCarnet de afiliaci\u00f3n\u00bb. "
                                             "Despu\u00e9s podr\u00e1s revisarlo con vista previa.")
            activar_al_guardar = st.checkbox("Activar esta plantilla al guardar", value=True)
            guardar_plantilla_btn = st.form_submit_button("Guardar plantilla")
        if guardar_plantilla_btn:
            if not nombre_plantilla.strip() or frontal is None:
                st.warning("Escribe un nombre y selecciona la imagen frontal.")
            elif frontal.size > MAX_IMG_BYTES or (posterior is not None and posterior.size > MAX_IMG_BYTES):
                st.warning("Cada imagen debe pesar menos de 8 MB.")
            else:
                try:
                    im = Image.open(io.BytesIO(frontal.getvalue()))
                    if im.width < 400 or im.height < 250:
                        st.warning("La imagen es peque\u00f1a. Se recomienda al menos 1011 \u00d7 638 p\u00edxeles.")
                    guardar_plantilla(nombre_plantilla, frontal, posterior, activar_al_guardar,
                                      copy.deepcopy(DISENOS_PREDEFINIDOS.get(distribucion) or {"modo": "auto"}))
                    aviso = "Plantilla guardada correctamente."
                    if distribucion != DISENO_AUTO:
                        aviso += (" Revisa la vista previa de la distribuci\u00f3n: si tu dise\u00f1o es distinto al "
                                  "de Puno, los datos, la foto y el QR pueden no coincidir.")
                    st.session_state["mostrar_msg_plantilla"] = aviso
                    st.rerun()
                except Exception as e:
                    error_supabase("No se pudo guardar la plantilla. Revisa el bucket y la tabla de Supabase.", e)
        st.divider()
        try:
            mensaje_plantilla = st.session_state.pop("mostrar_msg_plantilla", None)
            if mensaje_plantilla:
                st.success(mensaje_plantilla)
            plantillas = listar_plantillas()
            if plantillas:
                for p in plantillas:
                    c1, c2, c3, c4 = st.columns([3, 1, 1, 1])
                    c1.write(f'**{p["nombre"]}**' + (" \u00b7 Activa" if p.get("activa") else ""))
                    if c2.button("Vista previa", key=f"prev_{p['id']}"):
                        st.image(url_plantilla(p["frontal_path"]), caption=p["nombre"])
                    if c3.button("Activar", key=f"act_{p['id']}", disabled=bool(p.get("activa"))):
                        activar_plantilla(p["id"])
                        st.success("Plantilla activada.")
                        st.rerun()
                    if c4.button("Eliminar", key=f"del_{p['id']}"):
                        st.session_state[f"mostrar_del_{p['id']}"] = True
                    if st.session_state.get(f"mostrar_del_{p['id']}"):
                        bloque_eliminar(p)
                    with st.expander(f'Distribuci\u00f3n de datos, foto y QR \u2014 {p["nombre"]}'):
                        editor_diseno(p)
            else:
                st.info("A\u00fan no hay plantillas guardadas. Se usar\u00e1 el dise\u00f1o predeterminado.")
        except Exception as e:
            error_supabase("No se pudieron cargar las plantillas.", e)

# ---------------------------------------------------------------------
# PANEL RESPONSABLE DE BASE
# ---------------------------------------------------------------------
if st.session_state.base_id is not None:
    base_id = st.session_state.base_id
    st.markdown(f'<div class="chip"><span class="dot"></span>{_html.escape(str(st.session_state.base_nombre))} \u00b7 {_html.escape(str(st.session_state.base_provincia))} / {_html.escape(str(st.session_state.base_distrito))}</div>', unsafe_allow_html=True)
    st.subheader("Integrantes de tu base")
    reg_cerrado_b, reg_excepcion_b = estado_registro_base(base_id)
    if reg_cerrado_b:
        st.warning("\U0001f512 El registro de integrantes está cerrado. Ya no se pueden agregar ni editar datos. "
                   "Si necesitas corregir algo, avisa al administrador. Puedes seguir enviando los enlaces de carnets y descargando tus listas.")
    elif reg_excepcion_b:
        st.success("\U0001f7e2 El administrador habilitó el registro para tu base. Puedes seguir agregando y editando integrantes "
                   "hasta que se te avise.")
    else:
        _cierre_b = cierre_programado()
        if _cierre_b:
            st.info(f"\u23f0 El registro de integrantes cierra el {texto_fecha_pe(_cierre_b)} (hora de Perú). "
                    "Después ya no se podrá agregar ni editar.")
    with st.expander("Agregar integrante", expanded=False):
        if reg_cerrado_b:
            st.info('🔒 El registro está cerrado. Ya no se pueden agregar ni editar integrantes.')
        else:
            with st.form("form_integrante", clear_on_submit=True):
                nombres = st.text_input("Nombres")
                apellidos = st.text_input("Apellidos")
                dni = st.text_input("DNI (8 d\u00edgitos)")
                celular = st.text_input("Celular (9 a 15 d\u00edgitos)")
                cargo_sel = st.selectbox("Cargo o condici\u00f3n", CARGOS)
                cargo_otro = st.text_input("Especifica el cargo") if cargo_sel == "Otro" else ""
                foto = st.file_uploader("Subir fotograf\u00eda tama\u00f1o carnet (opcional)", type=["jpg", "jpeg", "png"])
                consentimiento = st.checkbox("Confirmo que la persona fue informada y autoriz\u00f3 el registro de sus datos y fotograf\u00eda, "
                    "y que su nombre, cargo y fotograf\u00eda se mostrar\u00e1n al escanear su credencial.")
                guardar = st.form_submit_button("Guardar integrante")
            if guardar:
                cargo_final = cargo_otro.strip() if cargo_sel == "Otro" else cargo_sel
                if not nombres.strip() or not apellidos.strip():
                    st.warning("Completa nombres y apellidos.")
                elif not re.fullmatch(r"\d{8}", dni.strip()):
                    st.warning("El DNI debe tener 8 d\u00edgitos.")
                elif not re.fullmatch(r"\+?\d{9,15}", celular.strip()):
                    st.warning("Celular inv\u00e1lido.")
                elif cargo_sel == "Otro" and not cargo_final:
                    st.warning("Especifica el cargo.")
                elif not consentimiento:
                    st.warning("Confirma que existe autorizaci\u00f3n.")
                elif foto is not None and foto.size > MAX_IMG_BYTES:
                    st.warning("La fotograf\u00eda debe pesar menos de 8 MB.")
                else:
                    try:
                        duplicado = (supabase.table("integrantes_base").select("id")
                                     .eq("base_id", base_id).eq("dni", dni.strip()).limit(1).execute().data or [])
                        if duplicado:
                            st.error("Ese DNI ya est\u00e1 registrado en esta base.")
                        else:
                            url_foto = None
                            extra_foto = {}
                            if foto is not None:
                                # La imagen se revalida y se recomprime (sin metadatos/GPS),
                                # y el nombre del archivo ya no contiene el DNI.
                                datos_foto = procesar_foto(foto)
                                path = f"{base_id}/{uuid.uuid4().hex}.jpg"
                                url_foto = subir_archivo(BUCKET_FOTOS, path, datos_foto, "image/jpeg")
                                if foto_revision_disponible():
                                    extra_foto = {"foto_estado": "pendiente", "foto_aviso": aviso_de_rostro(datos_foto)}
                                if carnet_fotos_disponible():
                                    extra_foto["foto_fecha"] = datetime.now(timezone.utc).isoformat()
                            supabase.table("integrantes_base").insert({
                                "base_id": base_id, "nombres": nombres.strip(),
                                "apellidos": apellidos.strip(), "dni": dni.strip(),
                                "celular": celular.strip(), "cargo": cargo_final,
                                "foto_url": url_foto, **extra_foto
                            }).execute()
                            st.success("Integrante registrado.")
                            st.rerun()
                    except ValueError as ve:
                        st.warning(str(ve))
                    except Exception as e:
                        error_supabase("No se pudo guardar el integrante.", e)
    try:
        filas = cargar_integrantes(base_id)
        st.metric("Total de integrantes", len(filas))
        if filas:
            _estados = estado_fotos_base(base_id)
            _sin_foto = [f for f in filas if not f.get("foto_url")]
            _en_revision = [f for f in filas if f.get("foto_url") and _estados.get(f["id"], ("", None))[0] == "pendiente"]
            if _sin_foto:
                st.info(f"\U0001f4f7 {len(_sin_foto)} persona(s) a\u00fan necesitan su fotograf\u00eda tama\u00f1o carnet. "
                        "Puedes subirla cuando la tengas.")
                with st.expander("Ver qui\u00e9nes faltan"):
                    _lineas = []
                    for f in _sin_foto:
                        _est, _mot = _estados.get(f["id"], ("", None))
                        _lineas.append(f"<li>{_html.escape(nombre_completo(f))} \u2014 {_html.escape(_texto_foto_pendiente(_est, _mot))}</li>")
                    st.markdown('<ul style="margin:.3rem 0 0 1.2rem">' + "".join(_lineas) + '</ul>', unsafe_allow_html=True)
                    st.caption("Para subirla: abre \u00abEditar integrante\u00bb, elige a la persona y usa \u00abSubir fotograf\u00eda tama\u00f1o carnet\u00bb.")
            if _en_revision:
                st.info(f"{len(_en_revision)} fotografía(s) en revisión del administrador.")
            st.dataframe(dataframe_integrantes(filas), use_container_width=True, hide_index=True)
            botones_lista({"id": base_id, "nombre_base": st.session_state.base_nombre,
                           "provincia": st.session_state.base_provincia,
                           "distrito": st.session_state.base_distrito,
                           "direccion": st.session_state.get("base_direccion", "")}, filas, "mi_base")
            with st.expander("Entrega de carnets de tu base"):
                try:
                    reg_e = registro_entregas(base_id)
                    ent_n = sum(1 for r in reg_e if r["Estado"] == "Entregado")
                    st.write(f"**{ent_n}** de {len(reg_e)} ya descargaron su carnet.")
                    st.dataframe(pd.DataFrame(reg_e)[["Apellidos", "Nombres", "Cargo", "Estado", "Descargas", "Última descarga"]],
                                 use_container_width=True, hide_index=True)
                    st.markdown("**Enviar el carnet por WhatsApp**")
                    envios_b = envios_whatsapp_base(base_id)
                    if not APP_PUBLIC_URL:
                        st.warning("Falta configurar la direcci\u00f3n p\u00fablica de la app. Avisa al administrador.")
                    elif not envios_b:
                        st.info("A\u00fan no hay carnets generados para tu base. Cuando el administrador los genere, "
                                "aqu\u00ed aparecer\u00e1 el enlace para enviarlos.")
                    else:
                        st.caption("Toca \u00abEnviar por WhatsApp\u00bb: se abre el chat de la persona con el mensaje ya escrito. "
                                   "Solo pulsa Enviar. Ella deber\u00e1 escribir su DNI para ver su carnet.")
                        msg_hab = st.session_state.pop("msg_hab_base", None)
                        if msg_hab:
                            st.success(msg_hab)
                        ver_todos = st.checkbox("Mostrar tambi\u00e9n a quienes ya descargaron", key="base_wa_todos")
                        n_por_act = sum(1 for e in envios_b if e["por_actualizar"])
                        if n_por_act:
                            st.info(f"\U0001f4f7 {n_por_act} persona(s) tienen cambios (foto o datos) despu\u00e9s de haber descargado su carnet. "
                                    "Env\u00edales el aviso de «carnet actualizado» para que lo descarguen de nuevo.")
                        lista_b = [e for e in envios_b if ver_todos or not e["entregado"] or e["por_actualizar"]]
                        if not lista_b:
                            st.success("Todos los de tu base con carnet ya lo descargaron.")
                        for e in lista_b[:200]:
                            url_b = e["wa"]
                            col_a, col_b = st.columns([4, 2])
                            if e["entregado"] and not (e["por_actualizar"] and not e["cerrado"] and not e["bloqueado"]):
                                col_a.markdown(f"\u2705 {_html.escape(e['nombre'])} \u00b7 Entregado" + (" (cerrado)" if e["cerrado"] else ""))
                            elif e["bloqueado"]:
                                col_a.markdown(f"\U0001f512 {_html.escape(e['nombre'])} \u00b7 Link bloqueado por DNI incorrecto")
                            elif e["por_actualizar"]:
                                enlace_txt = (f"[Enviar aviso de carnet actualizado]({e['wa_act']})"
                                              if e["wa_act"] else "sin celular v\u00e1lido")
                                col_a.markdown(f"\U0001f4f7 {_html.escape(e['nombre'])} \u00b7 {enlace_txt}")
                            else:
                                enlace_txt = f"[Enviar por WhatsApp]({url_b})" if url_b else "sin celular v\u00e1lido"
                                col_a.markdown(f"{_html.escape(e['nombre'])} \u00b7 {enlace_txt}")
                            if e["cerrado"] or e["bloqueado"]:
                                if e["habilitaciones"] >= MAX_HABILITACIONES_BASE:
                                    col_b.caption("Ya se habilit\u00f3 1 vez. Avisa al administrador.")
                                elif col_b.button("Habilitar de nuevo", key=f"base_hab_{e['cred_id']}"):
                                    if _habilitar_desde_base(e["cred_id"]):
                                        st.session_state["msg_hab_base"] = (f"{e['nombre']} ya puede intentar de nuevo. "
                                                                            "Esta fue la \u00fanica habilitaci\u00f3n permitida.")
                                    else:
                                        st.session_state["msg_hab_base"] = "No se pudo habilitar: ya se us\u00f3 la habilitaci\u00f3n de esta persona."
                                    st.rerun()
                        if len(lista_b) > 200:
                            st.caption("Se muestran las primeras 200.")
                except Exception as e:
                    error_supabase("No se pudo cargar la entrega de carnets.", e)
            with st.expander("Editar integrante", expanded=False):
                if reg_cerrado_b:
                    st.info('🔒 El registro está cerrado. Ya no se pueden agregar ni editar integrantes.')
                else:
                    msg_ed = st.session_state.pop("msg_edit_base", None)
                    if msg_ed:
                        st.success(msg_ed)
                    opc_ed = {f'{f.get("apellidos", "")}, {f.get("nombres", "")} \u00b7 {f.get("dni", "")}': f for f in filas}
                    sel_ed = st.selectbox("Integrante", list(opc_ed.keys()), key="base_ed_sel")
                    m = opc_ed[sel_ed]
                    mid = m["id"]
                    if m.get("foto_url"):
                        st.image(m["foto_url"], width=110)
                    _est_m, _mot_m = _estados.get(mid, ("", None))
                    if not m.get("foto_url"):
                        st.info(_texto_foto_pendiente(_est_m, _mot_m))
                    elif _est_m == "pendiente":
                        st.caption("Foto en revisión del administrador.")
                    st.caption("El DNI no se puede cambiar aqu\u00ed. Si hay un error en el DNI, avisa al administrador.")
                    cargo_act = m.get("cargo") or ""
                    with st.form(f"base_form_ed_{mid}"):
                        e_nom = st.text_input("Nombres", value=m.get("nombres", ""), key=f"base_en_{mid}")
                        e_ape = st.text_input("Apellidos", value=m.get("apellidos", ""), key=f"base_ea_{mid}")
                        e_cel = st.text_input("Celular (9 a 15 d\u00edgitos)", value=str(m.get("celular", "")), key=f"base_ec_{mid}")
                        e_csel = st.selectbox("Cargo o condici\u00f3n", CARGOS, key=f"base_cs_{mid}",
                                              index=CARGOS.index(cargo_act) if cargo_act in CARGOS else len(CARGOS) - 1)
                        e_otro = st.text_input("Si elegiste \u00abOtro\u00bb, especifica el cargo", key=f"base_co_{mid}",
                                               value="" if cargo_act in CARGOS else cargo_act)
                        e_foto = st.file_uploader("Cambiar fotograf\u00eda (opcional)" if m.get("foto_url") else "Subir fotograf\u00eda tama\u00f1o carnet",
                                                  type=["jpg", "jpeg", "png"], key=f"base_ef_{mid}")
                        guardar_ed = st.form_submit_button("Guardar cambios")
                    if guardar_ed:
                        cargo_final = e_otro.strip() if e_csel == "Otro" else e_csel
                        if not e_nom.strip() or not e_ape.strip():
                            st.warning("Completa nombres y apellidos.")
                        elif not re.fullmatch(r"\+?\d{9,15}", e_cel.strip()):
                            st.warning("Celular inv\u00e1lido.")
                        elif e_csel == "Otro" and not cargo_final:
                            st.warning("Especifica el cargo.")
                        elif e_foto is not None and e_foto.size > MAX_IMG_BYTES:
                            st.warning("La fotograf\u00eda debe pesar menos de 8 MB.")
                        else:
                            try:
                                guardar_edicion_integrante(m, {
                                    "nombres": e_nom.strip(), "apellidos": e_ape.strip(), "dni": str(m["dni"]).strip(),
                                    "celular": e_cel.strip(), "cargo": cargo_final, "base_id": base_id,
                                }, e_foto, False)
                                st.session_state["msg_edit_base"] = "Datos del integrante actualizados."
                                st.rerun()
                            except ValueError as ve:
                                st.warning(str(ve))
                            except Exception as e:
                                error_supabase("No se pudo guardar los cambios.", e)
        else:
            st.info("Todav\u00eda no hay integrantes registrados.")
    except Exception as e:
        error_supabase("No se pudo cargar la lista.", e)
 
    if st.button("Cerrar sesi\u00f3n de base"):
        limpiar_sesion()
        st.rerun()
 
st.divider()
with st.expander("Aviso de privacidad"):
    st.write(
        "Los datos de identificaci\u00f3n, fotograf\u00edas y afiliaci\u00f3n o participaci\u00f3n organizativa "
        "son datos personales que requieren protecci\u00f3n reforzada. Informa a cada persona "
        "sobre la finalidad, qui\u00e9n accede, cu\u00e1nto tiempo se conservar\u00e1n y c\u00f3mo solicitar "
        "correcci\u00f3n o eliminaci\u00f3n. No registres a nadie sin autorizaci\u00f3n documentada. "
        "La consulta p\u00fablica del QR muestra \u00fanicamente nombre, cargo, bases y fotograf\u00eda, y nunca el DNI ni el tel\u00e9fono."
    )

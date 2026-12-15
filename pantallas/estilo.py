"""Estilo visual inspirado en Samsung One UI. No usa su logo ni sus tipografías.

Ideas que aplicamos:
- Título grande arriba para mirar; botones grandes abajo para tocar.
- Una decisión por pantalla.
- Tarjetas blancas, muy redondeadas, sobre fondo gris claro.
- Azul Samsung (#1428A0) solo para lo que se puede tocar o lo que más importa.
"""

import streamlit as st

CSS = """
<style>
:root { --azul:#1428a0; --azul-suave:#e9ecf8; --tinta:#000; --gris:#555; --linea:#dedede; --verde:#0b6b3a; --verde-suave:#e6f3ec; }
html { font-size: LETRA !important; }
header[data-testid="stHeader"] { display:none; }
[data-testid="stMain"]:focus { outline:none; }
[data-testid="stMainBlockContainer"] { max-width:1060px; padding:1.2rem 1.5rem 3rem; }
h1 { font-size:2.3rem !important; font-weight:700 !important; letter-spacing:-.025em; line-height:1.15 !important; padding:.2rem 0 .3rem !important; }
h2 { font-size:1.55rem !important; font-weight:700 !important; letter-spacing:-.015em; }
h3 { font-size:1.25rem !important; font-weight:700 !important; }
h1 a, h2 a, h3 a { display:none !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color:var(--gris) !important; font-size:.95rem !important; opacity:1 !important; }

/* Botones grandes, fáciles de tocar */
.stButton button, .stDownloadButton button, .stPopover button { min-height:3.1rem; padding:.4rem 1.6rem; font-weight:600; }
.stButton button p, .stDownloadButton button p, .stPopover button p { font-size:1.05rem; font-weight:600; }
.stButton button[kind="secondary"], .stDownloadButton button[kind="secondary"] { background:#fff; border:1.5px solid #000; color:#000; }
.stButton button[kind="secondary"]:hover { border-color:var(--azul); color:var(--azul); }
.stButton button:disabled { border-color:var(--linea) !important; color:#767676 !important; background:#eee !important; }
button:focus-visible, textarea:focus-visible, input:focus-visible { outline:3px solid #2189ff !important; outline-offset:2px; }
[data-testid="stButtonGroup"] button { min-height:2.9rem; padding:.3rem 1.2rem; }
[data-testid="stButtonGroup"] button p { font-size:1rem; }
[data-testid="stButtonGroup"] button[aria-checked="true"] { background:var(--azul) !important; border-color:var(--azul) !important; }
[data-testid="stButtonGroup"] button[aria-pressed="true"] { background:var(--azul-suave) !important; border:2px solid var(--azul) !important; }
[data-testid="stButtonGroup"] button[aria-pressed="true"] :is(p,span) { color:var(--azul) !important; font-weight:600; }
[data-testid="stButtonGroup"] button[aria-checked="true"] :is(p,span) { color:#fff !important; font-weight:600; }
textarea { font-size:1.15rem !important; line-height:1.5 !important; }
label p { font-size:1rem !important; }
[data-testid="stCheckbox"] label { padding:.45rem 0; align-items:center; }
[data-testid="stCheckbox"] label > div:first-of-type { width:1.6rem; height:1.6rem; min-width:1.6rem; border-radius:.45rem; border-color:#555; }

/* Tarjetas */
[class*="st-key-tarjeta"] { background:#fff; border-radius:26px; padding:1.5rem 1.7rem; }
[class*="st-key-tarjeta-hecha"] { box-shadow:inset 0 0 0 2px var(--verde); }
[class*="st-key-tarjeta-azul"] { background:var(--azul); }
[class*="st-key-tarjeta-azul"] :is(h1,h2,h3,p,span) { color:#fff !important; }
[class*="st-key-tarjeta-azul"] .stButton button { background:#fff; border-color:#fff; }
[class*="st-key-tarjeta-azul"] .stButton button :is(p,span) { color:var(--azul) !important; }

/* Barra superior y navegación inferior */
.st-key-barra { border-bottom:1px solid var(--linea); padding-bottom:.6rem; margin-bottom:.8rem; }
.st-key-barra .stButton button, .st-key-barra .stPopover button { min-height:2.5rem; border:none; background:transparent; padding:.2rem .8rem; }
[data-testid="stPopoverBody"] { width:25rem; max-width:calc(100vw - 2rem); max-height:calc(100dvh - 6rem) !important; overflow-y:auto; box-sizing:border-box; padding:1.2rem; border-radius:24px; }
[data-testid="stPopoverBody"] h3 { padding:0; }
.st-key-recorrido .stButton button { justify-content:flex-start; text-align:left; padding:.7rem 1rem; border-radius:18px; border-color:var(--linea); }
.st-key-recorrido .stButton button > div { justify-content:flex-start; gap:.8rem; } .st-key-recorrido [data-testid="stIconMaterial"] { font-size:1.7rem; }
.st-key-recorrido .stButton button p { font-size:.95rem; font-weight:400; line-height:1.35; white-space:normal; } .st-key-recorrido .stButton button strong { display:block; font-size:1.05rem; font-weight:700; }
.st-key-recorrido_pie .stButton button { border:none; background:transparent; padding:.2rem .6rem; min-height:2.8rem; }
.st-key-procesando { position:fixed; z-index:999999; left:50%; bottom:1.2rem; transform:translateX(-50%); width:min(34rem,calc(100vw - 2rem)) !important; background:var(--azul); border-radius:20px; padding:1rem 1.2rem; box-shadow:0 8px 30px rgba(0,0,0,.35); }
.st-key-procesando * { color:#fff !important; }
.st-key-procesando > :not(:has([data-testid="stSpinner"])) { display:none !important; } .st-key-procesando [data-testid="stSpinner"] i, .st-key-procesando [data-testid="stSpinnerIcon"] { border-color:#ffffff55 !important; border-top-color:#fff !important; }
.st-key-procesando p { font-size:1.1rem; }
.reparto { display:flex; gap:3px; margin:.4rem 0 1rem; } .reparto i { height:1.1rem; border-radius:6px; background:#c9d1ee; } .reparto i.propia { background:var(--azul); }
.ficha { display:grid; grid-template-columns:13rem 1fr; gap:1.4rem; background:linear-gradient(150deg,#1428a0,#0a1550); color:#fff; border-radius:22px; padding:1.4rem; }
.ficha-total { display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; gap:.2rem; border-right:1px solid #ffffff33; padding-right:1.2rem; }
.ficha-total b { font-size:4.4rem; line-height:1; } .ficha-total strong { font-size:1.3rem; margin-top:.5rem; } .ficha-total em { font-style:normal; background:#fff; color:#1428a0; font-weight:700; border-radius:999px; padding:.2rem .8rem; margin-top:.6rem; font-size:.9rem; }
.ficha-datos { display:grid; grid-template-columns:1fr 1fr; gap:1rem 1.4rem; } .ficha-datos div { display:grid; grid-template-columns:1fr auto; align-items:baseline; }
.ficha-datos b { font-size:1.5rem; } .ficha-datos i { grid-column:1/-1; height:.5rem; border-radius:9px; background:#ffffff33; overflow:hidden; } .ficha-datos u { display:block; height:100%; background:#7ee2b0; border-radius:9px; } .ficha-datos small { grid-column:1/-1; opacity:.85; font-size:.85rem; }
@media (max-width:640px) { .ficha { grid-template-columns:minmax(0,1fr); padding:1.1rem; } .ficha-total { border-right:0; border-bottom:1px solid #ffffff33; padding:0 0 1rem; } .ficha-datos { grid-template-columns:minmax(0,1fr); gap:.8rem; } }
.costos > div { display:flex; justify-content:space-between; align-items:center; gap:1rem; padding:.7rem 0; border-top:1px solid var(--linea); } .costos small { display:block; font-size:.9rem; color:#555; } .costos strong { white-space:nowrap; }
.chat { display:flex; flex-direction:column; gap:.5rem; } .chat p { margin:0; max-width:85%; align-self:flex-start; background:#eceffa; border-radius:18px 18px 18px 4px; padding:.6rem 1rem; } .chat p.mio { align-self:flex-end; background:var(--azul); color:#fff; border-radius:18px 18px 4px 18px; } .chat small { display:block; font-weight:700; font-size:.82rem; }
.marca { font-size:1.35rem; font-weight:800; letter-spacing:-.02em; color:var(--azul); line-height:2.5rem; white-space:nowrap; }
.st-key-navegacion { max-width:760px; margin:0 auto; background:#fff; border-radius:999px; padding:.35rem; box-shadow:0 2px 14px rgba(0,0,0,.12); }
.st-key-navegacion .stButton button { border:none; min-height:3rem; padding:.2rem .4rem; background:transparent; }
.st-key-navegacion .stButton button[kind="primary"] { background:var(--azul); }
[data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"] { background:transparent !important; }
[data-testid="stBottomBlockContainer"] { padding-top:.5rem !important; padding-bottom:1rem !important; max-width:1060px; }

/* Piezas pequeñas */
.etiqueta { display:inline-block; border-radius:999px; padding:.15rem .8rem; font-size:.9rem; font-weight:600; background:var(--azul-suave); color:var(--azul); margin:0 .35rem .35rem 0; }
.etiqueta.gris { background:#efefef; color:#333; }
.etiqueta.verde { background:var(--verde-suave); color:var(--verde); }
.pasos { display:flex; gap:.4rem; margin:.2rem 0 .6rem; max-width:340px; }
.pasos i { flex:1; height:6px; border-radius:3px; background:#d5d5d5; }
.pasos i.listo { background:var(--azul); }
.dato { font-size:1.9rem; font-weight:700; letter-spacing:-.02em; line-height:1.2; }
.dato small { display:block; font-size:.95rem; font-weight:400; letter-spacing:0; color:var(--gris); }
.pedido { margin:0 !important; padding:0 !important; }
.pedido dt { font-weight:700; margin:.75rem 0 0 !important; padding:0 !important; }
.pedido dt:first-child { margin-top:0 !important; }
.pedido dd { margin:.1rem 0 0 !important; padding:0 !important; color:#222; }
.pedido ul { margin:.1rem 0 0; padding-left:1.2rem; }
.cita { border-left:4px solid var(--azul); padding:.2rem 0 .2rem 1rem; color:#222; font-size:1.05rem; } .cita small { color:var(--gris); font-size:.9rem; }
.barra-area { margin:.9rem 0; }
.barra-area div.texto { display:flex; justify-content:space-between; gap:1rem; }
.barra-area div.riel { position:relative; height:14px; border-radius:7px; background:#e6e6e6; margin-top:.3rem; overflow:hidden; }
.barra-area div.riel b { position:absolute; inset:0 auto 0 0; background:#8fb6f2; }
.barra-area div.riel i { position:absolute; inset:0 auto 0 0; background:#7d88c4; border-right:2px solid #fff; }
.barra-area div.riel b { background:var(--azul); }
.ruta { display:flex; gap:.5rem; margin:.4rem 0 1rem; }
.ruta div { flex:1; text-align:center; border-radius:16px; padding:.7rem .3rem; background:#efefef; color:#444; font-weight:600; }
.ruta div.pasado { background:var(--azul-suave); color:var(--azul); }
.ruta div.actual { background:var(--azul); color:#fff; }
.ruta small { display:block; font-weight:400; }

/* CV */
.cv { background:#fff; border:1px solid var(--linea); border-radius:8px; padding:1.8rem 2rem; font-family:"Times New Roman",Times,serif; font-size:1rem; line-height:1.4; color:#000; }
.cv p { margin:.3rem 0; } .cv ul { margin:.2rem 0 .6rem; padding-left:1.3rem; }
.cv h4 { font-family:inherit; font-size:1.05rem; border-bottom:1px solid #000; margin:.9rem 0 .4rem; padding:0 0 .1rem; }
.cv-nombre { text-align:center; font-size:1.5rem; font-weight:700; margin:0 !important; }
.cv-contacto { text-align:center; font-size:.9rem; }
.cv-fila { display:flex; justify-content:space-between; gap:1rem; }
.cv-nuevo { font-family:"Source Sans",sans-serif; background:var(--azul); color:#fff; border-radius:999px; font-size:.72rem; font-weight:600; padding:.05rem .5rem; }
.cv-antes { padding:1.4rem 1.2rem; font-family:Calibri,Arial,sans-serif; font-size:.92rem; line-height:1.35; color:#222; }
.cv-antes table { border:0; border-collapse:collapse; margin:0; } .cv-antes td { border:0; padding:0 .4rem 0 0; vertical-align:top; } .cv-antes td:first-child { white-space:nowrap; }
.cv-codigo { white-space:nowrap; }
.cv-titulo { text-align:center; text-decoration:underline; font-size:1.25rem; font-weight:700; padding-right:4.5rem; }
.cv-seccion { text-decoration:underline; font-weight:700; margin-top:.9rem !important; }
.cv-seccion:nth-of-type(odd) { font-style:italic; }
.cv-foto { float:right; width:4.2rem; height:5rem; border:1px solid #999; background:#e9e9e9; color:#555; display:grid; place-items:center; font-size:.8rem; }
/* Portada */
[class*="st-key-tarjeta_entrada"] { transition:box-shadow .2s, transform .2s; } [class*="st-key-tarjeta_entrada"]:hover { box-shadow:0 8px 28px rgba(20,40,160,.14); transform:translateY(-2px); }
.dolores > div { display:grid; grid-template-columns:6.2rem 5fr 4fr; gap:.2rem 1.2rem; padding:1rem 0; border-top:1px solid var(--linea); } .dolores > div:first-child { border-top:0; }
.dolores .cifra { font-size:1.9rem; line-height:1.1; color:var(--azul); letter-spacing:-.02em; } .dolores p { margin:.1rem 0 .2rem; }
.dolores a { color:var(--gris); font-size:.9rem; } .dolores small { display:block; color:var(--gris); font-size:.9rem; }
/* Acuerdo y cuentas */
.promesas { margin:.2rem 0; padding-left:1.4rem; } .promesas li { margin:.55rem 0; } .promesas li::marker { color:var(--azul); font-weight:700; }
.promesas span { display:block; color:var(--gris); }
.cuentas { width:100%; border-collapse:collapse; margin:.4rem 0; } .cuentas td { border:0; border-top:1px solid var(--linea); padding:.6rem 0; vertical-align:top; color:var(--gris); }
.cuentas b { color:#000; font-weight:600; } .cuentas td:last-child { text-align:right; white-space:nowrap; padding-left:1rem; color:#000; }
@media (prefers-reduced-motion:reduce) { [class*="st-key-tarjeta_entrada"] { transition:none; } }
@media (max-width:640px) {
  /* En el celular, el recorrido ocupa el ancho de la pantalla y no se corta */
  [data-baseweb="popover"]:has([data-testid="stPopoverBody"]) { position:fixed !important; transform:none !important; inset:4.2rem 1rem auto 1rem !important; width:auto !important; }
  [data-testid="stPopoverBody"] { width:100%; max-width:100%; max-height:calc(100dvh - 5.5rem); overflow-y:auto; }
  h1 { font-size:1.8rem !important; } .dolores > div { grid-template-columns:1fr; } .dolores .ayuda { margin-top:.3rem; } .cv { padding:1rem; } .ruta { flex-wrap:wrap; } .ruta div { flex:1 1 40%; }
  .st-key-navegacion { border-radius:26px; }
  .st-key-comparar_cv [data-testid="stHorizontalBlock"] { flex-direction:column-reverse; } /* primero el CV nuevo */
  .st-key-navegacion [data-testid="stHorizontalBlock"] { flex-wrap:nowrap !important; gap:.2rem !important; }
  .st-key-navegacion [data-testid="stColumn"] { flex:1 1 0 !important; min-width:0 !important; width:auto !important; }
  .st-key-navegacion .stButton button { padding:.35rem .1rem; border-radius:20px; } .st-key-navegacion .stButton button * { font-size:.88rem !important; }
  .st-key-navegacion .stButton button span:has(> [data-testid="stIconMaterial"]), .st-key-navegacion [data-testid="stIconMaterial"] { display:none; }
  /* En el celular, el menú cabe en una línea: el texto queda solo para lectores de pantalla */
  [data-testid="stMainBlockContainer"] { padding:.6rem 1rem 3rem; } [class*="st-key-tarjeta"] { padding:1.2rem 1.2rem; border-radius:22px; }
  .st-key-barra { flex-wrap:nowrap !important; gap:0 !important; padding-bottom:.2rem; margin-bottom:.3rem; }
  .st-key-barra > div:first-child { flex:1 1 auto !important; min-width:0; }
  .st-key-barra :is(.stButton,.stPopover) button { width:3rem; min-width:3rem; min-height:3rem; padding:0; }
  .st-key-barra button [data-testid="stMarkdownContainer"] { position:absolute; width:1px; height:1px; overflow:hidden; clip-path:inset(50%); }
  .st-key-barra [data-testid="stPopoverButton"] > div > div:last-child { display:none; } }
</style>
"""


def aplicar(letra_grande: bool) -> None:
    st.html(CSS.replace("LETRA", "21px" if letra_grande else "17px"))

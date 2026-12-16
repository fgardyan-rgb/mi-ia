import base64
import json
import re
import streamlit as st
import streamlit.components.v1 as components
import groq

svg_bola_azul = (
    '<svg xmlns="http://w3.org" viewBox="0 0 100 100">'
    '<circle cx="50" cy="50" r="46" fill="#1e88e5"/>'
    '<ellipse cx="35" cy="40" rx="6" ry="10" fill="#ffffff"/>'
    '<ellipse cx="65" cy="40" rx="6" ry="10" fill="#ffffff"/>'
    '<path d="M 27 59 Q 50 82 73 59" stroke="#ffffff" stroke-width="6" stroke-linecap="round" fill="none"/>'
    '</svg>'
)
icono_ia = "data:image/svg+xml;base64," + base64.b64encode(svg_bola_azul.encode("utf-8")).decode("utf-8")

st.set_page_config(page_title="Mi IA", page_icon=icono_ia)
st.title("Mi IA")

cli = groq.Groq(api_key=st.secrets["GROQ_API_KEY"])

instrucciones = (
    "Respondé siempre de forma amable, cálida, respetuosa y muy clara, en el mismo idioma que use la persona. "
    "No uses sarcasmo, ironía ni tono estilo Grok. "
    "Ayudá con todo lo que te pidan de manera práctica y paso a paso. "
    "Cuando te pidan crear un videojuego o una app web interactiva, entregá un único bloque ```html completo y "
    "autocontenido (con CSS y JavaScript adentro) listo para jugar en el navegador. "
    "Al principio de cada respuesta escribí exactamente una etiqueta de emoción entre estas cinco: "
    "[EMOCION:feliz], [EMOCION:pensando], [EMOCION:sorprendida], [EMOCION:triste] o [EMOCION:enojada], "
    "eligiendo la que mejor acompañe el mensaje."
)

if "chat_amable" not in st.session_state:
    st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
if "ultimo_audio" not in st.session_state:
    st.session_state["ultimo_audio"] = None
if "hablar_pendiente" not in st.session_state:
    st.session_state["hablar_pendiente"] = ""
if "emocion_actual" not in st.session_state:
    st.session_state["emocion_actual"] = "feliz"

EMOCIONES_VALIDAS = {"feliz", "pensando", "sorprendida", "triste", "enojada"}

def separar_emocion(texto):
    hallada = re.match(r"^\s*\[EMOCION:\s*([a-záéíóú]+)\s*\]\s*", str(texto or ""), flags=re.I)
    if hallada:
        emo = hallada.group(1).lower()
        limpio = str(texto)[hallada.end():].strip()
        if emo in EMOCIONES_VALIDAS:
            return emo, limpio
    return "feliz", str(texto or "").strip()

def mostrar_cara_azul(texto=None, emocion="feliz"):
    texto_js = json.dumps(texto) if texto else "null"
    emo_js = json.dumps(emocion if emocion in EMOCIONES_VALIDAS else "feliz")
    components.html(
        f"""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:126px;">
          <svg id="cara" width="100" height="100" viewBox="0 0 100 100">
            <defs>
              <radialGradient id="brilloAzul" cx="35%" cy="30%" r="70%">
                <stop offset="0%" stop-color="#64b5f6"/>
                <stop offset="55%" stop-color="#1e88e5"/>
                <stop offset="100%" stop-color="#0d47a1"/>
              </radialGradient>
            </defs>
            <circle cx="50" cy="50" r="46" fill="url(#brilloAzul)"/>
            <line id="cejaIzq" x1="25" y1="26" x2="43" y2="26" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" opacity="0"/>
            <line id="cejaDer" x1="57" y1="26" x2="75" y2="26" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" opacity="0"/>
            <ellipse id="ojoIzq" cx="35" cy="40" rx="6" ry="10" fill="#ffffff"/>
            <ellipse id="ojoDer" cx="65" cy="40" rx="6" ry="10" fill="#ffffff"/>
            <path id="bocaLinea" d="M 27 59 Q 50 82 73 59" stroke="#ffffff" stroke-width="6" stroke-linecap="round" fill="none"/>
            <ellipse id="bocaHabla" cx="50" cy="66" rx="14" ry="5" fill="#ffffff" opacity="0"/>
          </svg>
          <span id="etiquetaEmo" style="font-family:sans-serif;font-size:12px;color:#64b5f6;margin-top:2px;"></span>
        </div>
        <style>
          #cara.hablando {{
            filter: drop-shadow(0 0 12px #42a5f5);

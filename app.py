import base64
import json
import re
import streamlit as st
import streamlit.components.v1 as components
import groq

svg_icono = (
    '<svg xmlns="http://w3.org" viewBox="0 0 100 100" style="image-rendering:pixelated">'
    '<circle cx="50" cy="50" r="46" fill="#eef442"/>'
    '<ellipse cx="35" cy="41" rx="5" ry="9" fill="#141414"/>'
    '<ellipse cx="65" cy="41" rx="5" ry="9" fill="#141414"/>'
    '<path d="M 30 60 Q 50 79 70 60" stroke="#141414" stroke-width="5" stroke-linecap="round" fill="none"/>'
    '<path d="M 26 57 Q 29 61 27 65" stroke="#141414" stroke-width="3.2" stroke-linecap="round" fill="none"/>'
    '<path d="M 74 57 Q 71 61 73 65" stroke="#141414" stroke-width="3.2" stroke-linecap="round" fill="none"/>'
    "</svg>"
)
icono_ia = "data:image/svg+xml;base64," + base64.b64encode(svg_icono.encode("utf-8")).decode("utf-8")

st.set_page_config(page_title="Mi IA", page_icon=icono_ia)
st.title("Mi IA")

cli = groq.Groq(api_key=st.secrets["GROQ_API_KEY"])

instrucciones = (
    "Respondé siempre de forma amable, cálida, respetuosa y muy clara, en el mismo idioma que use la persona. "
    "No uses sarcasmo, ironía ni tono estilo Grok. "
    "Ayudá con todo lo que te pidan de manera práctica y paso a paso. "
    "Cuando te pidan crear un videojuego o una app web interactiva, entregá un único bloque ```html completo y "
    "autocontenido (con CSS y JavaScript adentro) listo para jugar en el navegador. "
    "Al inicio de cada respuesta escribí exactamente una etiqueta entre estas cuatro: "
    "[CARA:leve], [CARA:enorme], [CARA:seria] o [CARA:hueca]."
)

CARAS_VALIDAS = ("leve", "enorme", "seria", "hueca")
NOMBRES_CARAS = {
    "auto": "Automática (según la IA)",
    "leve": "Sonrisa leve",
    "enorme": "Sonrisa enorme",
    "seria": "Cara seria",
    "hueca": "Rostro amarillo parduzco",
}

if "chat_amable" not in st.session_state:
    st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
if "ultimo_audio" not in st.session_state:
    st.session_state["ultimo_audio"] = None
if "hablar_pendiente" not in st.session_state:
    st.session_state["hablar_pendiente"] = ""
if "cara_actual" not in st.session_state:
    st.session_state["cara_actual"] = "leve"

def separar_cara(texto):
    bruto = str(texto or "")
    hallada = re.match(r"^\s*\[CARA:\s*(leve|enorme|seria|hueca)\s*\]\s*", bruto, flags=re.I)
    if hallada:
        return hallada.group(1).lower(), bruto[hallada.end():].strip()
    return "leve", bruto.strip()

def mostrar_cara(texto=None, modo="leve"):
    cara_elegida = modo if modo in CARAS_VALIDAS else "leve"
    texto_js = json.dumps(texto) if texto else "null"
    modo_js = json.dumps(cara_elegida)
    partes = [
        '<div style="display:flex;justify-content:center;align-items:center;height:132px;">',
        '<canvas id="lienzoCara" width="44" height="44" style="width:120px;height:120px;image-rendering:pixelated;image-rendering:crisp-edges;border-radius:50%;"></canvas>',
        "</div>",
        "<script>",
        "(function () {",
        "  const frase = " + texto_js + ";",
        "  const modo = " + modo_js + ";",
        '  const canvas = document.getElementById("lienzoCara");',
        '  const ctx = canvas.getContext("2d");',
        "  ctx.imageSmoothingEnabled = false;",
        "  let hablando = false;",
        "  let faseBoca = 0;",
        "  let reloj = null;",
        "  function dibujar() {",
        "    ctx.clearRect(0, 0, 44, 44);",
        "    const esHueca = modo === 'hueca';",
        "    const g = ctx.createRadialGradient(16, 14, 3, 22, 22, 22);",
        "    if (esHueca) {",
        "      g.addColorStop(0, '#c6ae53');",
        "      g.addColorStop(0.6, '#9c8438');",
        "      g.addColorStop(1, '#58481d');",
        "    } else {",
        "      g.addColorStop(0, '#f9ff78');",
        "      g.addColorStop(0.65, '#ecf238');",
        "      g.addColorStop(1, '#c9cf1f');",
        "    }",
        "    ctx.fillStyle = g;",
        "    ctx.beginPath();",
        "    ctx.arc(22, 22, 21, 0, Math.PI * 2);",
        "    ctx.fill();",
        "    if (esHueca) {",
        "      ctx.fillStyle = 'rgba(72,56,18,0.32)';",
        "      ctx.fillRect(10, 12, 9, 10);",
        "      ctx.fillRect(25, 12, 9, 10);",
        "      ctx.fillRect(11, 22, 2, 7);",
        "      ctx.fillRect(31, 22, 2, 7);",
        "      ctx.fillStyle = '#090909';",
        "      ctx.beginPath();",
        "      ctx.ellipse(14.5, 16.5, 3.6, 4.9, 0, 0, Math.PI * 2);",
        "      ctx.ellipse(29.5, 16.5, 3.6, 4.9, 0, 0, Math.PI * 2);",
        "      ctx.fill();",
        "      ctx.fillStyle = '#3b2e10';",
        "      ctx.fillRect(21, 19, 2, 4);",
        "      const altoBoca = hablando ? (faseBoca ? 9 : 6) : 7;",
        "      ctx.fillStyle = '#2a0d0d';",
        "      ctx.fillRect(11, 26, 22, altoBoca);",
        "      ctx.fillStyle = '#dfd9c3';",
        "      for (let x = 12; x <= 30; x += 3) {",
        "        ctx.fillRect(x, 26, 2, 3);",
        "        ctx.fillRect(x, 26 + altoBoca - 2, 2, 2);",
        "      }",
        "      ctx.strokeStyle = '#4a3812';",
        "      ctx.lineWidth = 1;",
        "      ctx.strokeRect(10.5, 25.5, 23, altoBoca + 1);",
        "    } else {",
        "      ctx.fillStyle = '#121212';",
        "      ctx.beginPath();",
        "      ctx.ellipse(15, 17, 2.3, 4.1, 0, 0, Math.PI * 2);",
        "      ctx.ellipse(29, 17, 2.3, 4.1, 0, 0, Math.PI * 2);",
        "      ctx.fill();",
        "      ctx.strokeStyle = '#121212';",
        "      ctx.lineWidth = 2;",
        "      ctx.lineCap = 'round';",
        "      if (hablando && faseBoca) {",
        "        ctx.fillStyle = '#121212';",
        "        ctx.beginPath();",
        "        ctx.ellipse(22, 29, 5.5, 3.8, 0, 0, Math.PI * 2);",
        "        ctx.fill();",
        "      } else if (modo === 'seria') {",
        "        ctx.beginPath();",
        "        ctx.moveTo(14, 29);",
        "        ctx.lineTo(30, 29);",
        "        ctx.stroke();",
        "      } else if (modo === 'enorme') {",
        "        ctx.beginPath();",
        "        ctx.moveTo(10, 24);",
        "        ctx.quadraticCurveTo(22, 39, 34, 24);",
        "        ctx.stroke();",
        "        ctx.lineWidth = 1.4;",
        "        ctx.beginPath();",
        "        ctx.moveTo(9, 22);",
        "        ctx.lineTo(11, 26);",
        "        ctx.moveTo(35, 22);",
        "        ctx.lineTo(33, 26);",
        "        ctx.stroke();",
        "      } else {",
        "        ctx.beginPath();",
        "        ctx.moveTo(13, 26);",
        "        ctx.quadraticCurveTo(22, 34, 31, 26);",
        "        ctx.stroke();",
        "        ctx.lineWidth = 1.3;",
        "        ctx.beginPath();",
        "        ctx.moveTo(11.5, 24.5);",
        "        ctx.lineTo(13, 27.5);",
        "        ctx.moveTo(32.5, 24.5);",
        "        ctx.lineTo(31, 27.5);",
        "        ctx.stroke();",
        "      }",
        "    }",
        "    for (let y = 0; y < 44; y += 2) {",
        "      for (let x = 0; x < 44; x += 2) {",
        "        const v = ((x * 37 + y * 17) % 11) - 5;",
        "        ctx.fillStyle = v > 0 ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.045)';",
        "        ctx.fillRect(x, y, 2, 2);",
        "      }",
        "    }",
        "  }",
        "  dibujar();",
        "  if (!frase) return;",
        "  function prender() {",
        "    hablando = true;",
        "    if (!reloj) {",
        "      reloj = setInterval(function () {",
        "        faseBoca = faseBoca ? 0 : 1;",
        "        dibujar();",
        "      }, 145);",
        "    }",
        "  }",
        "  function apagar() {",
        "    hablando = false;",
        "    faseBoca = 0;",
        "    if (reloj) { clearInterval(reloj); reloj = null; }",
        "    dibujar();",
        "  }",
        "  try {",
        "    const s = window.parent.speechSynthesis || window.speechSynthesis;",
        "    s.cancel();",
        "    const u = new SpeechSynthesisUtterance(frase);",
        '    u.lang = "es-AR";',
        "    u.rate = 1.0;",
        "    u.onstart = prender;",
        "    u.onboundary = prender;",
        "    u.onend = apagar;",
        "    u.onerror = apagar;",
        "    s.speak(u);",
        "  } catch (e) {",
        "    apagar();",
        "  }",
        "})();",
        "</script>",
    ]
    components.html("\n".join(partes), height=136)

def limpiar_para_voz(texto):
    _, sin_etiqueta = separar_cara(texto)
    limpio = re.sub(r"```.*?```", "Te dejé el código listo en pantalla.", sin_etiqueta, flags=re.S)
    limpio = re.sub(r"[#*_`>]", "", limpio).strip()
    return limpio[:1200]

col_reset, col_live = st.columns(2)
with col_reset:
    if st.button("Reiniciar chat"):
        st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
        st.session_state["ultimo_audio"] = None
        st.session_state["hablar_pendiente"] = ""
        st.session_state["cara_actual"] = "leve"
        st.rerun()
with col_live:
    modo_live = st.toggle("Modo Live (la IA habla)", value=True)

selector_cara = st.selectbox(
    "Expresión de la esfera",
    options=list(NOMBRES_CARAS.keys()),
    format_func=lambda k: NOMBRES_CARAS[k],
)

texto_para_hablar = None
if st.session_state["hablar_pendiente"]:
    pendiente = st.session_state["hablar_pendiente"]
    st.session_state["hablar_pendiente"] = ""
    if modo_live:
        texto_para_hablar = limpiar_para_voz(pendiente)

mensajes = st.session_state["chat_amable"]

for idx, m in enumerate(mensajes[1:]):
    contenido = m.get("content")
    avatar = icono_ia if m["role"] == "assistant" else None
    with st.chat_message(m["role"], avatar=avatar):
        if isinstance(contenido, list):
            for parte in contenido:
                if parte.get("type") == "text":
                    st.write(parte["text"])

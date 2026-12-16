import base64
import json
import re
import streamlit as st
import streamlit.components.v1 as components
import groq

svg_bola_azul = (
    '<svg xmlns="http://w3.org" viewBox="0 0 100 100">'
    '<circle cx="50" cy="50" r="46" fill="#1e88e5"/>'
    '<circle cx="34" cy="42" r="7" fill="#ffffff"/>'
    '<circle cx="66" cy="42" r="7" fill="#ffffff"/>'
    '<path d="M 32 62 Q 50 76 68 62" stroke="#ffffff" stroke-width="5" stroke-linecap="round" fill="none"/>'
    "</svg>"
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
    "Al inicio de cada respuesta escribí exactamente una etiqueta de expresión entre estas cinco: "
    "[EXPR:feliz], [EXPR:pensando], [EXPR:sorprendida], [EXPR:triste] o [EXPR:enojada]."
)

EXPRESIONES = ("feliz", "pensando", "sorprendida", "triste", "enojada")

if "chat_amable" not in st.session_state:
    st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
if "ultimo_audio" not in st.session_state:
    st.session_state["ultimo_audio"] = None
if "hablar_pendiente" not in st.session_state:
    st.session_state["hablar_pendiente"] = ""
if "expresion_actual" not in st.session_state:
    st.session_state["expresion_actual"] = "feliz"

def separar_expresion(texto):
    bruto = str(texto or "")
    coincidencia = re.match(r"^\s*\[EXPR:\s*([a-z]+)\s*\]\s*", bruto, flags=re.I)
    if coincidencia and coincidencia.group(1).lower() in EXPRESIONES:
        return coincidencia.group(1).lower(), bruto[coincidencia.end():].strip()
    return "feliz", bruto.strip()

def mostrar_cara_azul(texto=None, expresion="feliz"):
    expr = expresion if expresion in EXPRESIONES else "feliz"
    texto_js = json.dumps(texto) if texto else "null"
    expr_js = json.dumps(expr)
    partes = [
        '<div style="display:flex;justify-content:center;align-items:center;height:108px;">',
        '<svg id="cara" width="96" height="96" viewBox="0 0 100 100">',
        "<defs>",
        '<radialGradient id="brilloAzul" cx="35%" cy="30%" r="70%">',
        '<stop offset="0%" stop-color="#64b5f6"/>',
        '<stop offset="55%" stop-color="#1e88e5"/>',
        '<stop offset="100%" stop-color="#0d47a1"/>',
        "</radialGradient>",
        "</defs>",
        '<circle cx="50" cy="50" r="46" fill="url(#brilloAzul)"/>',
        '<line id="cejaIzq" x1="25" y1="27" x2="43" y2="27" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" opacity="0"/>',
        '<line id="cejaDer" x1="57" y1="27" x2="75" y2="27" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" opacity="0"/>',
        '<ellipse id="ojoIzq" cx="34" cy="42" rx="7" ry="7" fill="#ffffff"/>',
        '<ellipse id="ojoDer" cx="66" cy="42" rx="7" ry="7" fill="#ffffff"/>',
        '<path id="bocaExpr" d="M 32 62 Q 50 76 68 62" stroke="#ffffff" stroke-width="5" stroke-linecap="round" fill="none"/>',
        '<ellipse id="boca" cx="50" cy="66" rx="14" ry="4" fill="#ffffff" opacity="0"/>',
        "</svg>",
        "</div>",
        "<style>#cara.hablando{filter:drop-shadow(0 0 12px #42a5f5);}</style>",
        "<script>",
        "(function () {",
        "  const frase = " + texto_js + ";",
        "  const expr = " + expr_js + ";",
        '  const cara = document.getElementById("cara");',
        '  const cejaIzq = document.getElementById("cejaIzq");',
        '  const cejaDer = document.getElementById("cejaDer");',
        '  const ojoIzq = document.getElementById("ojoIzq");',
        '  const ojoDer = document.getElementById("ojoDer");',
        '  const bocaExpr = document.getElementById("bocaExpr");',
        '  const boca = document.getElementById("boca");',
        "  const mapa = {",
        '    feliz: { op: 0, ci:, cd:, rx: 7, ry: 7, d: "M 32 62 Q 50 76 68 62" },',
        '    pensando: { op: 1, ci:, cd:, rx: 7, ry: 5.5, d: "M 36 66 Q 50 63 64 66" },',
        '    sorprendida: { op: 1, ci:, cd:, rx: 7.5, ry: 9.5, d: "M 42 66 A 8 8 0 1 0 58 66 A 8 8 0 1 0 42 66" },',
        '    triste: { op: 1, ci:, cd:, rx: 6.5, ry: 6, d: "M 34 72 Q 50 58 66 72" },',
        '    enojada: { op: 1, ci:, cd:, rx: 7, ry: 5, d: "M 34 70 Q 50 60 66 70" }',
        "  };",
        "  const g = mapa[expr] || mapa.feliz;",
        '  cejaIzq.setAttribute("opacity", g.op);',
        '  cejaDer.setAttribute("opacity", g.op);',
        '  ["x1", "y1", "x2", "y2"].forEach(function (attr, i) {',
        "    cejaIzq.setAttribute(attr, g.ci[i]);",
        "    cejaDer.setAttribute(attr, g.cd[i]);",
        "  });",
        '  ojoIzq.setAttribute("rx", g.rx);',
        '  ojoIzq.setAttribute("ry", g.ry);',
        '  ojoDer.setAttribute("rx", g.rx);',
        '  ojoDer.setAttribute("ry", g.ry);',
        '  bocaExpr.setAttribute("d", g.d);',
        "  if (!frase) return;",
        "  let reloj = null;",
        "  function prender() {",
        '    cara.classList.add("hablando");',
        '    bocaExpr.setAttribute("opacity", "0");',
        '    boca.setAttribute("opacity", "1");',
        "    if (!reloj) {",
        "      let abierta = false;",
        "      reloj = setInterval(function () {",
        "        abierta = !abierta;",
        '        boca.setAttribute("ry", abierta ? "13" : "3");',
        '        boca.setAttribute("rx", abierta ? "11" : "14");',
        "      }, 150);",
        "    }",
        "  }",
        "  function apagar() {",
        '    cara.classList.remove("hablando");',
        "    if (reloj) { clearInterval(reloj); reloj = null; }",
        '    boca.setAttribute("opacity", "0");',
        '    bocaExpr.setAttribute("opacity", "1");',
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
    components.html("\n".join(partes), height=112)

def limpiar_para_voz(texto):
    _, sin_etiqueta = separar_expresion(texto)
    limpio = re.sub(r"```.*?```", "Te dejé el código listo en pantalla.", sin_etiqueta, flags=re.S)
    limpio = re.sub(r"[#*_`>]", "", limpio).strip()
    return limpio[:1200]

col_reset, col_live = st.columns(2)
with col_reset:
    if st.button("Reiniciar chat"):
        st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
        st.session_state["ultimo_audio"] = None
        st.session_state["hablar_pendiente"] = ""
        st.session_state["expresion_actual"] = "feliz"
        st.rerun()
with col_live:
    modo_live = st.toggle("Modo Live (la IA habla)", value=True)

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
                elif parte.get("type") == "image_url":
                    st.image(parte["image_url"]["url"], width=260)
        elif m["role"] == "assistant":
            expr_msg, texto = separar_expresion(contenido)
            juego = re.search(r"```html\s*(.*?)```", texto, re.S)
            if juego:
                codigo_html = juego.group(1).strip()
                texto_sin_codigo = re.sub(r"```html\s*.*?```", "", texto, flags=re.S).strip()
                if texto_sin_codigo:
                    st.write(texto_sin_codigo)
                components.html(codigo_html, height=460, scrolling=True)
                st.download_button(
                    "Descargar juego (.html)",
                    data=codigo_html,
                    file_name="juego.html",
                    mime="text/html",
                    key=f"descargar_{idx}",
                )
            else:
                st.write(texto)
            if st.button("Escuchar", key=f"voz_{idx}"):
                st.session_state["expresion_actual"] = expr_msg
                texto_para_hablar = limpiar_para_voz(texto)
        else:
            st.write(str(contenido or ""))

mostrar_cara_azul(texto_para_hablar, st.session_state["expresion_actual"])

if modo_live:
    st.caption("Modo Live activo: grabá tu voz, tocá detener y te contesta hablando.")
    audio = st.audio_input("Hablar en Live", key="live_mic")
    foto_subida = st.file_uploader("Mandar una foto", type=["png", "jpg", "jpeg", "webp"])
else:
    col_voz, col_foto = st.columns(2)
        
    with col_foto: with col_foto:
        foto_subida = st.file_uploader("Mandar una foto", type=["png", "jpg", "jpeg", "webp"])

texto_escrito = st.chat_input("Escribí tu mensaje o pedí un videojuego")
pedido = texto_escrito

if not pedido and audio is not None:
    audio_bytes = audio.getvalue()
    if audio_bytes != st.session_state["ultimo_audio"]:
        st.session_state["ultimo_audio"] = audio_bytes
        try:
            transcripcion = cli.audio.transcriptions.create(
                file=(audio.name or "voz.wav", audio_bytes),
                model="whisper-large-v3-turbo",
            )
            pedido = (transcripcion.text or "").strip()
        except Exception as err:
            st.error(f"No se pudo leer el audio ({type(err).__name__}): {err}")

if pedido or foto_subida is not None:
    if foto_subida is not None and (pedido or texto_escrito is not None):
        mime = foto_subida.type or "image/jpeg"
        b64 = base64.b64encode(foto_subida.getvalue()).decode("utf-8")
        data_url = f"data:{mime};base64,{b64}"
        texto_foto = pedido or "Describí esta foto y ayudame con lo que se ve."
        mensajes.append(
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": texto_foto},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            }
        )
        modelo = "qwen/qwen3.8-27b"
    elif pedido:
        mensajes.append({"role": "user", "content": pedido})
        modelo = "openai/gpt-oss-20b"
    else:
        modelo = None

    if modelo:
        try:
            res = cli.chat.completions.create(
                model=modelo,
                messages=mensajes,
                temperature=0.6,
                max_completion_tokens=4096,
            )
            respuesta = (res.choices[0].message.content or "").strip() or "No recibí respuesta. Probá de nuevo."
            expr_nueva, _ = separar_expresion(respuesta)
            st.session_state["expresion_actual"] = expr_nueva
            mensajes.append({"role": "assistant", "content": respuesta})
            if modo_live:
                st.session_state["hablar_pendiente"] = respuesta
        except Exception as err:
            mensajes.pop()
            st.error(f"Ocurrió un problema ({type(err).__name__}): {err}")
        else:
            st.rerun()

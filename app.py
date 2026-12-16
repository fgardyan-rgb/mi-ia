import base64
import json
import re
import streamlit as st
import streamlit.components.v1 as components
import groq

svg_verity = (
    '<svg xmlns="http://w3.org" viewBox="0 0 100 100">'
    '<circle cx="50" cy="50" r="46" fill="#1e88e5"/>'
    '<ellipse cx="35" cy="40" rx="6" ry="11" fill="#ffffff"/>'
    '<ellipse cx="65" cy="40" rx="6" ry="11" fill="#ffffff"/>'
    '<path d="M 26 58 Q 50 84 74 58" stroke="#ffffff" stroke-width="6" stroke-linecap="round" fill="none"/>'
    "</svg>"
)
icono_ia = "data:image/svg+xml;base64," + base64.b64encode(svg_verity.encode("utf-8")).decode("utf-8")

st.set_page_config(page_title="Mi IA", page_icon=icono_ia)
st.title("Mi IA")

cli = groq.Groq(api_key=st.secrets["GROQ_API_KEY"])

instrucciones = (
    "Respondé siempre de forma amable, cálida, respetuosa y muy clara, en el mismo idioma que use la persona. "
    "No uses sarcasmo, ironía ni tono estilo Grok. "
    "Ayudá con todo lo que te pidan de manera práctica y paso a paso. "
    "Cuando te pidan crear un videojuego o una app web interactiva, entregá un único bloque ```html completo y "
    "autocontenido (con CSS y JavaScript adentro) listo para jugar en el navegador. "
    "Al inicio de cada respuesta escribí exactamente una etiqueta entre estas cinco: "
    "[EMOCION:feliz], [EMOCION:pensando], [EMOCION:sorprendida], [EMOCION:triste] o [EMOCION:enojada]."
)

EMOCIONES = ("feliz", "pensando", "sorprendida", "triste", "enojada")

if "chat_amable" not in st.session_state:
    st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
if "ultimo_audio" not in st.session_state:
    st.session_state["ultimo_audio"] = None
if "hablar_pendiente" not in st.session_state:
    st.session_state["hablar_pendiente"] = ""
if "emocion_actual" not in st.session_state:
    st.session_state["emocion_actual"] = "feliz"


def separar_emocion(texto):
    bruto = str(texto or "")
    match = re.match(r"^\s*\[EMOCION:\s*([a-z]+)\s*\]\s*", bruto, flags=re.I)
    if match and match.group(1).lower() in EMOCIONES:
        return match.group(1).lower(), bruto[match.end():].strip()
    return "feliz", bruto.strip()


def mostrar_cara_verity(texto=None, emocion="feliz"):
    emo = emocion if emocion in EMOCIONES else "feliz"
    partes = [
        '<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:126px;">',
        '<svg id="cara" width="100" height="100" viewBox="0 0 100 100">',
        "<defs>",
        '<radialGradient id="brilloAzul" cx="35%" cy="30%" r="70%">',
        '<stop offset="0%" stop-color="#64b5f6"/>',
        '<stop offset="55%" stop-color="#1e88e5"/>',
        '<stop offset="100%" stop-color="#0d47a1"/>',
        "</radialGradient>",
        "</defs>",
        '<circle cx="50" cy="50" r="46" fill="url(#brilloAzul)"/>',
        '<line id="cejaIzq" x1="25" y1="24" x2="43" y2="24" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" opacity="0"/>',
        '<line id="cejaDer" x1="57" y1="24" x2="75" y2="24" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" opacity="0"/>',
        '<ellipse id="ojoIzq" cx="35" cy="40" rx="6" ry="11" fill="#ffffff"/>',
        '<ellipse id="ojoDer" cx="65" cy="40" rx="6" ry="11" fill="#ffffff"/>',
        '<path id="bocaLinea" d="M 26 58 Q 50 84 74 58" stroke="#ffffff" stroke-width="6" stroke-linecap="round" fill="none"/>',
        '<ellipse id="bocaHabla" cx="50" cy="66" rx="14" ry="5" fill="#ffffff" opacity="0"/>',
        "</svg>",
        '<span id="etiquetaEmo" style="font-family:sans-serif;font-size:12px;color:#64b5f6;margin-top:2px;"></span>',
        "</div>",
        "<style>#cara.hablando{filter:drop-shadow(0 0 12px #42a5f5);}</style>",
        "<script>",
        "(function () {",
        "  const frase = " + (json.dumps(texto) if texto else "null") + ";",
        "  const emocion = " + json.dumps(emo) + ";",
        '  const cara = document.getElementById("cara");',
        '  const cejaIzq = document.getElementById("cejaIzq");',
        '  const cejaDer = document.getElementById("cejaDer");',
        '  const ojoIzq = document.getElementById("ojoIzq");',
        '  const ojoDer = document.getElementById("ojoDer");',
        '  const bocaLinea = document.getElementById("bocaLinea");',
        '  const bocaHabla = document.getElementById("bocaHabla");',
        '  const etiqueta = document.getElementById("etiquetaEmo");',
        "  const gestos = {",
        '    feliz: { op: 0, ci:, cd:, rx: 6, ry: 11, d: "M 26 58 Q 50 84 74 58", n: "Feliz" },',
        '    pensando: { op: 1, ci:, cd:, rx: 6, ry: 7.5, d: "M 34 66 Q 50 63 66 66", n: "Pensando" },',
        '    sorprendida: { op: 1, ci:, cd:, rx: 7.5, ry: 12.5, d: "M 42 66 A 8 9 0 1 0 58 66 A 8 9 0 1 0 42 66", n: "Sorprendida" },',
        '    triste: { op: 1, ci:, cd:, rx: 6, ry: 8.5, d: "M 30 74 Q 50 56 70 74", n: "Triste" },',
        '    enojada: { op: 1, ci:, cd:, rx: 6, ry: 6.5, d: "M 30 71 Q 50 59 70 71", n: "Enojada" }',
        "  };",
        "  const g = gestos[emocion] || gestos.feliz;",
        '  cejaIzq.setAttribute("opacity", g.op);',
        '  cejaDer.setAttribute("opacity", g.op);',
        '  ["x1", "y1", "x2", "y2"].forEach(function (k, i) {',
        "    cejaIzq.setAttribute(k, g.ci[i]);",
        "    cejaDer.setAttribute(k, g.cd[i]);",
        "  });",
        '  ojoIzq.setAttribute("rx", g.rx);',
        '  ojoIzq.setAttribute("ry", g.ry);',
        '  ojoDer.setAttribute("rx", g.rx);',
        '  ojoDer.setAttribute("ry", g.ry);',
        '  bocaLinea.setAttribute("d", g.d);',
        "  etiqueta.textContent = g.n;",
        "  if (!frase) return;",
        "  let reloj = null;",
        "  function prender() {",
        '    cara.classList.add("hablando");',
        '    bocaLinea.setAttribute("opacity", "0");',
        '    bocaHabla.setAttribute("opacity", "1");',
        "    if (!reloj) {",
        "      let abierta = false;",
        "      reloj = setInterval(function () {",
        "        abierta = !abierta;",
        '        bocaHabla.setAttribute("ry", abierta ? "13" : "3");',
        '        bocaHabla.setAttribute("rx", abierta ? "11" : "15");',
        "      }, 145);",
        "    }",
        "  }",
        "  function apagar() {",
        '    cara.classList.remove("hablando");',
        "    if (reloj) { clearInterval(reloj); reloj = null; }",
        '    bocaHabla.setAttribute("opacity", "0");',
        '    bocaLinea.setAttribute("opacity", "1");',
        "  }",
        "  try {",
        "    const s = window.parent.speechSynthesis || window.speechSynthesis;",
        "    s.cancel();",
        "    const u = new SpeechSynthesisUtterance(frase);",
        '    const voces = s.getVoices ? s.getVoices() : [];',
        '    const elegida = voces.find(function (v) { return /es/i.test(v.lang) && /google|sabina|helena|paloma|elena/i.test(v.name); }) || voces.find(function (v) { return /es/i.test(v.lang); });',
        "    if (elegida) u.voice = elegida;",
        '    u.lang = "es-AR";',
        "    u.pitch = 1.32;",
        "    u.rate = 1.08;",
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
    components.html("\n".join(partes), height=130)


def limpiar_para_voz(texto):
    _, sin_emo = separar_emocion(texto)
    limpio = re.sub(r"```.*?```", "Te dejé el código listo en pantalla.", sin_emo, flags=re.S)
    limpio = re.sub(r"[#*_`>]", "", limpio).strip()
    return limpio[:1200]


col_reset, col_live = st.columns(2)
with col_reset:
    if st.button("Reiniciar chat"):
        st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
        st.session_state["ultimo_audio"] = None
        st.session_state["hablar_pendiente"] = ""
        st.session_state["emocion_actual"] = "feliz"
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
            emo_msg, texto = separar_emocion(contenido)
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
                st.session_state["emocion_actual"] = emo_msg
                

import base64
import json
import re
import streamlit as st
import streamlit.components.v1 as components
import groq

icono_ia = "🤖"
st.set_page_config(page_title="Mi IA", page_icon=icono_ia)
st.title(f"{icono_ia} Mi IA")

cli = groq.Groq(api_key=st.secrets["GROQ_API_KEY"])

instrucciones = (
    "Respondé siempre de forma amable, cálida, respetuosa y muy clara, en el mismo idioma que use la persona. "
    "No uses sarcasmo, ironía ni tono estilo Grok. "
    "Ayudá con todo lo que te pidan de manera práctica y paso a paso. "
    "Cuando te pidan crear un videojuego o una app web interactiva, entregá un único bloque ```html completo y "
    "autocontenido (con CSS y JavaScript adentro) listo para jugar en el navegador."
)

if "chat_amable" not in st.session_state:
    st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
if "ultimo_audio" not in st.session_state:
    st.session_state["ultimo_audio"] = None
if "hablar_pendiente" not in st.session_state:
    st.session_state["hablar_pendiente"] = ""

def hablar_en_navegador(texto):
    limpio = re.sub(r"```.*?```", "Te dejé el código listo en pantalla.", texto, flags=re.S)
    limpio = re.sub(r"[#*_`>]", "", limpio).strip()
    if not limpio:
        return
    texto_js = json.dumps(limpio[:1200])
    components.html(
        f"""
        <script>
        try {{
          const s = window.parent.speechSynthesis || window.speechSynthesis;
          s.cancel();
          const u = new SpeechSynthesisUtterance({texto_js});
          u.lang = "es-AR";
          u.rate = 1.0;
          s.speak(u);
        }} catch (e) {{}}
        </script>
        """,
        height=0,
    )

col_reset, col_live = st.columns(2)
with col_reset:
    if st.button("Reiniciar chat"):
        st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
        st.session_state["ultimo_audio"] = None
        st.session_state["hablar_pendiente"] = ""
        st.rerun()
with col_live:
    modo_live = st.toggle("Modo Live (la IA habla)", value=True)

if st.session_state["hablar_pendiente"]:
    pendiente = st.session_state["hablar_pendiente"]
    st.session_state["hablar_pendiente"] = ""
    if modo_live:
        hablar_en_navegador(pendiente)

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
            texto = str(contenido or "")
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
                hablar_en_navegador(texto)
        else:
            st.write(str(contenido or ""))

if modo_live:
    st.caption("Modo Live activo: grabá tu voz, tocá detener y te contesta hablando.")
    audio = st.audio_input("Hablar en Live", key="live_mic")
    foto_subida = st.file_uploader("Mandar una foto", type=["png", "jpg", "jpeg", "webp"])
else:
    col_voz, col_foto = st.columns(2)
    with col_voz:
        audio = st.audio_input("Grabar mensaje de voz")
    with col_foto:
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
            mensajes.append({"role": "assistant", "content": respuesta})
            if modo_live:
                st.session_state["hablar_pendiente"] = respuesta
        except Exception as err:
            mensajes.pop()
            st.error(f"Ocurrió un problema ({type(err).__name__}): {err}")
        else:
            st.rerun()

import streamlit as st, streamlit.components.v1 as comp, groq
orb_html = '<div id="orb" style="width:44px;height:44px;border-radius:50%;background:#1e88e5"></div><style>.talk{animation:p .7s infinite alternate}@keyframes p{to{transform:scale(1.25);box-shadow:0 0 18px #42a5f5}}</style>'
def decir(txt):
    comp.html(f"{orb_html}<script>const o=document.getElementById('orb'),s=window.parent.speechSynthesis;s.cancel();const u=new SpeechSynthesisUtterance({txt!r});u.lang='es-AR';u.onstart=()=>o.classList.add('talk');u.onend=()=>o.classList.remove('talk');s.speak(u)</script>", height=68)
comp.html(orb_html, height=64)
st.title("Mi IA")

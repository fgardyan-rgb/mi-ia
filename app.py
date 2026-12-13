import os
import urllib.parse
import streamlit as st
import groq

foto = "foto.png" if os.path.exists("foto.png") else None
st.set_page_config(page_title="Mi IA", page_icon=foto)

if foto:
    st.image(foto, width=90)
st.title("Mi IA")

cli = groq.Groq(api_key=st.secrets["GROQ_API_KEY"])
poll_key = st.secrets.get("POLLINATIONS_API_KEY", os.getenv("POLLINATIONS_API_KEY", ""))

guia = (
    "Hablá en español claro, ágil y honesto: organizá ideas con pasos breves y ejemplos útiles, sin relleno. "
    "Cuando sume valor, incluí links reales que conozcas en formato [texto](https://...). "
    "Si el usuario pide crear una foto o imagen, agregá la línea IMAGEN: descripcion corta en ingles. "
    "Si el usuario pide crear un video con IA, agregá la línea VIDEOGEN: descripcion corta en ingles. "
    "Al final agregá siempre estas dos líneas:\n"
    "VIDEO: tema corto para buscar en YouTube\n"
    "OPCIONES: pregunta corta 1 | pregunta corta 2 | pregunta corta 3"
)

msgs = st.session_state.setdefault("msgs", [{"role": "system", "content": guia}])
pendiente = st.session_state.pop("pendiente", None)

def separar(texto):
    cuerpo, video_yt, img_prompt, vid_prompt, opciones = [], "", "", "", []
    for linea in texto.splitlines():
        limpia = linea.strip()
        if limpia.startswith("IMAGEN:"):
            img_prompt = limpia.split(":", 1)[1].strip()
        elif limpia.startswith("VIDEOGEN:"):
            vid_prompt = limpia.split(":", 1)[1].strip()
        elif limpia.startswith("VIDEO:"):
            video_yt = limpia.split(":", 1)[1].strip()
        elif limpia.startswith("OPCIONES:"):
            opciones = [x.strip() for x in limpia.split(":", 1)[1].split("|") if x.strip()][:3]
        else:
            cuerpo.append(linea)
    return "\n".join(cuerpo).strip(), video_yt, img_prompt, vid_prompt, opciones

def url_pollinations(tipo, prompt):
    base = f"https://gen.pollinations.ai/{tipo}/{urllib.parse.quote(prompt)}"
    if poll_key:
        return f"{base}?key={urllib.parse.quote(poll_key)}"
    return base

for i, m in enumerate(msgs[1:]):
    avatar = foto if m["role"] == "assistant" else None
    with st.chat_message(m["role"], avatar=avatar):
        if m["role"] == "assistant":
            cuerpo, video_yt, img_prompt, vid_prompt, opciones = separar(m["content"])
            st.markdown(f"<span style='color:red'>{cuerpo}</span>", unsafe_allow_html=True)
            if img_prompt:
                st.image(url_pollinations("image", img_prompt), caption=img_prompt)
            if vid_prompt:
                if poll_key:
                    st.video(url_pollinations("video", vid_prompt))
                else:
                    st.info("Para generar video con IA agregá POLLINATIONS_API_KEY en Secrets de Streamlit.")
            if video_yt:
                url_yt = "https://youtube.com" + urllib.parse.quote_plus(video_yt)
                st.markdown(f"Video relacionado: [{video_yt} en YouTube]({url_yt})")
            if opciones and i == len(msgs) - 2:
                cols = st.columns(len(opciones))
                for col, op in zip(cols, opciones):
                    if col.button(op, key=f"op_{i}_{op}"):
                        st.session_state["pendiente"] = op
                        st.rerun()
        else:
            st.write(m["content"])

q = pendiente or st.chat_input("Preguntá o pedí una foto o video con IA")
if q:
    msgs.append({"role": "user", "content": q})
    try:
        res = cli.chat.completions.create(model="openai/gpt-oss-20b", messages=msgs, temperature=0.6)
        ans = (res.choices[0].message.content or "").strip() or "No recibí texto del modelo. Probá reformular la pregunta."
        msgs.append({"role": "assistant", "content": ans})
    except Exception as err:
        msgs.pop()
        st.error(f"No se pudo responder ahora ({type(err).__name__}): {err}")
    else:
        st.rerun()

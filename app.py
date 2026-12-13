mport os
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
    "Hablá en español con tono cool, afilado, directo y un toque de humor seco estilo Grok, sin sermonear ni sonar robótico. "
    "Concentrate de lleno en la situación exacta que te plantea el usuario: leé el contexto, señalá lo que importa de verdad, "
    "compará ángulos o pros y contras con datos concretos, pasos accionables y ejemplos reales. "
    "Entregá respuestas completas y cargadas de información útil (sin relleno vacío ni frases de cortesía). "
    "Si algo es una mala idea o falta un dato clave, decilo sin filtro pero ayudando a resolverlo. "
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
    base = f"https://pollinations.ai{tipo}/{urllib.parse.quote(prompt)}"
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

q = pendiente or st.chat_input("Contame la situación o pedí una foto o video con IA")
if q:
    msgs.append({"role": "user", "content": q})
    try:
        res = cli.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=msgs,
            temperature=0.75,
            max_completion_tokens=2048,
        )
        ans = (res.choices[0].message.content or "").strip() or "No recibí texto del modelo. Probá reformular la pregunta."
        msgs.append({"role": "assistant", "content": ans})
    except Exception as err:
        msgs.pop()
        st.error(f"No se pudo responder ahora ({type(err).__name__}): {err}")
    else:
        st.rerun()       
import os, re, urllib.parse as u, streamlit as st, streamlit.components.v1 as v, groq
sdk, pk = groq.Groq(api_key=st.secrets["GROQ_API_KEY"]), st.secrets.get("POLLINATIONS_API_KEY", "")
os.path.exists("foto.png") and st.image("foto.png", width=90)
log = st.session_state.setdefault("log", [{"role": "system", "content": "Contestá en el idioma del mensaje con tono agudo. Juegos: bloque html único; fotos: IMAGEN: prompt inglés; videos: VIDEOGEN: prompt inglés; cerrá con VIDEO: tema y OPCIONES: a | b | c."}])
for n, item in enumerate(log[1:]): st.chat_message(item["role"]).markdown(f"<span style='color:red'>{item.get('content','')}</span>" if item["role"] == "assistant" else item.get("content", ""), unsafe_allow_html=True)
if ask := st.chat_input("Escribí tu mensaje"): log += [{"role": "user", "content": ask}, {"role": "assistant", "content": sdk.chat.completions.create(model="openai/gpt-oss-20b", messages=log + [{"role": "user", "content": ask}], temperature=0.75, max_completion_tokens=4096).choices[0].message.content or ""}]; st.rerun()
    


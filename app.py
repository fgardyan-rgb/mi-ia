import re
import streamlit as st
import streamlit.components.v1 as components
import groq

st.set_page_config(page_title="Mi IA")
st.title("Mi IA")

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

if st.button("Reiniciar chat"):
    st.session_state["chat_amable"] = [{"role": "system", "content": instrucciones}]
    st.rerun()

mensajes = st.session_state["chat_amable"]

for idx, m in enumerate(mensajes[1:]):
    contenido = str(m.get("content") or "")
    with st.chat_message(m["role"]):
        if m["role"] == "assistant":
            juego = re.search(r"```html\s*(.*?)```", contenido, re.S)
            if juego:
                codigo_html = juego.group(1).strip()
                texto_sin_codigo = re.sub(r"```html\s*.*?```", "", contenido, flags=re.S).strip()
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
                st.write(contenido)
        else:
            st.write(contenido)

pedido = st.chat_input("Escribí tu mensaje o pedí un videojuego")
if pedido:
    mensajes.append({"role": "user", "content": pedido})
    try:
        res = cli.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=mensajes,
            temperature=0.6,
            max_completion_tokens=4096,
        )
        texto = (res.choices[0].message.content or "").strip() or "No recibí respuesta. Probá escribirlo de otra forma."
        mensajes.append({"role": "assistant", "content": texto})
    except Exception as err:
        mensajes.pop()
        st.error(f"Ocurrió un problema ({type(err).__name__}): {err}")
    else:
        st.rerun()

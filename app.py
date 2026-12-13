import os
import streamlit as st
from groq import Groq

client = Groq(api_key=st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY")))

instrucciones = (
    "Respondé siempre en español, de forma directa, honesta y sin rodeos. "
    "Concentrate únicamente en contestar lo que se te pregunta, sin frases de relleno, "
    "sin halagos ni preguntas al final. Si algo tiene puntos flojos, no tiene solución fácil "
    "o no sabés un dato, decilo con total sinceridad."
)

if "historial" not in st.session_state:
    st.session_state.historial = []

for turno in st.session_state.historial:
    with st.chat_message(turno["role"]):
        if turno["role"] == "assistant":
            st.markdown(f"<span style='color:red'>{turno['content']}</span>", unsafe_allow_html=True)
        else:
            st.write(turno["content"])

mensaje = st.chat_input("Escribí tu mensaje")
if mensaje:
    st.session_state.historial.append({"role": "user", "content": mensaje})
    with st.chat_message("user"):
        st.write(mensaje)
    mensajes = [{"role": "system", "content": instrucciones}] + st.session_state.historial
    respuesta = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=mensajes,
    )
    texto = respuesta.choices[0].message.content
    st.session_state.historial.append({"role": "assistant", "content": texto})
    with st.chat_message("assistant"):
        st.markdown(f"<span style='color:red'>{texto}</span>", unsafe_allow_html=True)

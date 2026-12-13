import urllib.parse
import streamlit as st
import groq

cli = groq.Groq(api_key=st.secrets["GROQ_API_KEY"])
guia = (
    "Hablá en español claro, ágil y honesto: organizá ideas con pasos breves y ejemplos útiles, sin relleno. "
    "Cuando sume valor, incluí links reales que conozcas en formato [texto](https://...). "
    "Al final agregá exactamente estas dos líneas:\n"
    "VIDEO: tema corto para buscar en YouTube\n"
    "OPCIONES: pregunta corta 1 | pregunta corta 2 | pregunta corta 3"
)

msgs = st.session_state.setdefault("msgs", [{"role": "system", "content": guia}])
pendiente = st.session_state.pop("pendiente", None)

def separar(texto):
    cuerpo, video, opciones = [], "", []
    for linea in texto.splitlines():
        limpia = linea.strip()
        if limpia.startswith("VIDEO:"):
            video = limpia.split(":", 1)[1].strip()
        elif limpia.startswith("OPCIONES:"):
            opciones = [x.strip() for x in limpia.split(":", 1)[1].split("|") if x.strip()][:3]
        else:
            cuerpo.append(linea)
    return "\n".join(cuerpo).strip(), video, opciones

for i, m in enumerate(msgs[1:]):
    with st.chat_message(m["role"]):
        if m["role"] == "assistant":
            cuerpo, video, opciones = separar(m["content"])
            st.markdown(f"<span style='color:red'>{cuerpo}</span>", unsafe_allow_html=True)
            if video:
                url = "https://youtube.com" + urllib.parse.quote_plus(video)
                st.markdown(f"Video relacionado: [{video} en YouTube]({url})")
            if opciones and i == len(msgs) - 2:
                cols = st.columns(len(opciones))
                for col, op in zip(cols, opciones):
                    if col.button(op, key=f"op_{i}_{op}"):
                        st.session_state["pendiente"] = op
                        st.rerun()
        else:
            st.write(m["content"])

q = pendiente or st.chat_input("Preguntá lo que necesites")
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
      

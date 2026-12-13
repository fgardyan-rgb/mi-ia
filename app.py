
import re, streamlit as w, streamlit.components.v1 as emb, groq as gq
engine = gq.Groq(api_key=w.secrets["GROQ_API_KEY"])
prompt_sys = "Contestá en el idioma del usuario con humor seco estilo Grok. Juegos en un bloque ```html único; fotos con PIC: texto en inglés; videos con CLIP: texto en inglés."
history = w.session_state.setdefault("history", [{"role": "system", "content": prompt_sys}])
for row in history[1:]:
    safe_txt = str(row.get("content") or "")
    hit = re.search(r"```html(.*?)```", safe_txt, re.S)
    emb.html(hit.group(1), height=440, scrolling=True) if hit else w.chat_message(row["role"]).markdown(f"<font color='red'>{safe_txt}</font>" if row["role"] == "assistant" else safe_txt, unsafe_allow_html=True)

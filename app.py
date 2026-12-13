", "content": ai.chat.completions.create(model="openai/gpt-oss-20b", messages=mem, temperature=0.75, max_completion_tokens=4096).choices[0].message.content or ""}); ui.rerun()
import os, re, urllib.parse as u, streamlit as st, streamlit.components.v1 as web, groq
k_groq, k_poll = st.secrets["GROQ_API_KEY"], st.secrets.get("POLLINATIONS_API_KEY", "")
api, img_ok = groq.Groq(api_key=k_groq), os.path.exists("foto.png")
regla = "Usá el idioma del usuario con tono irónico estilo Grok y datos útiles. Foto: IMG_PROMPT: texto en inglés. Video: VID_PROMPT: texto en inglés. Juego: bloque html único. Cerrá con YT_TEMA: tema y SEGUIR: op1 | op2 | op3."
chat = st.session_state.setdefault("hist_ok", [{"role": "system", "content": regla}])
if q := st.chat_input("Escribí acá"): chat += [{"role": "user", "content": q}, {"role": "assistant", "content": api.chat.completions.create(model="openai/gpt-oss-20b", messages=chat + [{"role": "user", "content": q}], temperature=0.75, max_completion_tokens=4096).choices[0].message.content or ""}]; st.rerun()

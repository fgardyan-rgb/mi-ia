import os, re, urllib.parse as up, streamlit as ui, streamlit.components.v1 as emb, groq as gq
pic = "foto.png" if os.path.exists("foto.png") else None; pic and ui.image(pic, width=85)
bot, pk = gq.Groq(api_key=ui.secrets["GROQ_API_KEY"]), ui.secrets.get("POLLINATIONS_API_KEY", "")
log = ui.session_state.setdefault("chat_v2", [{"role": "system", "content": "Respondé en el idioma del usuario con tono agudo estilo Grok. Juegos en un bloque ```html único; fotos con PIC: prompt en inglés; videos con CLIP: prompt en inglés; cerrá con YT: tema y BTN: a | b | c."}])
for k, entry in enumerate(log[1:]): (body := str(entry.get("content") or "")) and ui.chat_message(entry["role"]).markdown(f"<font color='crimson'>{body}</font>" if entry["role"] == "assistant" else body, unsafe_allow_html=True)
if ask := ui.chat_input("Escribí acá o pedí un juego, foto o video"): log.append({"role": "user", "content": ask}); log.append({"role": "assistant", "content": (bot.chat.completions.create(model="openai/gpt-oss-20b", messages=log, temperature=0.75, max_completion_tokens=4096).choices[0].message.content or "")}); ui.rerun()
    

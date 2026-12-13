import os, re, urllib.parse as up, streamlit as ui, streamlit.components.v1 as emb, groq as sdk
cfg = "Contestá en el idioma del usuario con tono cool estilo Grok y detalle real. Juego: bloque html único; foto: FOTO_AI: prompt inglés; video: CLIP_AI: prompt inglés; cerrá con BUSCAR_YT: tema y SUG: a | b | c."
ai, pk = sdk.Groq(api_key=ui.secrets["GROQ_API_KEY"]), ui.secrets.get("POLLINATIONS_API_KEY", "")
mem = ui.session_state.setdefault("charla", [{"role": "system", "content": cfg}])
ui.button("Nuevo chat") and (ui.session_state.update(charla=[{"role": "system", "content": cfg}]) or ui.rerun())
if entrada := ui.chat_input("Escribí en cualquier idioma"): mem.append({"role": "user", "content": entrada}); mem.append({"role": "assistant", "content": ai.chat.completions.create(model="openai/gpt-oss-20b", messages=mem, temperature=0.75, max_completion_tokens=4096).choices[0].message.content or ""}); ui.rerun()

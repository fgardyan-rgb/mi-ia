mport streamlit as app, streamlit.components.v1 as frame, groq as client_lib
srv = client_lib.Groq(api_key=app.secrets["GROQ_API_KEY"])
turns = app.session_state.setdefault("turns", [{"role": "system", "content": "Contestá en el idioma del usuario con tono ágil estilo Grok. Juegos en un bloque ```html único; fotos con PIC: texto en inglés; videos con CLIP: texto en inglés; cerrá con YT: tema y BTN: a | b | c."}])
for idx, row in enumerate(turns[1:]):
    with app.chat_message(row["role"]): app.markdown(f"<span style='color:red'>{row['content']}</span>" if row["role"] == "assistant" else row["content"], unsafe_allow_html=True)
if prompt := app.chat_input("Escribí acá o pedí un juego, foto o video"): turns += [{"role": "user", "content": prompt}, {"role": "assistant", "content": srv.chat.completions.create(model="openai/gpt-oss-20b", messages=turns + [{"role": "user", "content": prompt}], max_completion_tokens=4096).choices[0].message.content or ""}]; app.rerun()
    

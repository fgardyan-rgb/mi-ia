import re, urllib.parse as up, streamlit as ui, streamlit.components.v1 as box, groq as sdk
api, pk = sdk.Groq(api_key=ui.secrets["GROQ_API_KEY"]), ui.secrets.get("POLLINATIONS_API_KEY", "")
cfg = "Respondé en el idioma del mensaje, tono agudo. Juego: bloque ```html único. Foto: PIC: prompt en inglés. Video: CLIP: prompt en inglés."
chat = ui.session_state.setdefault("chat", [{"role": "system", "content": cfg}])
if ask := ui.chat_input("Pedí un juego, foto o video"): chat += [{"role": "user", "content": ask}, {"role": "assistant", "content": api.chat.completions.create(model="openai/gpt-oss-20b", messages=chat + [{"role": "user", "content": ask}], max_completion_tokens=4096).choices[0].message.content}]; ui.rerun()
for item in chat[1:]: (m := re.search(r"```html(.*?)```", item["content"], re.S)) and box.html(m.group(1), height=440) or ui.chat_message(item["role"]).markdown(f"<font color='crimson'>{item['content']}</font>" if item["role"] == "assistant" else item["content"], unsafe_allow_html=True)

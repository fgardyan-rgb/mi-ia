import streamlit as st, groq
cli = groq.Groq(api_key=st.secrets["GROQ_API_KEY"])
guia = "Hablá en español claro, ágil y honesto: organizá ideas con pasos breves y ejemplos útiles, sin relleno."
msgs = st.session_state.setdefault("msgs", [{"role": "system", "content": guia}])
for m in msgs[1:]: st.chat_message(m["role"]).markdown(f"<span style='color:red'>{m['content']}</span>" if m["role"] == "assistant" else m["content"], unsafe_allow_html=True)
if q := st.chat_input("Preguntá lo que necesites"): msgs.append({"role": "user", "content": q}); msgs.append({"role": "assistant", "content": cli.chat.completions.create(model="openai/gpt-oss-20b", messages=msgs, temperature=0.6).choices[0].message.content}); st.rerun()

import streamlit as st, groq
cli = groq.Groq(api_key=st.secrets["GROQ_API_KEY"])
hist = st.session_state.setdefault("ok_chat", [{"role": "system", "content": "Respondé en el idioma del usuario con tono cool estilo Grok."}])
for m in hist[1:]: st.chat_message(m["role"]).markdown(f"<span style='color:red'>{m['content']}</span>" if m["role"] == "assistant" else m["content"], unsafe_allow_html=True)
if p := st.chat_input("Escribí acá"): hist.append({"role": "user", "content": p}); hist.append({"role": "assistant", "content": cli.chat.completions.create(model="openai/gpt-oss-20b", messages=hist, temperature=0.75, max_completion_tokens=4096).choices[0].message.content or ""}); st.rerun()
  

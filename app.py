import streamlit as web, groq as g
srv = g.Groq(api_key=web.secrets["GROQ_API_KEY"])
log = web.session_state.setdefault("log", [{"role": "system", "content": "Hablá en español directo y franco, sin adornos ni repreguntas."}])
for item in log[1:]:
    web.chat_message(item["role"]).markdown(f"<font color='crimson'>{item['content']}</font>" if item["role"] == "assistant" else item["content"], unsafe_allow_html=True)
if ask := web.chat_input("Escribí acá"):
    log += [{"role": "user", "content": ask}]
    ans = srv.chat.completions.create(model="openai/gpt-oss-120b", messages=log).choices[0].message.content
    log += [{"role": "assistant", "content": ans}]; web.rerun()




import streamlit as web, groq as g

srv = g.Groq(api_key=web.secrets["GROQ_API_KEY"])
log = web.session_state.setdefault(
    "log",
    [{"role": "system", "content": "Hablá en español directo y franco, sin adornos ni repreguntas."}],
)

for item in log[1:]:
    txt = f"<span style='color:crimson'>{item['content']}</span>" if item["role"] == "assistant" else item["content"]
    web.chat_message(item["role"]).markdown(txt, unsafe_allow_html=True)

if ask := web.chat_input("Escribí acá"):
    log.append({"role": "user", "content": ask})
    try:
        res = srv.chat.completions.create(model="openai/gpt-oss-20b", messages=log)
        ans = res.choices[0].message.content or ""
        log.append({"role": "assistant", "content": ans})
        web.rerun()
    except Exception as err:
        log.pop()
        web.error(str(err))
        

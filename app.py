import streamlit as st, streamlit.components.v1 as comp, groq
orb_html = '<div id="orb" style="width:44px;height:44px;border-radius:50%;background:#1e88e5"></div><style>.talk{animation:p .7s infinite alternate}@keyframes p{to{transform:scale(1.25);box-shadow:0 0 18px #42a5f5}}</style>'
def decir(txt):
    comp.html(f"{orb_html}<script>const o=document.getElementById('orb'),s=window.parent.speechSynthesis;s.cancel();const u=new SpeechSynthesisUtterance({txt!r});u.lang='es-AR';u.onstart=()=>o.classList.add('talk');u.onend=()=>o.classList.remove('talk');s.speak(u)</script>", height=68)
comp.html(orb_html, height=64)
st.title("Mi IA")

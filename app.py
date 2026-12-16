import streamlit as web, streamlit.components.v1 as box, groq as sdk
api = sdk.Groq(api_key=web.secrets["GROQ_API_KEY"])
regla = "Respondé amable en el idioma del usuario y abrí con [GESTO:leve], [GESTO:enorme], [GESTO:seria] o [GESTO:hueca]."
mem = web.session_state.setdefault("sala", [{"role": "system", "content": regla}])
gesto = web.session_state.get("gesto", "leve")
box.html(f"<canvas id='c' width='44' height='44' style='width:116px;height:116px;image-rendering:pixelated'></canvas><script>const x=c.getContext('2d');x.fillStyle='{('#9c8438' if gesto=='hueca' else '#ecf238')}';x.beginPath();x.arc(22,22,20,0,7);x.fill();</script>", height=124)

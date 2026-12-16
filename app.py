import base64 as b, json as j, re as r, streamlit as s, streamlit.components.v1 as v, groq as g
ico = "data:image/svg+xml;base64," + b.b64encode(b'<svg xmlns="http://w3.org" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="#eef442"/><ellipse cx="35" cy="41" rx="5" ry="9" fill="#141414"/><ellipse cx="65" cy="41" rx="5" ry="9" fill="#141414"/><path d="M30 60Q50 79 70 60" stroke="#141414" stroke-width="5" fill="none"/></svg>').decode()
s.set_page_config(page_title="Mi IA", page_icon=ico); s.title("Mi IA"); client = g.Groq(api_key=s.secrets["GROQ_API_KEY"])
sys_msg = "Hablá amable y claro en el idioma del usuario, sin sarcasmo. Juegos en un bloque html único. Abrí cada respuesta con [CARA:leve], [CARA:enorme], [CARA:seria] o [CARA:hueca]."
hist = s.session_state.setdefault("sala_amable", [{"role": "system", "content": sys_msg}])
face = s.session_state.setdefault("rostro", "leve")

import base64 as b64, json, re, urllib.parse as up
import streamlit as web, streamlit.components.v1 as view, groq as sdk
api = sdk.Groq(api_key=web.secrets["GROQ_API_KEY"])
regla = "Respondé amable y claro en el idioma del usuario. Juegos: un bloque html único."
mem = web.session_state.setdefault("sala_ok", [{"role": "system", "content": regla}])
clips = web.session_state.setdefault("clips_tt", [])

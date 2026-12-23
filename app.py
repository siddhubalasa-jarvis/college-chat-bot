import os
import pandas as pd
import streamlit as st
from groq import Groq

st.title("College FAQ Bot")

api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    st.error("GROQ_API_KEY is missing in Render environment variables.")
    st.stop()

client = Groq(api_key=api_key)
faqs = pd.read_csv("faqs.csv")

college = st.sidebar.text_input("College name (or city)", "Raghu Engineering College").strip()
if not college:
    st.info("Type a college name in the sidebar to start.")
    st.stop()

st.caption(f"Answering for {college}. Confirm fees and dates on the official website.")

data = faqs[faqs["college"].str.lower() == college.lower()]
context = "\n".join(f"Q: {r.question}\nA: {r.answer}" for _, r in data.iterrows())

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask about admissions, fees, hostel..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    system_prompt = (
        f"You are a helpful college FAQ assistant for {college}. "
        f"Answer clearly using the FAQ context below if relevant:\n\n{context}"
    )

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
        )
        answer = response.choices[0].message.content
    except Exception as e:
        answer = f"Could not get an answer. Check your API key or limit. ({e})"

    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)


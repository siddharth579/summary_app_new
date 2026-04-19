import streamlit as st
import requests

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="Gemini PDF Summary App", layout="wide")
st.title("Gemini PDF Summary App")

menu = st.sidebar.selectbox("Menu", ["Signup", "Login", "Summarize"])

# ---------------- SIGNUP ----------------
if menu == "Signup":
    st.subheader("Create Account")

    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Signup"):
        try:
            r = requests.post(
                API + "/signup",
                data={
                    "username": u,
                    "password": p
                }
            )

            if r.status_code == 200:
                st.success("Signup Successful")
                st.json(r.json())
            else:
                st.error("Signup Failed")
                st.text(r.text)

        except Exception as e:
            st.error(str(e))


# ---------------- LOGIN ----------------
if menu == "Login":
    st.subheader("Login")

    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Login"):
        try:
            r = requests.post(
                API + "/login",
                data={
                    "username": u,
                    "password": p
                }
            )

            if r.status_code == 200:
                token = r.json()["access_token"]
                st.session_state["token"] = token
                st.success("Login Successful")
            else:
                st.error("Login Failed")
                st.text(r.text)

        except Exception as e:
            st.error(str(e))


# ---------------- SUMMARIZE ----------------
if menu == "Summarize":
    st.subheader("Upload PDF & Generate Summary")

    if "token" not in st.session_state:
        st.warning("Please login first")
    else:
        file = st.file_uploader("Upload PDF", type=["pdf"])

        method = st.selectbox(
            "Method",
            ["map_reduce", "refine"]
        )

        max_tokens = st.slider(
            "Max Tokens",
            100,
            2000,
            300
        )

        if st.button("Generate Summary"):

            if file is None:
                st.warning("Please upload PDF")
            else:
                try:
                    headers = {
                        "Authorization": "Bearer " + st.session_state["token"]
                    }

                    files = {
                        "file": (
                            file.name,
                            file.getvalue(),
                            "application/pdf"
                        )
                    }

                    data = {
                        "method": method,
                        "max_tokens": max_tokens
                    }

                    with st.spinner("Generating summary..."):
                        r = requests.post(
                            API + "/summarize",
                            headers=headers,
                            files=files,
                            data=data
                        )

                    if r.status_code == 200:
                        result = r.json()
                        st.success("Summary Generated")
                        st.write(result["summary"])
                    else:
                        st.error("Failed")
                        st.text(r.text)

                except Exception as e:
                    st.error(str(e))
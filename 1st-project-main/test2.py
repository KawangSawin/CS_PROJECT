import streamlit as st
import mysql.connector
import time

# -------------------- Database --------------------
def build_connection():
    con = mysql.connector.connect(
        host="localhost",
        user="root",
        password="kawang123",   # your password
        database="kawang"       # your database
    )
    cursor = con.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_expenditure (
            name VARCHAR(60) NOT NULL,
            email VARCHAR(60) PRIMARY KEY,
            DAILY_EXPENDITURE FLOAT DEFAULT 0
        )
    """)
    return con

# -------------------- Session State --------------------
if "page" not in st.session_state:
    st.session_state.page = "main"

# -------------------- UI --------------------
st.set_page_config(page_title="YOUR DAILY EXPENDITURE", page_icon="🤑", layout="wide")
st.markdown("""
    <style>
        @media (max-width: 768px) { .big-title { font-size: 24px !important; } }
        @media (min-width: 769px) { .big-title { font-size: 40px !important; } }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='big-title'>THE EXPENSE RECORDER</h1>", unsafe_allow_html=True)

# -------------------- Main Page --------------------
if st.session_state.page == "main":
    st.write("This website helps you record your personal daily expenses.")
    st.warning("Don't use the same email twice!")

    col1, col2 = st.columns(2)

    # --- Signup ---
    with col1:
        st.subheader("Create Account")
        name = st.text_input("Name", key="signup_name")
        email = st.text_input("Email", key="signup_email")
        verify = st.checkbox("I am not a robot", key="signup_verify")

        if st.button("SAVE", key="signup_save"):
            if name and email and verify:
                try:
                    con = build_connection()
                    cursor = con.cursor()
                    cursor.execute(
                        "INSERT INTO daily_expenditure(name,email,DAILY_EXPENDITURE) VALUES (%s,%s,0)",
                        (name, email)
                    )
                    con.commit()
                    st.success("✅ Account created successfully!")
                    st.session_state.name = name
                    st.session_state.email = email
                    st.session_state.page = "summary"
                except mysql.connector.IntegrityError:
                    st.error("⚠️ Email already exists. Please use a different email.")
                finally:
                    cursor.close()
                    con.close()
            else:
                st.error("⚠️ Fill all fields and verify you're human!")

    # --- Login ---
    with col2:
        st.subheader("Login")
        name1 = st.text_input("Name", key="login_name")
        email1 = st.text_input("Email", key="login_email")

        if st.button("Login", key="login_button"):
            if name1 and email1:
                st.session_state.name1 = name1
                st.session_state.email1 = email1
                st.session_state.page = "summary1"
            else:
                st.error("⚠️ Fill all fields!")

# -------------------- Summary Pages --------------------
def show_summary(name, email):
    st.header(f"Hello, {name}")
    add = st.number_input("Enter your expenditure", key=f"add_{email}")
    if st.button("Add Expense", key=f"btn_{email}"):
        con = build_connection()
        cursor = con.cursor()
        cursor.execute(
            "UPDATE daily_expenditure SET DAILY_EXPENDITURE = DAILY_EXPENDITURE + %s WHERE email = %s",
            (add, email)
        )
        con.commit()
        cursor.execute(
            "SELECT DAILY_EXPENDITURE FROM daily_expenditure WHERE email = %s",
            (email,)
        )
        row = cursor.fetchone()
        if row:
            st.success(f"You have spent a grand total of ${row[0]:.2f}")
        else:
            st.error("Error fetching data.")
        cursor.close()
        con.close()

if st.session_state.page == "summary":
    show_summary(st.session_state.name, st.session_state.email)

if st.session_state.page == "summary1":
    show_summary(st.session_state.name1, st.session_state.email1)

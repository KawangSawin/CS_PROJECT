import mysql.connector
import streamlit as st

def get_connection():
    return mysql.connector.connect(
        host="localhost",      # MySQL server
        user="root",           # your username
        password="kawang123",  # your MySQL password
        database="kawang"      # your database
    )

# --- Streamlit UI ---
st.title("📌 Save User Data to MySQL")

name = st.text_input("Enter your name")
email = st.text_input("Enter your email")

if st.button("Save"):
    if name and email:
        db = get_connection()
        cursor = db.cursor()

        sql = "INSERT INTO users (name, email) VALUES (%s, %s)"
        cursor.execute(sql, (name, email))
        db.commit()

        st.success("✅ Data saved to MySQL successfully!")
        cursor.close()
        db.close()
    else:
        st.warning("⚠️ Please fill in all fields.")

# --- Show Data from Database ---
if st.button("Show All Users"):
    db = get_connection()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()

    st.write("### All Users in Database")
    for row in rows:
        st.write(row)

    cursor.close()
    db.close()

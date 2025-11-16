import streamlit as st
import mysql.connector
import time
from mysql.connector import Error

#building the mysql connection with a table
def build_connection():
    try:
        con = mysql.connector.connect(
            host="localhost",
            user="root",
            password="kawang123",   #use ur password
            database="kawang"       #use ur database (not mine)
        )
        cursor = con.cursor()
        cursor.execute("create table IF NOT EXISTS daily_expenditure (name varchar(60) NOT NULL,email varchar(60) PRIMARY KEY,DAILY_EXPENDITURE float default 0)")
        return con, cursor
    except Error as e:
        st.error(f"Database connection error: {e}")
        return None, None

#building a ui 4 our website
st.set_page_config(page_title="YOUR DAILY EXPENDATURE", page_icon="🤑", layout="wide")
st.markdown("""
    <style>
        @media (max-width: 768px) {
            .big-title {
                font-size: 24px !important;
            }
        }
        @media (min-width: 769px) {
            .big-title {
                font-size: 40px !important;
            }
        }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='big-title'>THE EXPENSE RECORDER</h1>", unsafe_allow_html=True)
if "page" not in st.session_state:
    st.session_state.page = "main"
if "user_data" not in st.session_state:
    st.session_state.user_data = {}

# Main page
if st.session_state.page == "main":
    with st.container():
        st.write("this website will help you to record your personal daily expenses")
        st.warning("Don't use same email or else there will be error")
    
    with st.container():
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("*To create your account")
            name = st.text_input("Enter your name here")
            email = st.text_input("Enter your email here")
            verify = st.checkbox("I am not a robot")
            
            if verify:
                with st.spinner("Verifying... 🔍"):   
                    time.sleep(2)
                st.success("✅ You are 100% human!")
                
            if col1.button("SAVE"):
                if name and email:
                    con, cursor = build_connection()
                    if con and cursor:
                        try:
                            sql = "insert into daily_expenditure(name,email,DAILY_EXPENDITURE) values(%s,%s,%s)"
                            values = (name, email, 0)
                            cursor.execute(sql, values)
                            con.commit()
                            st.success("✅ Data saved to MySQL successfully!")
                            st.session_state.user_data = {"name": name, "email": email}
                            st.session_state.page = "summary"
                        except Error as e:
                            if "Duplicate entry" in str(e):
                                st.error("❌ This email is already registered. Please use a different email.")
                            else:
                                st.error(f"Database error: {e}")
                        finally:
                            cursor.close()
                            con.close()
                else:
                    st.error("⚠️ Please fill in all fields.")
        
        with col2:
            st.subheader("*To login in your existing account")
            name1 = st.text_input("Enter your name")
            email1 = st.text_input("Enter your email")
            
            if col2.button("Login"):
                if name1 and email1:
                    con, cursor = build_connection()
                    if con and cursor:
                        try:
                            # Check if user exists
                            cursor.execute("SELECT name FROM daily_expenditure WHERE email = %s AND name = %s", 
                                        (email1, name1))
                            result = cursor.fetchone()
                            if result:
                                st.session_state.user_data = {"name": name1, "email": email1}
                                st.session_state.page = "summary1"
                            else:
                                col2.error("❌ User not found. Please check your credentials.")
                        except Error as e:
                            col2.error(f"Database error: {e}")
                        finally:
                            cursor.close()
                            con.close()
                else:
                    col2.error("⚠️ Please fill in all fields.")
    
    with st.container():
        if st.button("DAILY RESET"):
            con, cursor = build_connection()
            if con and cursor:
                try:
                    cursor.execute("update daily_expenditure set DAILY_EXPENDITURE = 0")
                    with st.spinner("resetting the daily expenditure"):
                        time.sleep(2)
                    st.success("RESET COMPLETE")
                    con.commit()
                except Error as e:
                    st.error(f"Database error: {e}")
                finally:
                    cursor.close()
                    con.close()

elif st.session_state.page == "summary":
    con, cursor = build_connection()
    if con and cursor:
        try:
            st.header(f"hello there {st.session_state.user_data['name']}")
            add = st.number_input("enter your expenditure!", min_value=0.0)
            
            if st.button("add expenses", key="add"):
                sql1 = "update daily_expenditure set DAILY_EXPENDITURE = DAILY_EXPENDITURE + %s where email = %s"
                values1 = (add, st.session_state.user_data['email'])
                cursor.execute(sql1, values1)
                con.commit()
                
                output = "select DAILY_EXPENDITURE from daily_expenditure where email = %s"
                values01 = (st.session_state.user_data['email'],)
                cursor.execute(output, values01)
                row = cursor.fetchone()
                
                if row:
                    st.success(f"you have spend a grand total of ${row[0]}")
                else:
                    st.error("Error")
            
            if st.button("Back to Main"):
                st.session_state.page = "main"
                st.rerun()
                
        except Error as e:
            st.error(f"Database error: {e}")
        finally:
            cursor.close()
            con.close()

elif st.session_state.page == "summary1":
    con, cursor = build_connection()
    if con and cursor:
        try:
            st.header(f"Welcome back {st.session_state.user_data['name']}")
            add = st.number_input("enter your expenditure!", min_value=0.0)
            
            if st.button("add expenses", key="add"):
                sql2 = "update daily_expenditure set DAILY_EXPENDITURE = DAILY_EXPENDITURE + %s where email = %s"
                values2 = (add, st.session_state.user_data['email'])
                cursor.execute(sql2, values2)
                con.commit()
                
                output = "select DAILY_EXPENDITURE from daily_expenditure where email = %s"
                values02 = (st.session_state.user_data['email'],)
                cursor.execute(output, values02)
                row2 = cursor.fetchone()
                
                if row2:
                    st.success(f"you have spend a grand total of ${row2[0]}")
                else:
                    st.error("Error")
            
            if st.button("Back to Main"):
                st.session_state.page = "main"
                st.rerun()
                
        except Error as e:
            st.error(f"Database error: {e}")
        finally:
            cursor.close()
            con.close()
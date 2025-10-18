import streamlit as st
import pandas as pd
import sqlite3

# Create or connect to SQLite database
def get_conn():
    return sqlite3.connect('employees.db')

# Initialize tables
def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY, name TEXT, department TEXT)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS performance (
        id INTEGER PRIMARY KEY, employee_id INTEGER, kpi_score INTEGER, review_date TEXT,
        FOREIGN KEY(employee_id) REFERENCES employees(id))''')
    
    conn.commit()
    conn.close()

init_db()

st.title("Employee Performance Dashboard")

# Sidebar: Add Employee
st.sidebar.header("Add New Employee")
name = st.sidebar.text_input("Name")
dept = st.sidebar.selectbox("Department", ["Sales", "Marketing", "Engineering", "HR"])
if st.sidebar.button("Add Employee"):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO employees (name, department) VALUES (?, ?)", (name, dept))
    conn.commit()
    conn.close()
    st.sidebar.success(f"Employee {name} added!")

# Sidebar: Add Performance
st.sidebar.header("Add Performance Record")
conn = get_conn()
employees = pd.read_sql("SELECT * FROM employees", conn)
conn.close()

if not employees.empty:
    selected_emp = st.sidebar.selectbox("Employee", employees['name'])
    kpi = st.sidebar.slider("KPI Score", 1, 100)
    date = st.sidebar.date_input("Review Date")
    if st.sidebar.button("Add Performance"):
        emp_id = employees[employees['name'] == selected_emp]['id'].values[0]
        conn = get_conn()
        c = conn.cursor()
        c.execute("INSERT INTO performance (employee_id, kpi_score, review_date) VALUES (?, ?, ?)",
                  (emp_id, kpi, str(date)))
        conn.commit()
        conn.close()
        st.sidebar.success(f"Performance added for {selected_emp}")
else:
    st.sidebar.info("Add employees first.")

# Display Performance Data
conn = get_conn()
query = '''SELECT p.id, e.name, e.department, p.kpi_score, p.review_date
           FROM performance p JOIN employees e ON p.employee_id = e.id'''
df = pd.read_sql(query, conn)
conn.close()

if df.empty:
    st.warning("No performance data yet.")
else:
    st.subheader("Performance Records")
    st.dataframe(df)

    st.subheader("Average KPI by Department")
    avg_kpi = df.groupby('department')['kpi_score'].mean()
    st.bar_chart(avg_kpi)

    st.subheader("KPI Trend Over Time")
    df['review_date'] = pd.to_datetime(df['review_date'])
    df_sorted = df.sort_values('review_date')
    st.line_chart(df_sorted.set_index('review_date')['kpi_score'])

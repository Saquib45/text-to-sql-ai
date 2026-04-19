import streamlit as st
import pandas as pd
import sqlalchemy
import ollama
import sqlite3
import chardet
# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Text to SQL AI", layout="wide")

# -------------------------------
# UI STYLE
# -------------------------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(to right, #0f2027, #203a43, #2c5364);
    color: white;
}

h1 {
    text-align: center;
    color: #00ffd5;
    font-size: 3rem;
}

[data-testid="stChatMessage"] {
    background-color: rgba(255,255,255,0.05);
    border-radius: 12px;
    padding: 10px;
}

section[data-testid="stSidebar"] {
    background-color: #111;
}

.stButton button {
    background-color: #00ffd5;
    color: black;
    border-radius: 8px;
    font-weight: bold;
}

code {
    color: #00ffd5 !important;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------
# HEADER
# -------------------------------
st.markdown("""
<h1>🧠 Text-to-SQL AI</h1>
<p style='text-align:center;color:gray;'>Ask anything → SQL → Results</p>
""", unsafe_allow_html=True)

# -------------------------------
# HISTORY
# -------------------------------
if "history" not in st.session_state:
    st.session_state.history = []

# -------------------------------
# SQL GENERATOR
# -------------------------------
def generate_sql(schema, question):
    prompt = f"""
You are an SQL expert.

Schema:
{schema}

Return ONLY SQL query.
No explanation, no ```.

Question:
{question}
"""

    response = ollama.chat(
        model="phi3",
        messages=[{"role": "user", "content": prompt}]
    )

    sql = response['message']['content']
    sql = sql.replace("```sql", "").replace("```", "").strip()

    if ";" in sql:
        sql = sql.split(";")[0] + ";"

    return sql

# -------------------------------
# SIDEBAR HISTORY
# -------------------------------
st.sidebar.markdown("## 🕘 History")

for h in reversed(st.session_state.history):
    st.sidebar.write("Q:", h["q"])
    st.sidebar.code(h["sql"])

# -------------------------------
# DB SELECTION
# -------------------------------
db_type = st.selectbox("Select Database", ["SQLite", "MySQL", "PostgreSQL"])

connection_string = ""

if db_type == "SQLite":
    connection_string = "sqlite:///students.db"

elif db_type == "MySQL":
    user = st.text_input("User")
    password = st.text_input("Password", type="password")
    host = st.text_input("Host", "localhost")
    db = st.text_input("Database")
    connection_string = f"mysql+pymysql://{user}:{password}@{host}/{db}"

elif db_type == "PostgreSQL":
    user = st.text_input("User")
    password = st.text_input("Password", type="password")
    host = st.text_input("Host", "localhost")
    db = st.text_input("Database")
    connection_string = f"postgresql://{user}:{password}@{host}/{db}"

# -------------------------------
# CSV UPLOAD FEATURE
# -------------------------------
st.markdown("## 📁 Upload CSV")

uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file is not None:
#    df_csv = pd.read_csv(uploaded_file)

    raw_data = uploaded_file.read()
    result = chardet.detect(raw_data)
    encoding = result["encoding"]

    uploaded_file.seek(0)

    df_csv = pd.read_csv(uploaded_file, encoding=encoding)
    st.success("CSV Loaded 🚀")
    st.dataframe(df_csv)

    table_name = st.text_input("Table name", "uploaded_data")

    if st.button("Upload to Database"):
        engine = sqlalchemy.create_engine(connection_string)

        df_csv.to_sql(table_name, engine, if_exists="replace", index=False)

        st.success(f"Uploaded to {db_type} table: {table_name}")

        st.session_state.engine = engine
        st.session_state.schema = f"Table: {table_name}\nColumns: {', '.join(df_csv.columns)}"

# -------------------------------
# CONNECT DB
# -------------------------------
if st.button("Connect Database"):
    engine = sqlalchemy.create_engine(connection_string)
    inspector = sqlalchemy.inspect(engine)
    tables = inspector.get_table_names()

    schema = ""

    for t in tables:
        schema += f"\nTable: {t}\n"
        cols = inspector.get_columns(t)

        for c in cols:
            schema += f"- {c['name']} ({c['type']})\n"

    st.session_state.engine = engine
    st.session_state.schema = schema

    st.success("Connected 🚀")

# -------------------------------
# CHAT INPUT
# -------------------------------
if "engine" in st.session_state:

    question = st.chat_input("Ask your question...")

    if question:

        st.chat_message("user").write(question)

        with st.spinner("Generating SQL..."):
            sql = generate_sql(st.session_state.schema, question)

        st.chat_message("assistant").write("SQL Query")
        st.code(sql, language="sql")

        try:
            df = pd.read_sql(sql, st.session_state.engine)

            st.chat_message("assistant").write("Result")
            st.dataframe(df, use_container_width=True)

            # CHART
            if len(df.columns) >= 2:
                nums = df.select_dtypes(include=['int64','float64']).columns
                if len(nums) > 0:
                    st.bar_chart(df[nums[0]])

            # HISTORY
            st.session_state.history.append({
                "q": question,
                "sql": sql
            })

        except Exception as e:
            st.error(f"SQL Error: {e}")

# -------------------------------
# FOOTER
# -------------------------------
st.markdown("""
<hr>
<p style='text-align:center;color:gray;'>
🚀 Final Year Project | Text-to-SQL AI | Built with Ollama
</p>
""", unsafe_allow_html=True)

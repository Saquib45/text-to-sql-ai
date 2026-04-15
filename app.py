#import streamlit as st
#import pandas as pd
#import sqlalchemy
#import ollama
#
## -------------------------------
## LLM FUNCTION (LOCAL - OLLAMA)
## -------------------------------
#
#def generate_sql(schema, question):
#    prompt = f"""
#    You are an expert SQL generator.
#
#    Database Schema:
#    {schema}
#
#    Convert the question into SQL.
#    Only return SQL query. Do NOT use ``` or explanations.
#
#    Question: {question}
#    """
#
#    response = ollama.chat(
#        model="phi3",
#        messages=[{"role": "user", "content": prompt}]
#    )
#
#    sql = response['message']['content']
#
#    # 🔥 CLEANING LOGIC
#    sql = sql.replace("```sql", "").replace("```", "").strip()
#
#    if ";" in sql:
#        sql = sql.split(";")[0] + ";"
#
#    return sql
#
## -------------------------------
## STREAMLIT UI
## -------------------------------
#st.set_page_config(page_title="Text to SQL AI", layout="wide")
#
#st.title("🧠 Text to SQL AI (Local LLM)")
#
## -------------------------------
## DB CONNECTION OPTIONS
## -------------------------------
#db_type = st.selectbox("Select Database", ["SQLite", "MySQL", "PostgreSQL"])
#
#connection_string = ""
#
#if db_type == "SQLite":
#    connection_string = "sqlite:///students.db"
#
#elif db_type == "MySQL":
#    user = st.text_input("User")
#    password = st.text_input("Password", type="password")
#    host = st.text_input("Host", value="localhost")
#    db = st.text_input("Database")
#
#    connection_string = f"mysql+pymysql://{user}:{password}@{host}/{db}"
#
#elif db_type == "PostgreSQL":
#    user = st.text_input("User")
#    password = st.text_input("Password", type="password")
#    host = st.text_input("Host", value="localhost")
#    db = st.text_input("Database")
#
#    connection_string = f"postgresql://{user}:{password}@{host}/{db}"
#
#
## -------------------------------
## CONNECT BUTTON
## -------------------------------
#if st.button("Connect to Database"):
#    try:
#        engine = sqlalchemy.create_engine(connection_string)
#
#        # Get schema
#        inspector = sqlalchemy.inspect(engine)
#        tables = inspector.get_table_names()
#
#        schema = ""
#
#        for table in tables:
#            columns = inspector.get_columns(table)
#            schema += f"Table {table}: "
#            schema += ", ".join([col['name'] for col in columns])
#            schema += "\n"
#
#        st.success("Connected successfully!")
#        st.session_state.engine = engine
#        st.session_state.schema = schema
#
#    except Exception as e:
#        st.error(str(e))
#
#
## -------------------------------
## QUERY INPUT
## -------------------------------
#if "engine" in st.session_state:
#
#    question = st.text_input("Ask your question")
#
#    if question:
#        schema = st.session_state.schema
#
#        sql = generate_sql(schema, question)
#
#        st.subheader("Generated SQL")
#        st.code(sql)
#
#        try:
#            df = pd.read_sql(sql, st.session_state.engine)
#
#            st.subheader("Result")
#            st.dataframe(df)
#
#        except Exception as e:
#            st.error(f"SQL Error: {e}")
#





import streamlit as st
import pandas as pd
import sqlalchemy
import ollama

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Text to SQL AI", layout="wide")

# -------------------------------
# SESSION STATE
# -------------------------------
if "history" not in st.session_state:
    st.session_state.history = []

# -------------------------------
# LLM FUNCTION
# -------------------------------
#def generate_sql(schema, question):
#    prompt = f"""
#    You are an expert SQL generator.
#
#    Database Schema:
#    {schema}
#
#    Convert the question into SQL.
#    Only return SQL query.
#
#    Question: {question}
#    """
#
#    response = ollama.chat(
#        model="phi3",
#        messages=[{"role": "user", "content": prompt}]
#    )
#
#    sql = response['message']['content']
#
#    if ";" in sql:
#        sql = sql.split(";")[0] + ";"
#
#    return sql

def generate_sql(schema, question):
    prompt = f"""
    You are an expert SQL generator.

    Database Schema:
    {schema}

    Convert the question into SQL.
    Only return SQL query. Do NOT use ``` or explanations.

    Question: {question}
    """

    response = ollama.chat(
        model="phi3",
        messages=[{"role": "user", "content": prompt}]
    )

    sql = response['message']['content']

    # 🔥 CLEANING LOGIC
    sql = sql.replace("```sql", "").replace("```", "").strip()

    if ";" in sql:
        sql = sql.split(";")[0] + ";"

    return sql
# -------------------------------
# SIDEBAR (HISTORY)
# -------------------------------
st.sidebar.title("🕘 Query History")

for item in st.session_state.history[::-1]:
    st.sidebar.write("**Q:**", item["question"])
    st.sidebar.code(item["sql"])


# -------------------------------
# TITLE
# -------------------------------
st.title("🧠 Text to SQL AI (ChatGPT Style)")

# -------------------------------
# DATABASE CONNECTION
# -------------------------------
db_type = st.selectbox("Select Database", ["SQLite", "MySQL", "PostgreSQL"])

connection_string = ""

if db_type == "SQLite":
    connection_string = "sqlite:///students.db"

elif db_type == "MySQL":
    user = st.text_input("User")
    password = st.text_input("Password", type="password")
    host = st.text_input("Host", value="localhost")
    db = st.text_input("Database")

    connection_string = f"mysql+pymysql://{user}:{password}@{host}/{db}"

elif db_type == "PostgreSQL":
    user = st.text_input("User")
    password = st.text_input("Password", type="password")
    host = st.text_input("Host", value="localhost")
    db = st.text_input("Database")

    connection_string = f"postgresql://{user}:{password}@{host}/{db}"


# -------------------------------
# CONNECT BUTTON
# -------------------------------
if st.button("Connect to Database"):
    try:
        engine = sqlalchemy.create_engine(connection_string)

        inspector = sqlalchemy.inspect(engine)
        tables = inspector.get_table_names()

        schema = ""

        for table in tables:
            columns = inspector.get_columns(table)
            schema += f"Table {table}: "
            schema += ", ".join([col['name'] for col in columns])
            schema += "\n"

        st.success("Connected successfully!")

        st.session_state.engine = engine
        st.session_state.schema = schema

    except Exception as e:
        st.error(str(e))


# -------------------------------
# CHAT UI
# -------------------------------
if "engine" in st.session_state:

    question = st.chat_input("Ask your question...")

    if question:

        st.chat_message("user").write(question)

        schema = st.session_state.schema
        sql = generate_sql(schema, question)

        st.chat_message("assistant").write("Generated SQL:")
        st.code(sql)

        try:
            df = pd.read_sql(sql, st.session_state.engine)

            st.chat_message("assistant").write("Result:")
            st.dataframe(df)

            # -------------------------------
            # 📊 CHART (AUTO)
            # -------------------------------
            if "marks" in df.columns:
                st.chat_message("assistant").write("📊 Marks Chart:")
                st.bar_chart(df.set_index(df.columns[1]))

            # Save history
            st.session_state.history.append({
                "question": question,
                "sql": sql
            })

        except Exception as e:
            st.error(f"SQL Error: {e}")

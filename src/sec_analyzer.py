import duckdb
import re
import pandas as pd
from langchain_ollama import ChatOllama

# 1. SETUP PERSISTENT DUCKDB
con = duckdb.connect(database='sec_analysis.db')

# 2. PERSISTENT DATA LOADING
print("Initializing Blackwell Data Warehouse...")
tables = con.execute("SHOW TABLES").fetchall()
table_names = [t[0] for t in tables]

if 'submissions' not in table_names:
    print("Importing Submissions...")
    con.execute("CREATE TABLE submissions AS SELECT * FROM 'submissions.parquet'")

if 'numbers' not in table_names:
    print("Importing Financial Numbers...")
    con.execute("CREATE TABLE numbers AS SELECT * FROM 'numbers.parquet'")

print("Database is ready and synchronized.")

# 3. SELF-CORRECTING SQL ENGINE
def run_sec_query_with_retry(llm_output, retry_count=0):
    try:
        # Extract SQL from blocks
        sql_match = re.search(r'```sql\n(.*?)\n```', llm_output, re.DOTALL)
        clean_query = sql_match.group(1).strip() if sql_match else llm_output.strip()
        clean_query = re.sub(r'(?i).*?(select)', 'SELECT', clean_query, count=1, flags=re.DOTALL)
        clean_query = clean_query.split(';')[0].strip()
        
        print(f"🛠️ [Attempt {retry_count+1}] Querying RTX 5060...")
        df = con.execute(clean_query).df()
        
        if not df.empty:
            df.to_csv('tableau_data.csv', index=False)
        return df.to_string() if not df.empty else "No records found matching those criteria."
    
    except Exception as e:
        if retry_count < 2:
            print(f"🔄 Error detected: {str(e)}. Blackwell is self-correcting...")
            # We send the specific DuckDB error back to the AI
            correction_prompt = f"""
            The SQL failed with this error: {str(e)}
            
            TECHNICAL FIX:
            - 'ddate' is an INTEGER (YYYYMMDD). 
            - To filter by year 2025, use: 'CAST(ddate AS VARCHAR) LIKE '2025%''
            - Do NOT use strftime on ddate.
            - Tables: submissions, numbers (join on adsh).
            
            Return ONLY the corrected SQL in a ```sql block.
            """
            new_sql = llm.invoke(correction_prompt).content
            return run_sec_query_with_retry(new_sql, retry_count + 1)
        return f"Final Error: {str(e)}"

# 4. THE BRAIN
llm = ChatOllama(model="llama3", temperature=0)

# 5. AGENT EXECUTION
def ask_analyst(question):
    print(f"\n Blackwell Agent is analyzing...")
    
    prompt = f"""
    You are a Senior Financial Analyst. 
    DATABASE SCHEMA:
    - submissions: [adsh, name, cik, sic]
    - numbers: [adsh, tag, value, ddate (Integer YYYYMMDD)]
    
    RULES:
    1. To filter by year (e.g., 2025), use: CAST(ddate AS VARCHAR) LIKE '2025%'.
    2. Join on 'adsh'.
    3. Profit = 'NetIncomeLoss', Revenue = 'Revenues'.
    4. Return ONLY a ```sql block.
    
    Question: {question}
    """
    
    response = llm.invoke(prompt)
    result_data = run_sec_query_with_retry(response.content)
    
    final_summary = llm.invoke(f"Data:\n{result_data}\n\nQuestion: {question}\nProvide a professional summary:")
    print(f"\n ANALYSIS:\n{final_summary.content}")

# 6. INTERACTIVE LOOP
print("\n" + "="*50)
print("THE BLACKWELL SEC POWER-ANALYST")
print("="*50)

while True:
    user_q = input("\n Finance Question: ")
    if user_q.lower() in ['exit', 'quit']: break
    ask_analyst(user_q)

con.close()
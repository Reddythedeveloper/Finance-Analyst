# 💼 Blackwell SEC Financial Agent
**Local Agentic RAG for High-Performance Financial Analysis**

### 🚀 Project Overview
An AI-powered financial analyst that uses **Llama 3** and **DuckDB** to query millions of rows of SEC EDGAR data in milliseconds. This project demonstrates a "Local Data Lakehouse" architecture optimized for the **NVIDIA Blackwell (RTX 5060)** architecture.

### 🛠️ Tech Stack
- **Brain:** Llama 3 (via Ollama)
- **Database:** DuckDB (Vectorized SQL Engine)
- **Storage:** Apache Parquet (Columnar format)
- **Orchestration:** LangChain (Custom ReAct Agent)
- **Hardware:** Optimized for 8GB VRAM (RTX 5060)

### 🧠 Key Features
- **Self-Correcting SQL:** The agent automatically detects SQL syntax errors, feeds them back to the LLM, and retries with corrected logic.
- **Natural Language to SQL:** Translates complex financial questions into optimized DuckDB queries.
- **Tableau Integration:** Automatically exports analytical results to `tableau_data.csv` for instant visualization.

### 📈 How to Run
1. `conda activate agent_ai`
2. `pip install -r requirements.txt`
3. Run `python src/preprocess.py` to index the data.
4. Run `python src/analyst.py` to start the agent.
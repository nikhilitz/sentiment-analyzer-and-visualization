# 📞 Advanced Call Analyzer

An interactive Streamlit app that analyzes customer call transcripts using **LangChain** with the **Groq API**.  
It extracts **summary, sentiment, call reason, and action items**, and saves results to CSV for further visualization.

---

## 🚀 Features
- Analyze customer call transcripts with **LLM-powered structured output**.
- Extract:
  - **Summary** (2–3 sentences)
  - **Sentiment** (positive / neutral / negative)
  - **Call reason**
  - **Action items**
- Save all analyses to `call_analysis.csv`.
- Dashboard with:
  - **Sentiment distribution pie chart** (via Plotly)
  - **Analysis history table**
  - **CSV download option**

---

## 📂 Project Structure
```
.
├── app.py                # Main Streamlit app
├── requirements.txt      # Python dependencies
├── call_analysis.csv     # Auto-generated transcript history
└── README.md             # Project documentation
```

---

## ⚙️ Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/call-analyzer.git
   cd call-analyzer
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Mac/Linux
   venv\Scripts\activate      # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

---

## 🔑 Environment Setup
Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

---

## ▶️ Run the App
```bash
streamlit run app.py
```

Then open the local URL shown in the terminal (default: `http://localhost:8501`).

---

## 📊 Usage
1. Go to **Analyzer** tab:
   - Paste a customer call transcript.
   - Click **Analyze Transcript**.
   - View structured results (summary, sentiment, call reason, action items).
   - Results are automatically saved to `call_analysis.csv`.

2. Go to **Dashboard** tab:
   - See sentiment distribution pie chart.
   - Browse all past analyses in a table.
   - Download CSV history.

---

## 🛠️ Tech Stack
- **[Streamlit](https://streamlit.io/)** → Web UI
- **[LangChain](https://www.langchain.com/)** → LLM orchestration
- **[Groq API](https://groq.com/)** → LLM provider
- **[Pandas](https://pandas.pydata.org/)** → Data handling
- **[Plotly](https://plotly.com/)** → Visualization
- **[python-dotenv](https://pypi.org/project/python-dotenv/)** → Environment management

---

## 📌 Notes
- If `call_analysis.csv` gets corrupted, delete it and analyze a new transcript. The file will be recreated.
- The app requires a valid **Groq API key** to run the analysis.

---

## 📜 License
MIT License.  
Feel free to use, modify, and distribute.

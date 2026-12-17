# Fresh Vision AI

A beginner-friendly **Streamlit** dashboard for a college project that inspects uploaded fruit and vegetable images and presents freshness results across three categories: **Fresh**, **Moderately Fresh**, and **Spoiled**.

> **Important Demo Mode Notice:**  
> This version provides the **frontend dashboard and a clearly labelled Demo Analysis** (using simple Pillow RGB color statistics or a manual UI category preview). It does **not** run a trained AI/ML model and does not claim demo results are real AI predictions.

---

## Project Structure

- `app.py` — Main green-and-white Streamlit dashboard (`Analyze Produce`, `History`, `Project Guide` pages)
- `demo_analyzer.py` — Clearly labelled placeholder demo analysis logic (replace with a real ML model later)
- `history_store.py` — Saves demo scan history and thumbnails locally in `data/`
- `requirements.txt` — Python dependencies (`streamlit`, `pillow`)
- `.streamlit/config.toml` — Green and white Streamlit theme settings

---

## How to Run on Windows

### 1. Open PowerShell (or Command Prompt) in the project folder
```powershell
cd C:\freshvisionAI
```

### 2. Create and activate a virtual environment (recommended)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
*(If PowerShell blocks script execution, you can either run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or run commands directly with `.\.venv\Scripts\python.exe`.)*

### 3. Install dependencies
```powershell
python -m pip install -r requirements.txt
```

### 4. Start the Streamlit app
```powershell
python -m streamlit run app.py
```
Streamlit will open the app in your default browser at `http://localhost:8501`.

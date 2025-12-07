# Resume Screener - Complete Setup Guide

## Prerequisites

### Step 1: Install Python
1. Download Python 3.10+ from [python.org](https://www.python.org/downloads/)
2. **IMPORTANT**: During installation, check ✅ "Add Python to PATH"
3. Restart your terminal/IDE after installation

### Step 2: Verify Python Installation
Open PowerShell and run:
```powershell
python --version
```
You should see something like `Python 3.10.x`

---

## Installation Methods

### Option A: Using pip (Recommended for quick setup)

1. **Navigate to project directory:**
```powershell
cd "C:\Users\rajri\OneDrive\Desktop\Resume Screener\LangGraph_Based_Resume_Screener"
```

2. **Create a virtual environment:**
```powershell
python -m venv venv
```

3. **Activate the virtual environment:**
```powershell
.\venv\Scripts\Activate.ps1
```
> Note: If you get an execution policy error, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

4. **Install dependencies:**
```powershell
pip install -r requirements.txt
```

### Option B: Using Conda (Recommended for data science)

1. **Install Miniconda** from: https://docs.anaconda.com/miniconda/miniconda-install/

2. **Create environment from file:**
```powershell
conda env create -f environment.yml
```

3. **Activate environment:**
```powershell
conda activate resume_screener
```

---

## Environment Configuration

1. **Copy the example environment file:**
```powershell
copy env.example .env
```

2. **Edit `.env` file** with your actual API keys:
```
OPEN_AI_SECRET_KEY=sk-your-openai-key-here
GOOGLE_API_KEY2=your-google-api-key-here
GROQ_API_KEY3=your-groq-api-key-here
```

### Getting API Keys:
- **OpenAI**: https://platform.openai.com/api-keys
- **Google AI**: https://aistudio.google.com/app/apikey
- **Groq**: https://console.groq.com/keys (Free tier available!)

---

## Running the Application

1. **Make sure your virtual environment is activated**

2. **Run the Streamlit app:**
```powershell
streamlit run src\main.py
```

3. **Open your browser** at: http://localhost:8501

---

## Project Structure

```
LangGraph_Based_Resume_Screener/
├── src/
│   ├── main.py              # Main Streamlit application
│   ├── config.py            # Configuration settings
│   ├── utilities.py         # Utility functions
│   ├── extractor.py         # Text extraction utilities
│   ├── groq_infrence.py     # Groq LLM integration
│   ├── hf_spaces_inference.py  # HuggingFace integration
│   └── indexer_ckpt/        # FAISS index checkpoint
├── chroma_langchain_db/     # ChromaDB persistent storage
├── assets/                  # Documentation images
├── requirements.txt         # Python dependencies
├── environment.yml          # Conda environment file
├── env.example              # Environment variables template
└── README.md               # Project documentation
```

---

## Features

- 📄 **Upload Resumes**: Upload PDF resumes for processing
- 🔍 **RAG-based Search**: Semantic search through resume database
- 🤖 **Multiple LLM Support**: OpenAI, Google Gemini, Groq, HuggingFace
- 💾 **Vector Storage**: FAISS and ChromaDB for efficient retrieval
- 📊 **Job Matching**: Match resumes against job requirements

---

## Troubleshooting

### PowerShell Execution Policy Error
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Module Not Found Errors
Make sure your virtual environment is activated before running.

### API Key Errors
Verify your `.env` file has valid API keys without extra spaces.

### ChromaDB Issues
Delete the `chroma_langchain_db` folder and restart to reset the database.

---

## Quick Start Commands

```powershell
# Navigate to project
cd "C:\Users\rajri\OneDrive\Desktop\Resume Screener\LangGraph_Based_Resume_Screener"

# Create and activate venv
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Copy env file and add your keys
copy env.example .env

# Run the app
streamlit run src\main.py
```


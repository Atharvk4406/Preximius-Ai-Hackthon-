# 🤖 OmniAgent AI — Pleximus AI Hackathon Edition
> **Day 1 · FAMT Ratnagiri · Department of AI & ML**

An advanced, **Hybrid AI Agent** combining **LLM Function Calling**, **RAG Vector Retrieval**, **ML Ensemble Learning**, and a **Symbolic Logic Engine** — capable of holding natural language conversations and executing real-world actions using a ReAct (Reason + Act) loop powered by Google Gemini (with an offline smart fallback router).

---

## 🌟 Key Features

1. **Google Gemini LLM Tool Calling Engine**:
   - Automatically inspects user intent, selects appropriate tools, executes Python code, passes arguments, and synthesizes answers.
   - Includes a **Smart Fallback Engine** so the project runs 100% reliably even if no API key is set or during internet disruptions.

2. **RAG (Retrieval-Augmented Generation) Engine**:
   - TF-IDF vectorization and Cosine Similarity search over a curated knowledge base.
   - Retrieves relevant document passages with confidence scores to ground LLM responses in facts.

3. **ML Ensemble Classifier (Scikit-Learn)**:
   - Voting Classifier combining **Random Forest**, **Multinomial Naive Bayes**, and **Logistic Regression**.
   - Returns individual model votes, ensemble consensus prediction, confidence probability distribution.

4. **Symbolic Logic Inference Engine**:
   - Forward-chaining rule-based reasoning with deterministic IF-THEN logic deduction.
   - Evaluates hackathon compliance, project grading, security alerts, and weather advisories.

5. **Focused Toolset (3 Core + 1 Extension + 3 AI = 7 Functions)**:
   - Adhering strictly to the hackathon brief constraints: 3 Core Tools + 1 well-implemented Extension tool, enhanced by 3 advanced AI reasoning modules.

| # | Tool Name | Type | Description | Source |
|---|---|---|---|---|
| 1 | **Calculator** | Core | Pure local math logic (`sqrt`, `pow`, `factorial`, trig, basic math) | Local `math` & `ast` |
| 2 | **Weather Lookup** | Core | Live weather forecast & geocoding for any city | Open-Meteo API |
| 3 | **Word/Text Utility** | Core | Word count, character count, casing, text stats, reverse string | Local string ops |
| 4 | **RAG Vector Search** | AI/ML | TF-IDF + Cosine Similarity document retrieval | Scikit-Learn |
| 5 | **ML Ensemble Predict** | AI/ML | Voting Classifier (RF + NB + LR) sentiment & intent classification | Scikit-Learn |
| 6 | **Logic Engine** | AI/ML | Symbolic forward-chaining rule inference engine | Local Python |
| 7 | **GitHub Repo Info** | Extension | Stars, forks, language, open issues, description | GitHub REST API |

6. **Multi-Theme Glassmorphism Web UI**:
   - ⚡ **Neon Cyberpunk** (Glow blue & magenta)
   - 🟢 **Emerald Matrix** (Deep green matrix style)
   - 🌅 **Sunset Synthwave** (Warm glowing gradient)
   - 🌌 **Deep Space** (Cosmic dark theme)
   - 💎 **Glass Obsidian** (Modern obsidian glass)

7. **Live Tool Execution Trace Inspector**:
   - Real-time step-by-step visual timeline displaying selected tool, input arguments JSON, execution time, and output JSON result.

8. **API Credentials Manager Modal**:
   - Enter, test, and save your Google Gemini API key directly from the browser UI or `.env`.

9. **Interactive Sandbox & Terminal CLI**:
   - Test tools directly in the Web Sandbox modal or run `python cli.py` for terminal demonstrations.

---

## 🚀 Quick Start Guide

### 1. Installation
```bash
# Install dependencies (includes scikit-learn & numpy for ML/RAG features)
pip install -r requirements.txt
```

### 2. Environment Configuration
Copy `.env.example` to `.env` and insert your Gemini API Key (Get a free key from [Google AI Studio](https://aistudio.google.com)):
```env
GEMINI_API_KEY=your_gemini_api_key_here
PORT=8000
HOST=127.0.0.1
```

### 3. Launching Web Dashboard
```bash
python server.py
```
Open your browser at **[http://localhost:8000](http://localhost:8000)**.

### 4. Interactive CLI Demo
```bash
python cli.py
```

---

## 🧪 Running Automated Tests

Run the full pytest suite covering RAG retrieval accuracy, ML Ensemble voting predictions, Logic Engine deductions, core tools, extension tools, and agent integration:
```bash
python -m pytest -v
```

---

## 🎤 2-Minute Demo Presentation Script

1. **Introduction (0:00 - 0:20)**:
   - *"Hello everyone! This is OmniAgent AI, built for the Pleximus AI Hackathon at FAMT Ratnagiri."*
   - *"Our agent combines LLM Function Calling, RAG Vector Search, ML Ensemble Learning, and a Symbolic Logic Engine — maintaining a deep, well-implemented 7-tool stack."*

2. **Advanced AI/ML Tools Demo (0:20 - 0:50)**:
   - RAG prompt: `"RAG: What are the hackathon brief rules and requirements?"` → Show vector similarity retrieval with confidence scores.
   - ML Ensemble prompt: `"ML Ensemble: Predict sentiment for OmniAgent is an incredible AI application!"` → Show individual model votes and ensemble consensus.
   - Logic Engine prompt: `"Logic: Evaluate rule inference engine"` → Show forward-chaining deduction proofs.

3. **Core Tools & ReAct Inspector Demo (0:50 - 1:20)**:
   - Show live prompt: `"What is the weather in Ratnagiri?"` → Point out the **Tool Execution Inspector** panel.
   - Show math prompt: `"Calculate sqrt(144) * 15 + pow(2, 5)"` → Point out pure local execution.

4. **Extension Tools & Theme Customization (1:20 - 1:45)**:
   - Demonstrate GitHub lookup: `"Check GitHub repo torvalds/linux"`.
   - Switch themes using the header selector (e.g., from **Neon Cyberpunk** to **Emerald Matrix**).

5. **Sandbox, Edge Cases & Robustness (1:45 - 2:00)**:
   - Open **Tool Sandbox** modal — run tools directly with custom JSON input.
   - Show error handling on division by zero (`"100 / 0"`) or invalid city (`"xyz999"`).
   - Show test suite (`python -m pytest -v`) passing all tests cleanly.

---

## 📂 Project Structure

```
d:\dsa\ai hackthon\
├── server.py                 # FastAPI backend server (v2.0 Hybrid Edition)
├── cli.py                    # Terminal interactive demo interface
├── requirements.txt          # Python dependencies (+ scikit-learn, numpy)
├── README.md                 # Documentation & demo script
├── .env                      # Environment variables
├── backend/
│   ├── agent.py              # OmniAgent ReAct & Fallback Engine
│   ├── config.py             # App configuration
│   └── tools/                # 7 Modular tool functions
│       ├── calculator.py     # Math expression solver
│       ├── weather.py        # Weather lookup (Open-Meteo API)
│       ├── text_utils.py     # Text analysis utilities
│       ├── rag_tool.py       # RAG Vector Search Engine (TF-IDF + Cosine Similarity)
│       ├── ml_ensemble_tool.py  # ML Ensemble Classifier (RF + NB + LR Voting)
│       ├── logic_engine_tool.py # Symbolic Logic Inference Engine
│       └── github_tool.py    # GitHub repository lookup
├── frontend/
│   ├── index.html            # Web UI (RAG, ML, Logic preset prompts)
│   ├── style.css             # Multi-theme glassmorphism CSS
│   └── app.js                # Frontend JS engine
└── tests/
    └── test_agent.py         # Pytest automated test suite
```

---

## 🏗️ Architecture Overview

```
User Prompt
     │
     ▼
┌─────────────────────────────────────────┐
│           OmniAgent AI Engine           │
│  ┌─────────────────────────────────┐    │
│  │  Gemini LLM Function Calling    │    │
│  │  (google-genai SDK tool setup)  │    │
│  └──────────────┬──────────────────┘    │
│                 │ fallback              │
│  ┌──────────────▼──────────────────┐    │
│  │  Local Intelligent NLP Router   │    │
│  │  (Pattern matching dispatch)    │    │
│  └──────────────┬──────────────────┘    │
│                 │                       │
│  ┌──────────────▼──────────────────┐    │
│  │         7 Tool Functions        │    │
│  │  RAG │ ML Ensemble │ Logic      │    │
│  │  Calc │ Weather │ GitHub │ Text │    │
│  └─────────────────────────────────┘    │
└─────────────────────────────────────────┘
     │
     ▼
  JSON Response + ReAct Trace
```

---
*Built with ❤️ for Pleximus Inc. AI Hackathon · FAMT Ratnagiri*

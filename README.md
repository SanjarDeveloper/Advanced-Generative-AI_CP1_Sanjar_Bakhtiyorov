<div align="center">

# 🚗 Toyota Support Agent

**RAG-powered Customer Support Chatbot with GitHub Ticket Creation**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-0.3-orange)](https://python.langchain.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.39-brightgreen?logo=streamlit)](https://streamlit.io/)
[![OpenAI](https://img.shields.io/badge/Powered%20by-OpenAI-412991?logo=openai)](https://openai.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

<p align="center">
  <em>An intelligent customer support assistant for Toyota Avalon, C-HR and Rav4 owners</em><br>
  <strong>Answers questions from official manuals • Creates GitHub tickets when needed • Runs locally or on Hugging Face Spaces</strong>
</p>

---

## ✨ Features

- **RAG-powered answers** — retrieves and cites exact information from vehicle manuals (PDFs)
- **Accurate citations** — every answer includes source file name + page number
- **Conversation history** — remembers previous messages in the chat
- **Smart ticket creation** — suggests & creates GitHub issues when information is missing
- **Modern agent architecture** — uses LangChain tool calling for search + ticket actions
- **Persistent vector store** — ChromaDB with OpenAI embeddings
- **Easy deployment** — ready for Hugging Face Spaces or local run

---

## 🖥️ Demo

<img width="1919" height="1079" alt="img" src="https://github.com/user-attachments/assets/a0e177b1-61cd-41c7-ada6-a56995003733" />

<img width="1919" height="1079" alt="img_1" src="https://github.com/user-attachments/assets/8827d7c3-9a18-416e-9a7e-ef4c96c2f330" />

<img width="1919" height="1079" alt="img_2" src="https://github.com/user-attachments/assets/352bc775-31cf-4164-97c9-dd9468f9edca" />

<img width="1919" height="894" alt="img_3" src="https://github.com/user-attachments/assets/8073fa2d-3c6e-4a09-a5fb-860e4d1cb4ba" />

<img width="1919" height="1079" alt="img_4" src="https://github.com/user-attachments/assets/596218c6-e5a2-4221-bfe5-2dd86a693374" />

<img width="1919" height="1079" alt="img_5" src="https://github.com/user-attachments/assets/ddd37775-34c2-4452-81fc-f83f39c21c67" />


Or try it live on Hugging Face Spaces:  
[![Open in Hugging Face Spaces](https://img.shields.io/badge/🚀%20Try%20Live%20Demo-Hugging%20Face%20Spaces-blueviolet)](https://huggingface.co/spaces/SanjarBS/Toyota_Support)

---

## 📋 Requirements Checklist (Capstone 1 – RAG)

| Requirement                                      | Status | Notes |
|--------------------------------------------------|--------|-------|
| ≥ 3 documents (≥ 2 PDFs, ≥ 1 ≥ 400 pages)        | ✓      | Add PDFs in `data/` |
| Citations with filename + page                   | ✓      | Enforced in prompt & formatting |
| Conversation history                             | ✓      | Streamlit session state + LangChain memory |
| Suggest & create support ticket                  | ✓      | GitHub Issues via tool calling |
| Ticket contains name, email, summary, description| ✓      | Collected via agent + tool |
| Issue tracking system (GitHub)                   | ✓      | Uses PyGithub |
| Vector store used                                | ✓      | Chroma (persistent) |
| Web UI (Streamlit)                               | ✓      | Clean chat interface |
| Python + dependencies listed                     | ✓      | See `requirements.txt` |
| Deployable to Hugging Face Spaces                | ✓      | Ready |

---

## 🚀 Quick Start

### 1. Clone & install

```bash
git clone https://github.com/SanjarDeveloper/AdvancedGenAI_CP1_Sanjar.git
cd AdvancedGenAI_CP1_Sanjar
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set up .env
Create .env file in root:
```bash
OPENAI_API_KEY=sk-proj-...
GITHUB_TOKEN=github_pat_...
GITHUB_REPO=SanjarDeveloper/toyota-support-tickets
```
### 3. Run App
```bash
python -m streamlit run app.py
```

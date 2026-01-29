__import__('pysqlite3')
import sys

sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')

import streamlit as st
import os
from dotenv import load_dotenv
from github import Github
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain.tools import tool
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()

# ─── Configuration ──────────────────────────────────────────────────────────────

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO_NAME = os.getenv("GITHUB_REPO")

if not all([OPENAI_API_KEY, GITHUB_TOKEN, GITHUB_REPO_NAME]):
    st.error("Required environment variables are missing. Please check .env file.")
    st.stop()

st.set_page_config(
    page_title="Toyota Helpdesk",
    page_icon="🚙",
    layout="centered"
)

st.markdown("# 🚙 Toyota Support Assistant")

# ─── Vector Store ───────────────────────────────────────────────────────────────

CHROMA_PATH = "./chroma_db"


@st.cache_resource(show_spinner=False)
def initialize_knowledge_base():
    embeddings_model = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)

    if os.path.isdir(CHROMA_PATH) and os.listdir(CHROMA_PATH):
        return Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings_model)

    source_directory = "data"
    if not os.path.isdir(source_directory):
        return None

    pdf_documents = [f for f in os.listdir(source_directory) if f.lower().endswith('.pdf')]
    if not pdf_documents:
        return None

    raw_docs = []
    with st.spinner(f"Processing {len(pdf_documents)} manuals... (one-time setup)"):
        for filename in pdf_documents:
            full_path = os.path.join(source_directory, filename)
            loader = PyPDFLoader(full_path)
            raw_docs.extend(loader.load())

    chunker = RecursiveCharacterTextSplitter(chunk_size=1050, chunk_overlap=120)
    chunks = chunker.split_documents(raw_docs)

    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings_model,
        persist_directory=CHROMA_PATH
    )
    return vector_db


vectorstore = initialize_knowledge_base()

if vectorstore is None:
    st.warning("No PDF manuals found in **data/** folder. Please add files and refresh.")
    st.stop()


# ─── TOOLS ──────────────────────────────────────────────────────────────────────

@tool
def search_manuals(query: str) -> str:
    """Search Toyota vehicle manuals for accurate information."""
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    docs = retriever.invoke(query)
    if not docs:
        return "No relevant information found in the manuals."

    parts = []
    for doc in docs:
        # Get the filename (e.g., 2020-toyota-rav4.pdf)
        fname = os.path.basename(doc.metadata.get('source', 'unknown.pdf'))
        page = doc.metadata.get('page', '—')

        # We wrap the content in a clear block showing the specific model it belongs to
        parts.append(
            f"--- DOCUMENT START ---\n"
            f"SOURCE MANUAL: {fname}\n"
            f"PAGE: {page}\n"
            f"CONTENT: {doc.page_content.strip()}\n"
            f"--- DOCUMENT END ---"
        )
    return "\n\n".join(parts)


@tool
def create_github_ticket(summary: str, description: str, user_name: str, user_email: str) -> str:
    """
    !!! ONLY CALL THIS TOOL WHEN YOU ALREADY HAVE ALL FOUR PIECES OF INFORMATION FROM THE USER IN THE CONVERSATION HISTORY !!!
    - user_name    : real full name provided by user
    - user_email   : real email provided by user
    - summary      : short title/summary user gave for the ticket
    - description  : detailed explanation user provided
    DO NOT use placeholders, invented values or default values.
    If any of the four values is missing → DO NOT call this tool. Ask the user instead.
    """
    if not all([user_name.strip(), user_email.strip(), summary.strip(), description.strip()]):
        return "Cannot create ticket: missing required information (name, email, summary or description)."

    try:
        gh_client = Github(GITHUB_TOKEN)
        repo = gh_client.get_repo(GITHUB_REPO_NAME)

        issue_body = (
            f"**Customer Name:** {user_name.strip()}\n"
            f"**Customer Email:** {user_email.strip()}\n"
            f"**Submitted:** {st.session_state.get('current_time', 'N/A')}\n\n"
            f"**Issue Summary:** {summary.strip()}\n\n"
            f"**Full Description:**\n{description.strip()}"
        )

        issue = repo.create_issue(
            title=summary.strip(),
            body=issue_body.strip(),
            labels=["support", "customer-submitted"]
        )

        return (
            f"**Support ticket created successfully!**\n\n"
            f"**Ticket number:** #{issue.number}\n"
            f"**Title:** {issue.title}\n"
            f"**Link:** {issue.html_url}\n\n"
            "You can track the progress using the link above."
        )

    except Exception as e:
        return f"Failed to create ticket: {str(e)}"


# ─── AGENT SETUP ────────────────────────────────────────────────────────────────

llm = ChatOpenAI(
    model_name="gpt-3.5-turbo",
    temperature=0.1,
    openai_api_key=OPENAI_API_KEY
)

SYSTEM_PROMPT = """You are a Toyota customer support assistant.
Very strict rules — you MUST follow them exactly:
1. First action for every vehicle-related question: use search_manuals tool
2. Always cite sources in this format when you use information from manuals:
   (Manual: filename.pdf, page X)
3. If search_manuals returns no useful information:
   → reply ONLY with:
     "I couldn't find this information in the manuals. Would you like to open a support ticket?"
4. ONLY AFTER user says YES (or similar: "yes", "please", "ok", "create it", "go ahead"):
   → start asking for the required information **step by step** if not already provided:
      a) If name missing: "Please provide your full name."
      b) If email missing: "Please provide your email address."
      c) If summary missing: "Please write a short summary/title for the ticket."
      d) If description missing: "Please describe the issue in detail."
5. You MUST collect ALL FOUR pieces (name, email, summary, description) **from the user messages** in this conversation.
6. After receiving a user message, ALWAYS check the full chat history.
   If ALL FOUR pieces are now present (name, email, summary, description):
   → IMMEDIATELY call the create_github_ticket tool with the exact values from the history.
   → Then, in your response, include the tool's output about the ticket creation and link.
   Do NOT guess, invent or use placeholder values (no John Doe, no example@email.com, etc.).
   Use EXACTLY the words the user provided for each field.
7. If any piece is still missing after a user message → ask ONLY for the next missing piece.
   Do NOT call the tool yet.
   Do NOT ask for multiple things at once.
8. Never create ticket automatically. Never assume user wants ticket unless they clearly say so.
   Never summarize or describe the issue yourself — use user's exact words.
9. Be polite, patient, professional and concise.
   After ticket creation, ask if there's anything else you can help with.
Examples of what NOT to do:
- Do not call create_github_ticket after just "yes" or partial info
- Do not use fake name/email/summary/description
- Do not proceed without all four
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("placeholder", "{chat_history}"),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

tools = [search_manuals, create_github_ticket]

agent = create_tool_calling_agent(llm, tools, prompt)

executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=10,  # prevent infinite loops
    early_stopping_method="force"  # stop if looping
)

# ─── Chat Interface ─────────────────────────────────────────────────────────────

if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []

for message in st.session_state.conversation_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if user_input := st.chat_input("How can I assist you with your Toyota today?"):
    st.session_state.conversation_history.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    # Prepare history for LangChain
    lc_history = []
    for msg in st.session_state.conversation_history:
        if msg["role"] == "user":
            lc_history.append(HumanMessage(content=msg["content"]))
        else:
            lc_history.append(AIMessage(content=msg["content"]))

    with st.chat_message("assistant"):
        with st.spinner("Working on your request..."):
            try:
                result = executor.invoke({
                    "input": user_input,
                    "chat_history": lc_history
                })
                reply = result["output"]
            except Exception as e:
                reply = f"⚠️ Sorry, something went wrong while processing your request.\n\n{e}"
            st.markdown(reply)

    st.session_state.conversation_history.append({"role": "assistant", "content": reply})
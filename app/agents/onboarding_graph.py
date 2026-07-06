import os
from typing import TypedDict, List
from dotenv import load_dotenv

# Clean Imports
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Load environment variables explicitly
load_dotenv()

# Securely fetch the key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("❌ ERROR: GOOGLE_API_KEY is missing! Check your .env file.")
else:
    print("✅ API Key successfully loaded.")

GUIDELINES_PATH = "app/data"

class PESUOnboardingState(TypedDict):
    name: str
    email: str
    department: str
    campus: str
    status: str
    logs: List[str]


def scheduler_agent(state: PESUOnboardingState) -> PESUOnboardingState:
    state["status"] = "Interview Scheduled"
    state["logs"].append(
        f"[Scheduler] Interview scheduled for {state['name']} "
        f"({state['department']}, {state['campus']} campus)."
    )
    return state


def credential_agent(state: PESUOnboardingState) -> PESUOnboardingState:
    temp_id = f"PESU{abs(hash(state['email'])) % 100000:05d}"
    state["logs"].append(
        f"[Credential] Temporary PESU login ID generated: {temp_id}."
    )
    return state

def _build_retriever():
    # 1. Point to the data directory
    # This assumes 'data' is at the root level next to 'app'
    data_dir = r"C:\Users\jagan\1st_intrenship\app\data"
    
    # 2. Use DirectoryLoader to grab EVERY .txt file in that folder
    # glob="**/*.txt" tells it to look for any .txt file, even in subfolders
    loader = DirectoryLoader(data_dir, glob="**/*.txt", loader_cls=PyPDFLoader)
    documents = loader.load()

    if not documents:
        raise Exception(f"No text files found in {data_dir}. Please add .txt files!")

    # 3. Split all documents into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(documents)

    # 4. Convert chunks to vectors and build the index
    # Try this precise format
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-2", 
        google_api_key=GOOGLE_API_KEY
    )
    vectorstore = FAISS.from_documents(chunks, embeddings)
    
    return vectorstore.as_retriever(search_kwargs={"k": 5})


def followup_agent(state: PESUOnboardingState) -> PESUOnboardingState:
    state["status"] = "Onboarding Processing"

    try:
        retriever = _build_retriever()
        retrieved_docs = retriever.invoke(state["department"])
        retrieved_text = "\n\n".join(doc.page_content for doc in retrieved_docs)

        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=GOOGLE_API_KEY,
            temperature=0.3,
        )

        prompt = f"""
You are an HR onboarding assistant. Write a warm, professional welcome email
to a new candidate. You MUST strictly incorporate the facts below, which were
retrieved from the official onboarding guidelines document. Do not invent
policies or details that are not present in the retrieved facts.

Candidate Details:
- Name: {state['name']}
- Department: {state['department']}
- Campus: {state['campus']}
- Email: {state['email']}

Retrieved Facts from Onboarding Guidelines (department: {state['department']}):
\"\"\"
{retrieved_text}
\"\"\"

Instructions:
- Greet the candidate by name.
- Confirm their department and campus.
- Clearly mention the specific rules/facts retrieved above (do not omit them).
- Ask them to activate their official @pes.edu email address.
- Keep the tone professional and welcoming.
"""

        response = llm.invoke(prompt)
        email_body = response.content

        state["logs"].append(
            f"[Followup] RAG-generated welcome email created using department "
            f"guidelines for '{state['department']}'."
        )
        state["logs"].append(f"[Followup] Email content:\n{email_body}")

    except Exception as e:
        state["logs"].append(
            f"[Followup] RAG pipeline failed, falling back to generic message. "
            f"Error: {str(e)}"
        )
        state["logs"].append(
            f"[Followup] Requesting {state['name']} to activate their "
            f"official @pes.edu email address."
        )

    return state


workflow = StateGraph(PESUOnboardingState)

workflow.add_node("scheduler", scheduler_agent)
workflow.add_node("credential", credential_agent)
workflow.add_node("followup", followup_agent)

workflow.add_edge(START, "scheduler")
workflow.add_edge("scheduler", "credential")
workflow.add_edge("credential", "followup")
workflow.add_edge("followup", END)

hr_ai_engine = workflow.compile()

# --- NEW IMPORTS (Bypassing langchain.chains entirely) ---
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

def get_chat_engine():
    """Builds a conversational RAG chain using modern LCEL."""
    # Reuse your existing FAISS retriever
    retriever = _build_retriever()
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        google_api_key=GOOGLE_API_KEY
    )
    
    template = """You are a helpful HR assistant for PES University (PESU). 
    Use the following pieces of retrieved context to answer the user's question. 
    If the answer is not in the context, say 'I cannot find that information in the official documents.' 
    Keep your answer concise and polite.

    Context: {context}

    Question: {question}"""
    
    prompt = ChatPromptTemplate.from_template(template)

    # Helper function to glue the retrieved paragraphs together
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    # This is the modern LCEL chain! 
    # It pipes the logic: Question -> Search Database -> Format Prompt -> Gemini -> Clean String
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain
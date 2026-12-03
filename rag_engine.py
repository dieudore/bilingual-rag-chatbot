import os
import tempfile
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()

CHROMA_DIR = "./chroma_store"


def get_vectorstore():
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    return Chroma(
        collection_name="bilingual_docs",
        embedding_function=embeddings,
        persist_directory=CHROMA_DIR,
    )


def ingest_uploaded_file(uploaded_file) -> int:
    """Parses, chunks, and indexes an uploaded PDF or TXT file into ChromaDB."""
    suffix = os.path.splitext(uploaded_file.name)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_path = tmp_file.name

    try:
        if suffix == ".pdf":
            loader = PyPDFLoader(tmp_path)
        elif suffix == ".txt":
            loader = TextLoader(tmp_path, encoding="utf-8")
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

        raw_docs = loader.load()
        for doc in raw_docs:
            doc.metadata["source_file"] = uploaded_file.name

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        chunks = splitter.split_documents(raw_docs)

        vectorstore = get_vectorstore()
        vectorstore.add_documents(chunks)
        return len(chunks)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def generate_bilingual_response(
    query: str, chat_history: list[dict], target_language: str = "Auto"
) -> tuple[str, list[str]]:
    """Retrieves relevant chunks and generates a grounded answer in English or French."""
    vectorstore = get_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    retrieved_docs = retriever.invoke(query)

    context_text = "\n\n---\n\n".join(
        [
            f"[Source: {d.metadata.get('source_file', 'Unknown')}, Page: {d.metadata.get('page', 'N/A')}]\n{d.page_content}"
            for d in retrieved_docs
        ]
    )
    sources = sorted(
        list({d.metadata.get("source_file", "Unknown") for d in retrieved_docs})
    )

    if target_language == "French":
        lang_instruction = "Respond strictly in French (Français), even if the context documents are in English."
    elif target_language == "English":
        lang_instruction = "Respond strictly in English, even if the context documents are in French."
    else:
        lang_instruction = (
            "Detect the language of the user's question (English or French) and respond in that exact same language, "
            "translating insights from the context documents if they are in the other language."
        )

    system_prompt = (
        "You are a precise, bilingual (English/French) domain assistant. "
        "Answer the user's question using ONLY the provided context below. "
        "If the answer is not contained in the context, state clearly in the user's language that the uploaded documents do not contain that information.\n\n"
        f"{lang_instruction}\n\n"
        "Context:\n{context}"
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{question}"),
        ]
    )

    # Convert recent MySQL history into LangChain message objects (window of last 6 messages)
    lc_history = []
    for msg in chat_history[-6:]:
        if msg["role"] == "user":
            lc_history.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            lc_history.append(AIMessage(content=msg["content"]))

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
    chain = prompt | llm | StrOutputParser()

    answer = chain.invoke(
        {
            "context": context_text if context_text else "No documents uploaded yet.",
            "history": lc_history,
            "question": query,
        }
    )

    return answer, sources
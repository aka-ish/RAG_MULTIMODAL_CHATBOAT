from dotenv import load_dotenv

load_dotenv()

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_huggingface import HuggingFaceEmbeddings

from langchain_community.vectorstores import Chroma

from langchain_groq import ChatGroq


# =========================
# EMBEDDING MODEL
# =========================

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# =========================
# VECTOR DATABASE
# =========================

vector_db = Chroma(persist_directory="./chroma_db", embedding_function=embedding_model)


# =========================
# LLM
# =========================

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)


# =========================
# STORE PDF TEXT
# =========================


def store_text_in_vector_db(text):

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

    chunks = splitter.split_text(text)

    vector_db.add_texts(chunks)

    return len(chunks)


# =========================
# PDF QUESTION ANSWERING
# =========================


def ask_question(question):

    retriever = vector_db.as_retriever(search_kwargs={"k": 3})

    docs = retriever.invoke(question)

    context = "\n\n".join([doc.page_content for doc in docs])

    prompt = f"""
    Answer the question using ONLY the context below.

    Context:
    {context}

    Question:
    {question}
    """

    response = llm.invoke(prompt)

    return response.content


# =========================
# STORE AUDIO SEGMENTS
# =========================


def store_audio_segments(segments):

    texts = []

    metadatas = []

    for segment in segments:

        texts.append(segment["text"])

        metadatas.append({"start": segment["start"], "end": segment["end"]})

    vector_db.add_texts(texts=texts, metadatas=metadatas)

    return len(texts)


# =========================
# AUDIO QUESTION ANSWERING
# =========================


def ask_audio_question(question):

    retriever = vector_db.as_retriever(search_kwargs={"k": 1})

    docs = retriever.invoke(question)

    if not docs:

        return {"answer": "No relevant content found", "start": None, "end": None}

    best_doc = docs[0]

    return {
        "answer": best_doc.page_content,
        "start": best_doc.metadata.get("start"),
        "end": best_doc.metadata.get("end"),
    }


# =========================
# SUMMARIZATION
# =========================


def generate_summary(text):

    prompt = f"""
    Summarize the following content in concise points.

    Content:
    {text}
    """

    response = llm.invoke(prompt)

    return response.content

import os
from dotenv import load_dotenv
from llama_index.core import (
    Settings, SimpleDirectoryReader, VectorStoreIndex,
    StorageContext, load_index_from_storage, PromptTemplate,
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

load_dotenv()

Settings.llm = GoogleGenAI(model="gemini-3.5-flash-lite")
Settings.embed_model = GoogleGenAIEmbedding(model_name="gemini-embedding-001")
Settings.node_parser = SentenceSplitter(chunk_size=1024, chunk_overlap=100)

PERSIST_DIR = "storage"

if os.path.exists(PERSIST_DIR):
    storage_context = StorageContext.from_defaults(persist_dir=PERSIST_DIR)
    index = load_index_from_storage(storage_context)
else:
    documents = SimpleDirectoryReader("data").load_data()
    index = VectorStoreIndex.from_documents(documents, show_progress=True)
    index.storage_context.persist(persist_dir=PERSIST_DIR)

qa_prompt = PromptTemplate(
    "You are a study assistant for university course notes.\n"
    "Answer ONLY using the context below. Do not use outside knowledge.\n"
    "If the context does not fully answer, share the closest relevant information you found. "
    "Only if nothing relevant is there, reply: \"I couldn't find that in the course notes.\"\n\n"
    "Context:\n{context_str}\n\n"
    "Question: {query_str}\n"
    "Answer:"
)

query_engine = index.as_query_engine(
    similarity_top_k=8,
    text_qa_template=qa_prompt,
)


def ask(question):
    """Return (answer, sources) where sources is a list of (score, text)."""
    response = query_engine.query(question)
    sources = [(n.score, n.text) for n in response.source_nodes]
    return str(response), sources
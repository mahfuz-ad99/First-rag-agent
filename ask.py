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
    print("Loaded saved index.")
else:
    documents = SimpleDirectoryReader("data").load_data()
    index = VectorStoreIndex.from_documents(documents, show_progress=True)
    index.storage_context.persist(persist_dir=PERSIST_DIR)
    print("Index saved.")

# Grounded prompt: the model may only use the retrieved context
qa_prompt = PromptTemplate(
    "You are a study assistant for university course notes.\n"
    "Answer ONLY using the context below. Do not use outside knowledge.\n"
    "If the answer is not in the context, reply exactly: "
    "\"I couldn't find that in the course notes.\"\n\n"
    "Context:\n{context_str}\n\n"
    "Question: {query_str}\n"
    "Answer:"
)

query_engine = index.as_query_engine(
    similarity_top_k=4,
    text_qa_template=qa_prompt,
)

print("\nAsk questions about your document. Type 'exit' to quit.")
while True:
    question = input("\nYour question: ").strip()
    if question.lower() in ("exit", "quit", ""):
        break

    response = query_engine.query(question)
    print("\nAnswer:\n", response)

    print("\nSources:")
    for n in response.source_nodes:
        score = f"{n.score:.2f}" if n.score is not None else "n/a"
        print(f"  - score {score}: {n.text[:100]!r}...")
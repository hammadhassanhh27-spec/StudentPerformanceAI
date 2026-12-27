from pathlib import Path
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

documents = []

for file in sorted(Path("knowledge_base").glob("*.txt")):
    text = file.read_text(encoding="utf-8")

    documents.append(
        Document(
            page_content=text,
            metadata={"source": file.name}
        )
    )

splitter = RecursiveCharacterTextSplitter(
    chunk_size=350,
    chunk_overlap=60
)

chunks = splitter.split_documents(documents)

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"}
)

vector_db = Chroma(
    collection_name="student_knowledge",
    embedding_function=embeddings,
    persist_directory="rag/chroma_db"
)

vector_db.add_documents(
    chunks,
    ids=[f"chunk_{i}" for i in range(len(chunks))]
)

print("Vector database created successfully")
print("Total chunks:", len(chunks))
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"}
)

vector_db = Chroma(
    collection_name="student_knowledge",
    embedding_function=embeddings,
    persist_directory="rag/chroma_db"
)


def retrieve_material(subject):

    source = "_".join(subject.lower().split()) + ".txt"

    results = vector_db.similarity_search(
        subject + " study recommendations",
        k=2,
        filter={"source": source}
    )

    return results


if __name__ == "__main__":

    subject = input("Enter subject name: ")

    results = retrieve_material(subject)

    if not results:
        print("No study material available.")

    for doc in results:
        print("\nSource:", doc.metadata["source"])
        print(doc.page_content)
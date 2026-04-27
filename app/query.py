import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")

def format_docs(docs):
    return "\n\n".join(
        f"Source: {doc.metadata.get('source', '')}\nContent: {doc.page_content}"
        for doc in docs
    )

def get_chain():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    vectorstore = PineconeVectorStore(
        index_name=INDEX_NAME,
        embedding=embeddings,
    )

    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.2,
    )

    prompt = PromptTemplate.from_template("""
You are a real estate market analyst.
Answer the question based only on the context below.
Always cite the source URL at the end of your answer.
If the context does not contain enough information, say "I don't have enough information."

Context:
{context}

Question:
{question}

Answer:
""")

    chain = prompt | llm | StrOutputParser()

    return chain, retriever

def query(question: str) -> dict:
    chain, retriever = get_chain()

    docs = retriever.invoke(question)
    context = format_docs(docs)
    answer = chain.invoke({"context": context, "question": question})

    sources = list(set(
        doc.metadata.get("source", "")
        for doc in docs
        if doc.metadata.get("source")
    ))

    return {
        "answer": answer,
        "sources": sources,
        "contexts": [doc.page_content for doc in docs],
    }
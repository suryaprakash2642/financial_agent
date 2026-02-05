from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough


def build_rag(vectorstore):
    """Build RAG chain using vector store retrieval"""
    
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    def rag_answer(question):
        """Simple RAG that retrieves and returns relevant context"""
        docs = retriever.invoke(question)  # Use invoke instead of get_relevant_documents
        context = format_docs(docs)
        
        # Return context as the answer
        return context if context.strip() else "No relevant financial data found for this question."
    
    # Return the simple function as the chain
    return rag_answer

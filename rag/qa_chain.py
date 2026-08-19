from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.chains import RetrievalQA
from config import GOOGLE_API_KEY, CHAT_MODEL, LLM_TEMPERATURE, TOP_K

_llm = None


def get_llm():
    global _llm
    if _llm is None:
        _llm = ChatGoogleGenerativeAI(
            model=CHAT_MODEL,
            google_api_key=GOOGLE_API_KEY,
            temperature=LLM_TEMPERATURE,
        )
    return _llm


def get_answer(store, filter_dict: dict, query: str):
    retriever = store.as_retriever(
        search_kwargs={"k": TOP_K, "filter": filter_dict}
    )
    qa_chain = RetrievalQA.from_chain_type(
        llm=get_llm(),
        retriever=retriever,
        return_source_documents=True,
    )
    result = qa_chain.invoke({"query": query})
    return result["result"], result["source_documents"]

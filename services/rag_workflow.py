from langgraph.graph import StateGraph, END
from services.embedding_service import EmbeddingService
from services.document_store import DocumentStore


class RAGWorkflow:
    
    def __init__(self, embedding_service: EmbeddingService, document_store: DocumentStore):
        self.embedding_service = embedding_service
        self.document_store = document_store
        self.chain = self._build_workflow()
    
    def _retrieve_node(self, state: dict) -> dict:
        query = state["question"]
        query_embedding = self.embedding_service.embed(query)
        results = self.document_store.search(query_embedding, limit=2)
        state["context"] = results
        return state
    
    def _answer_node(self, state: dict) -> dict:
        ctx = state["context"]
        if ctx:
            answer = f"I found this: '{ctx[0][:100]}...'"
        else:
            answer = "Sorry, I don't know."
        state["answer"] = answer
        return state
    
    def _build_workflow(self):
       
        workflow = StateGraph(dict)
        workflow.add_node("retrieve", self._retrieve_node)
        workflow.add_node("answer", self._answer_node)
        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "answer")
        workflow.add_edge("answer", END)
        return workflow.compile()
    
    def invoke(self, question: str) -> dict:
        return self.chain.invoke({"question": question})
    
    def is_ready(self) -> bool:
        return self.chain is not None


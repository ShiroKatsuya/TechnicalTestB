import time
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.embedding_service import EmbeddingService
from services.document_store import DocumentStore
from services.rag_workflow import RAGWorkflow


router = APIRouter()


class QuestionRequest(BaseModel):
    question: str


class DocumentRequest(BaseModel):
    text: str


def create_routes(
    embedding_service: EmbeddingService,
    document_store: DocumentStore,
    rag_workflow: RAGWorkflow
):

    
    @router.post("/ask")
    def ask_question(req: QuestionRequest):
        """Handle question-answering requests."""
        start = time.time()
        try:
            result = rag_workflow.invoke(req.question)
            return {
                "question": req.question,
                "answer": result["answer"],
                "context_used": result.get("context", []),
                "latency_sec": round(time.time() - start, 3)
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @router.post("/add")
    def add_document(req: DocumentRequest):
        """Add a new document to the store."""
        try:
            embedding = embedding_service.embed(req.text)
            doc_id = document_store.add_document(req.text, embedding)
            return {"id": doc_id, "status": "added"}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @router.get("/status")
    def status():
        """Get the status of the system components."""
        return {
            "qdrant_ready": document_store.is_ready(),
            # "in_memory_docs_count": document_store.count(), #This is number of documents in memory
            "in_memory_docs_count": len(document_store._documents), #This caused every new document to overwrite ID `0`.
            "graph_ready": rag_workflow.is_ready()
        }
    
    return router


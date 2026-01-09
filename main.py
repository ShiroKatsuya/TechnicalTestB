from fastapi import FastAPI
from services.embedding_service import EmbeddingService
from services.document_store import DocumentStore
from services.rag_workflow import RAGWorkflow
from api.routes import create_routes


# Initialize services
embedding_service = EmbeddingService(vector_size=128)

# DocumentStore handles fallback to in-memory automatically
document_store = DocumentStore()

# Create RAG workflow
rag_workflow = RAGWorkflow(embedding_service, document_store)

# Create FastAPI app and wire up routes
app = FastAPI(title="Learning RAG Demo")
router = create_routes(embedding_service, document_store, rag_workflow)
app.include_router(router)


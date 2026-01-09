First I Want To Understand The Code Then I will create a new directory for the project and initialize a git repository, then I will create a virtual environment and activate it. Then I will create a requirements.txt file and install the required packages. Then I will run file main.py. After Running The Code Had Error pydantic V1 functionality isn't compatible with Python 3.14 or greater (⚠️Qdrant not available. Falling back to in-memory list.)

Details Error :
DeprecationWarning: `recreate_collection` method is deprecated and will be removed in the future. Use `collection_exists` to check collection existence and `create_collection` instead.
. Lemme check the code and try to fix it, I get it that code error in line 24 to "except Exception as e" from try except block, line 44 and line 104. I think I Should update the code to make it compatible with Python 3.14 or greater. Check documentations of qdrant to update the code.
Documentation Available For Fix This Apporach : https://qdrant.tech/documentation/concepts/collections/ & https://qdrant.tech/documentation/concepts/search/ 
After serverval times I get it to update the code to make it compatible with Python 3.14 or greater. Then I will run file main.py. After running the code I get it that code is running successfully. 

Then I want run this code in localhost use uvicorn main:app --reload (the purpose of this is to run the code if any changes are made to the code then it will run the code automatically without restarting the server)

After running the code I get it that code is running successfully. But Wait I get it that code is running successfully but I want to test it.

Reading Code Base Again Oh This I Can Access Endpoints Available In The Code Base :
API docs: http://127.0.0.1:8000/docs (this is a swagger ui)
Ask endpoint: POST to http://127.0.0.1:8000/ask (this is a ask endpoint)
Add document: POST to http://127.0.0.1:8000/add (this is a add document endpoint)
Status endpoint: http://127.0.0.1:8000/status (this is a status endpoint)
Response Every Single Endpoint :

Status endpoint: http://127.0.0.1:8000/ask
{
  "question": "hi",
  "answer": "Sorry, I don't know.",
  "context_used": [],
  "latency_sec": 0.007
}

Status endpoint: http://127.0.0.1:8000/add
{
  "id": 0,
  "status": "added"
}

Status endpoint: http://127.0.0.1:8000/status
{
  "qdrant_ready": False,
  "in_memory_docs_count": 1,
  "graph_ready": True
}

Hmm... qdrant_ready is False, Should I Running Qdrant Server?

I think I need to install Qdrant Locally on Windows (Without Docker)

Install Qdrant Locally on Windows (Without Docker)
Download Qdrant Windows binary from GitHub
 Extract to local folder
 Run Qdrant server
 Verify Qdrant is accessible on port 6333
 Test FastAPI app with Qdrant

Check Qdrant is running on port 6333

use (C:\qdrant > .\qdrant.exe)
successfully running qdrant server :
Version: 1.13.2, build: 80bfc03a
Access web UI at http://localhost:6333/

Running Every Single Endpoint :

Status endpoint: http://127.0.0.1:8000/ask
{
  "question": "hi",
  "answer": "Sorry, I don't know.",
  "context_used": [],
  "latency_sec": 0.007
}

Status endpoint: http://127.0.0.1:8000/add
{
  "id": 0,
  "status": "added"
}

Status endpoint: http://127.0.0.1:8000/status
{
  "qdrant_ready": False,
  "in_memory_docs_count": 1,
  "graph_ready": True
}

Hmm.. qdrant_ready is still False.

I want investigate this issue.

I will check some of the code that I previously fixed, lines 24, 44, and 104. I will look for a way to configure QDRANT rather than fixing the problem.
Ah. I understand how to configure QDRANT here:

https://airbyte.com/tutorials/beginners-guide-to-qdrant

This is my approach:
1. The code used a literal string `"{collection_name}"` instead of the variable `collection_name` ("demo_collection").
2. It attempted to `create_collection` every time, which crashes if the collection already exists.
- Corrected the variable usage.
- Added a check `if not qdrant.collection_exists(...)` to only create the collection if it's missing.
`doc_id = len(docs_memory)` is always `0` when Qdrant is enabled (because we stop adding to the memory list). This caused every new document to overwrite ID `0`.
Query Qdrant for the current count to generate a sequential ID.
if USING_QDRANT:
    doc_id = qdrant.count(collection_name=collection_name).count
Expected Approaches:
Qdrant Ready: `True`

Running Every Single Endpoint : After running Qdrant server

Status : 
PS C:\qdrant> .\qdrant.exe
           _                 _    
  __ _  __| |_ __ __ _ _ __ | |_  
 / _` |/ _` | '__/ _` | '_ \| __| 
| (_| | (_| | | | (_| | | | | |_  
 \__, |\__,_|_|  \__,_|_| |_|\__| 
    |_|

Version: 1.13.2, build: 80bfc03a
Access web UI at http://localhost:6333/dashboard   


Running Every Single Endpoint (After 7 Testing) :

Status endpoint: http://127.0.0.1:8000/ask

{
  "question": "Siapa Rizky Sulaeman",
  "answer": "I found this: 'Qdrant is a vector database...'",
  "context_used": [
    "Qdrant is a vector database",
    "Refactoring makes code cleaner and easier to maintain."
  ],
  "latency_sec": 2.062
}

Status endpoint: http://127.0.0.1:8000/add

{
  "id": 7,
  "status": "added"
}

Status endpoint: http://127.0.0.1:8000/status

{
  "qdrant_ready": true,
  "in_memory_docs_count": 0,
  "graph_ready": true
}

I think every single endpoint is working fine. what is next ?

Lemme check README.md file again just foucus on this line "Your goal:".
please pay attention to this :
📤 Submission Guidelines 
Please provide: 
A refactored version of the code (you may split into multiple files)
A short notes.md (1–3 paragraphs) explaining:
Your main design decisions
One trade-off you considered
How your version improves maintainability

Checkpoint :
Redesign around these responsibilities
Consider creating classes like: 
EmbeddingService
DocumentStore
RagWorkflow
API router or controller


Refactoring Notes 

Once everything was working properly, I prepared to restructure the code. My decision was to separate the code into separate modules based on their respective responsibilities. I created three main service classes: `EmbeddingService` for generating embeddings, `DocumentStore` for handling Qdrant with automatic fallback to memory, and `RAGWorkflow` for handling the LangGraph pipeline. The API routes are now in a separate module connected to `main.py`. This separation makes it clear what each part does. I kept `DocumentStore` as a single class rather than using an abstract base class because this simplifies the fallback code, which is already integrated directly into the class, eliminating the need for a separate implementation.

The consideration I weighed was whether to directly create a service instance in `main.py`. I chose a simpler approach by creating an instance in `main.py` so that the code would be easier to maintain.

This refactored version improves maintainability in several ways. Each class has a single responsibility, so when I need to change how embeddings work, I only need to change `EmbeddingService`. Second, the `DocumentStore` class handles both Qdrant and the in-memory fallback internally, which I use to count documents in memory and check for document overwrites.



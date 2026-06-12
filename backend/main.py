import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from backend.agent_backend.routre import chat
from backend.knowledge_backend.service.router import fileUpload

app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.include_router(fileUpload.router)
app.include_router(chat.router)
if __name__ == '__main__':
    uvicorn.run(app, host="127.0.0.1", port=8001)
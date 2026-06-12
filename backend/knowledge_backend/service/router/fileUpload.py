import os
import tempfile

from fastapi import APIRouter, UploadFile, File

from backend.knowledge_backend.repositories.rag_ralate.Document_Ingestion import Ingestion
from backend.knowledge_backend.repositories.rag_ralate.retrieve import Retrieve
from backend.knowledge_backend.schema.response import file_response, speak_request, speakResponse
from backend.knowledge_backend.utils.llm import LLM

router=APIRouter()
integer=Ingestion()
retrieve=Retrieve()
llm=LLM()
@router.post("/api/upload",response_model=file_response)
async def file_upload(file:UploadFile=File(...)):
    try:
        #获取文件后缀
        file_suffix=os.path.splitext(file.filename)[1]
        file_path=""
        #处理临时文件
        with tempfile.NamedTemporaryFile(delete=False,suffix=file_suffix) as temp_file:
            content=await file.read()
            temp_file.write(content)
            temp_file.flush()
            #获取临时文件路径
            file_path=temp_file.name
            total = await integer.load_documents(file_path)
            return file_response(
                status="success",
                message=f"上传成功，入库 {total} 条切片",
                file_name=file.filename,
                chunks_added=total
            )
    except Exception as e:
        print(f"上传失败: {e}")
        raise
    finally:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)

@router.post("/api/query",response_model=speakResponse)
async def query(query:speak_request):
    question=query.question
    if not question:
        raise ValueError("请输入问题")
    content=await retrieve.serch(question)
    response=await llm.generate_answer(question,content)
    return speakResponse(
        question=question,
        answer=response
    )
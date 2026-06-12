from pydantic import BaseModel


class file_response(BaseModel):
    """文件上传响应模型"""
    status:str
    message:str
    file_name:str
    chunks_added:int

class speakResponse(BaseModel):
    """对话模型"""
    question:str
    answer:str

class speak_request(BaseModel):
    """对话请求模型"""
    question:str
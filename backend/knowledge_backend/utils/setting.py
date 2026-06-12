import os

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict
load_dotenv()
class Settings(BaseSettings):
    API_KEY: str=os.environ.get("DEEPSEEK_API_KEY")
    BASE_URL: str=os.environ.get("DEEPSEEK_BASE_URL")
    EMBEDDING_MODEL: str=os.environ.get("EMBEDDING_MODEL")

    _current_dir=os.path.dirname(os.path.abspath(__file__))
    _projiect_root=os.path.dirname(_current_dir)
    CRAWL_OUTPUT_DIR: str=os.path.join(_projiect_root, "data","crawl")
settings=Settings()
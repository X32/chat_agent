from pydantic import BaseModel
from typing import List, Dict

class ChatRequest(BaseModel):
    user_id: str
    messages: List[Dict[str, str]] 
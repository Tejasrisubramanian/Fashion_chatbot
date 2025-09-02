from fastapi import APIRouter, Depends
from Backend import utils, models
import random

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/")
def chat(user_msg: str, current_user: models.User = Depends(utils.get_current_user)):
    replies = [
        "I can help you find fashion products!",
        "What are you looking for today?",
        "Check out our new arrivals 👗👟"
    ]
    return {"response": random.choice(replies)}
 

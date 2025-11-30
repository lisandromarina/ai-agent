from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from agent.agent import ChatGPTAgent
from utils.logger import setup_logger  # import your logger setup
from tools.calendar_service import check_and_book


router = APIRouter()
agent = ChatGPTAgent()

logger = setup_logger()  # pass module name for context

class PromptRequest(BaseModel):
    prompt: str

@router.post("/chat")
async def chat_with_agent(request: PromptRequest):
    logger.info(f"Received chat request with prompt: {request.prompt!r}")
    try:
        booking_details = await agent.generate_response(request.prompt)

        # If GPT asks a follow-up question, just return it
        if isinstance(booking_details, str):
            logger.info(f"GPT follow-up question: {booking_details}")
            return {"status": "pending", "message": booking_details}

        # Otherwise, proceed with booking
        response = check_and_book(booking_details)
        logger.info(f"Booking response: {response}")
        return {"status": "success", "message": "Booked successfully!"}

    except Exception as e:
        logger.exception("Error while generating response")
        raise HTTPException(status_code=500, detail=str(e))

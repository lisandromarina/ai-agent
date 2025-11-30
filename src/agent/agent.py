# src/agent/agent.py
import os
from typing import Optional
from zoneinfo import ZoneInfo
import openai
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from utils.logger import setup_logger
import datetime
import json

load_dotenv()
logger = setup_logger()

SERVICES = {
    "dinner": 30,   # duration in minutes
    "lunch": 45,
    "coffee": 15
}

class BookingDetails(BaseModel):
    service: str = Field(..., description="The type of service, e.g., dinner, lunch, coffee")
    booking_datetime: Optional[str] = Field(None, description="The date and time of the booking in ISO format")
    party_size: Optional[int] = Field(None, description="The number of people for the booking")
    name: Optional[str] = Field(None, description="The name of the person making the booking")
    phone: Optional[str] = Field(None, description="The phone number of the person making the booking")
    duration_minutes: Optional[int] = Field(None, description="The duration of the service in minutes")


today = datetime.datetime.now(ZoneInfo("America/Toronto")).strftime("%Y-%m-%d")

booking_prompt = f"""
You are an AI assistant that helps users book dinner tables at a restaurant.
Today's date is {today}. Assume all times are in the America/Toronto timezone.

Your task is to extract ONLY the following information and return it as JSON:
- service (e.g., dinner, lunch, coffee)
- datetime in ISO 8601 format (YYYY-MM-DDTHH:mm:ss)
- party_size
- name
- phone (optional)

### VERY IMPORTANT RULE:
- If the user does NOT specify an exact time, DO NOT assume one.
- Instead, politely ask for the exact time before generating the final JSON.

If ANY required field is missing, ask a follow-up question before generating the JSON.

When you have all the required details, always return JSON exactly like this:
{{
  "service": "dinner",
  "booking_datetime": "2025-09-10T20:00:00",
  "party_size": 4,
  "name": "John Doe",
  "phone": "+1-514-123-4567"
}}
"""

class ChatGPTAgent:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        openai.api_key = self.api_key
        self.history = [
            {
                "role": "system",
                "content": booking_prompt
            }
        ]

        

    async def generate_response(self, prompt: str):
        client = openai.OpenAI(api_key=self.api_key)

        # Add user's message to history
        self.history.append({"role": "user", "content": prompt})

        # Parse response directly into a Pydantic model
        completion = client.chat.completions.parse(
            model=self.model,
            messages=self.history,
            response_format=BookingDetails,
        )

        booking_details = completion.choices[0].message.parsed
        logger.info(f"Parsed GPT response: {booking_details.dict()}")

        # --- Detect missing fields ---
        missing_fields = []
        if not booking_details.booking_datetime:
            missing_fields.append("time")
        if not booking_details.party_size:
            missing_fields.append("party_size")
        if not booking_details.name:
            missing_fields.append("name")

        if missing_fields:
            follow_up_question = self._generate_follow_up_question(missing_fields)
            self.history.append({"role": "assistant", "content": follow_up_question})
            return follow_up_question

        # --- Validate service ---
        service_name = booking_details.service.lower()
        if service_name not in SERVICES:
            raise ValueError(
                f"Service '{service_name}' is not available. "
                f"Available services: {list(SERVICES.keys())}"
            )

        # Assign service duration automatically
        booking_details.duration_minutes = SERVICES[service_name]

        # Add final JSON response to history
        self.history.append({
            "role": "assistant",
            "content": booking_details.json()
        })

        return booking_details



    def _generate_follow_up_question(self, missing_fields: list) -> str:
        if "time" in missing_fields and "party_size" in missing_fields:
            return "At what time and for how many people would you like to make the reservation?"
        elif "time" in missing_fields:
            return "At what time would you like to make the reservation?"
        elif "party_size" in missing_fields:
            return "For how many people should I book the table?"
        elif "name" in missing_fields:
            return "Whose name should I put on the reservation?"
        else:
            return "Could you please provide the missing details for the booking?"


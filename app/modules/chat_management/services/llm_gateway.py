import aiohttp
from app.modules.chat_management.services.chat_service import ChatService
class LLMGateway:
    def __init__(self, api_key: str, chat_service: ChatService):
        self.api_key = api_key
        self.chat_service = chat_service

    async def call_model(self, session_id: int, user_message: str, model: str = "gemini-pro"):
        # Save user message
        await self.chat_service.add_user_message(session_id, user_message)

        # url = "https://gemini.api.endpoint/v1/completions"
        # headers = {"Authorization": f"Bearer {self.api_key}"}
        # payload = {"model": model, "prompt": user_message, "max_tokens": 4096}
        #
        # async with aiohttp.ClientSession() as session:
        #     async with session.post(url, json=payload, headers=headers) as resp:
        #         if resp.status != 200:
        #             raise Exception(f"LLM API Error {resp.status}")
        #         data = await resp.json()
        #         assistant_response = data.get("text", "")
        assistant_response = "Hello how can I help you today?"
        # Save assistant message
        await self.chat_service.add_assistant_message(session_id, assistant_response)
        return assistant_response

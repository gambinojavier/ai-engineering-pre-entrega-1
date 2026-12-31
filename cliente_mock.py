import asyncio
from base import BaseLLMClient
from schemas import ModelResponse


class MockClient(BaseLLMClient):
    model = "mock-local"

    def responder(self, messages):
        pregunta = next((m.content for m in reversed(messages) if m.role == "user"), "")
        if "entropía" in pregunta.lower() or "entropia" in pregunta.lower():
            return "[Mock] La entropía mide cuántas configuraciones microscópicas son compatibles con el estado de un sistema."
        return f"[Mock] Respuesta simulada a: {pregunta}"

    async def generate(self, messages, params):
        await asyncio.sleep(0.1)
        return ModelResponse(provider="mock", content=self.responder(messages))

    async def stream(self, messages, params):
        palabras = self.responder(messages).split(" ")
        for i, palabra in enumerate(palabras):
            await asyncio.sleep(0.02)
            yield palabra if i == 0 else " " + palabra

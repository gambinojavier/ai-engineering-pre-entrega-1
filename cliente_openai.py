from openai import AsyncOpenAI
from base import BaseLLMClient
from config import settings, obtener_clave
from schemas import ModelResponse


class OpenAIClient(BaseLLMClient):
    def __init__(self):
        self.model = settings.openai_model
        self.client = AsyncOpenAI(
            api_key=obtener_clave(settings.openai_api_key, "OPENAI_API_KEY"),
            max_retries=0, timeout=settings.timeout_seconds
        )

    def opciones(self, messages, params):
        datos = {
            "model": self.model,
            "messages": [m.model_dump() for m in messages],
            "max_completion_tokens": params.max_tokens
        }

        # Desactivar razonamiento en GPT-6 Luna.
        if self.model.startswith("gpt-6-luna"):
            datos["reasoning_effort"] = "none"

        # Agregar temperatura si está configurada.
        if params.temperature is not None:
            datos["temperature"] = params.temperature
        return datos

    async def generate(self, messages, params):
        respuesta = await self.client.chat.completions.create(
            **self.opciones(messages, params)
        )
        texto = respuesta.choices[0].message.content if respuesta.choices else None
        if not texto or not texto.strip():
            raise ValueError("Respuesta sin texto")
        return ModelResponse(provider="openai", content=texto)

    async def stream(self, messages, params):
        flujo = await self.client.chat.completions.create(
            **self.opciones(messages, params), stream=True
        )
        async with flujo:
            async for parte in flujo:
                if parte.choices and parte.choices[0].delta.content:
                    yield parte.choices[0].delta.content

    async def close(self):
        await self.client.close()

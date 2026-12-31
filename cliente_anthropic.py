from anthropic import AsyncAnthropic
from base import BaseLLMClient
from config import settings, obtener_clave
from schemas import ModelResponse


def separar_system(messages):
    # Claude recibe system aparte de los mensajes de conversación.
    system = "\n".join(m.content for m in messages if m.role == "system")
    resto = [m.model_dump() for m in messages if m.role != "system"]
    return system, resto


class AnthropicClient(BaseLLMClient):
    def __init__(self):
        self.model = settings.anthropic_model
        self.client = AsyncAnthropic(
            api_key=obtener_clave(settings.anthropic_api_key, "ANTHROPIC_API_KEY"),
            max_retries=0, timeout=settings.timeout_seconds
        )

    async def generate(self, messages, params):
        system, resto = separar_system(messages)
        # No enviamos temperature: permite usar los modelos nuevos de Claude.
        respuesta = await self.client.messages.create(
            model=self.model, system=system, messages=resto,
            max_tokens=params.max_tokens
        )
        texto = "".join(b.text for b in respuesta.content if b.type == "text")
        if not texto.strip():
            raise ValueError("Respuesta sin texto")
        return ModelResponse(provider="anthropic", content=texto)

    async def stream(self, messages, params):
        system, resto = separar_system(messages)
        async with self.client.messages.stream(
            model=self.model, system=system, messages=resto,
            max_tokens=params.max_tokens
        ) as flujo:
            async for parte in flujo.text_stream:
                yield parte

    async def close(self):
        await self.client.close()

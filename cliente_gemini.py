from contextlib import aclosing
from google import genai
from google.genai import types
from base import BaseLLMClient
from config import settings, obtener_clave
from schemas import ModelResponse


class GeminiClient(BaseLLMClient):
    def __init__(self):
        self.model = settings.gemini_model
        self.client = genai.Client(
            api_key=obtener_clave(settings.gemini_api_key, "GEMINI_API_KEY"),
            http_options=types.HttpOptions(
                timeout=int(settings.timeout_seconds * 1000),
                retry_options=types.HttpRetryOptions(attempts=1)
            )
        )
        self.aio = self.client.aio

    def preparar(self, messages, params):
        system = "\n".join(m.content for m in messages if m.role == "system")
        contenidos = []
        for mensaje in messages:
            if mensaje.role != "system":
                # Gemini llama model al rol assistant.
                rol = "model" if mensaje.role == "assistant" else "user"
                contenidos.append(types.Content(
                    role=rol, parts=[types.Part.from_text(text=mensaje.content)]
                ))
        opciones = types.GenerateContentConfig(
            system_instruction=system or None,
            temperature=params.temperature,
            max_output_tokens=params.max_tokens
        )
        return contenidos, opciones

    async def generate(self, messages, params):
        contenidos, opciones = self.preparar(messages, params)
        respuesta = await self.aio.models.generate_content(
            model=self.model, contents=contenidos, config=opciones
        )
        if not respuesta.text or not respuesta.text.strip():
            raise ValueError("Respuesta sin texto")
        return ModelResponse(provider="gemini", content=respuesta.text)

    async def stream(self, messages, params):
        contenidos, opciones = self.preparar(messages, params)
        flujo = await self.aio.models.generate_content_stream(
            model=self.model, contents=contenidos, config=opciones
        )
        async with aclosing(flujo):
            async for parte in flujo:
                if parte.text:
                    yield parte.text

    async def close(self):
        try:
            await self.aio.aclose()
        finally:
            self.client.close()

import asyncio
from contextlib import aclosing
import anthropic
import openai
import httpx
from google.genai import errors
from base import BaseLLMClient
from config import settings, ConfigError
from schemas import ModelResponse
from cliente_openai import OpenAIClient
from cliente_anthropic import AnthropicClient
from cliente_gemini import GeminiClient
from cliente_mock import MockClient


def crear_cliente(proveedor=None) -> BaseLLMClient:
    proveedor = proveedor or settings.llm_provider
    if proveedor == "openai":
        return OpenAIClient()
    if proveedor == "anthropic":
        return AnthropicClient()
    if proveedor == "gemini":
        return GeminiClient()
    if proveedor == "mock":
        return MockClient()
    raise ConfigError("Proveedor desconocido")


def es_error_temporal(error):
    # Red, timeout, límite de peticiones y errores recuperables del servidor.
    if isinstance(error, (TimeoutError, ConnectionError, httpx.TimeoutException,
                          httpx.NetworkError, httpx.RemoteProtocolError,
                          openai.APIConnectionError, anthropic.APIConnectionError)):
        return True

    if isinstance(error, (openai.APIStatusError, anthropic.APIStatusError)):
        codigo = error.status_code
    elif isinstance(error, errors.APIError):
        codigo = error.code
    else:
        return False

    return codigo in (408, 429, 500, 502, 503, 504, 529)


class AsyncLLMManager:
    def __init__(self, proveedor=None):
        self.cliente = crear_cliente(proveedor)
        self.model = self.cliente.model
        self.intentos = settings.max_attempts
        self.timeout = settings.timeout_seconds

    async def reintentar(self, error, intento):
        # No mostramos el mensaje original del SDK: podría contener secretos.
        print(f"Error {type(error).__name__}. Intento {intento}/{self.intentos}.")
        if not es_error_temporal(error) or intento == self.intentos:
            return False
        await asyncio.sleep(2 ** intento)  # 2, 4 segundos...
        return True

    async def generate(self, messages, params) -> ModelResponse | None:
        for intento in range(1, self.intentos + 1):
            try:
                async with asyncio.timeout(self.timeout):
                    return await self.cliente.generate(messages, params)
            except Exception as error:
                if not await self.reintentar(error, intento):
                    return None
        return None

    async def stream(self, messages, params):
        for intento in range(1, self.intentos + 1):
            recibido = False
            limite = asyncio.get_running_loop().time() + self.timeout
            try:
                async with aclosing(self.cliente.stream(messages, params)) as flujo:
                    while True:
                        restante = limite - asyncio.get_running_loop().time()
                        if restante <= 0:
                            raise TimeoutError()
                        try:
                            # El timeout cubre la espera de cada fragmento,
                            # sin dejar un contexto abierto durante yield.
                            async with asyncio.timeout(restante):
                                parte = await anext(flujo)
                        except StopAsyncIteration:
                            break
                        if parte:
                            recibido = True
                            yield parte

                if not recibido:
                    raise ValueError("Streaming sin texto")
                return
            except Exception as error:
                # Si ya salió texto, reintentar podría duplicarlo.
                if recibido:
                    raise RuntimeError("Streaming interrumpido: respuesta incompleta.") from None
                if not await self.reintentar(error, intento):
                    raise RuntimeError("No se pudo completar el streaming.") from None

    async def close(self):
        await self.cliente.close()

from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from schemas import ChatMessage, ModelConfig, ModelResponse


class BaseLLMClient(ABC):
    # Todos los clientes respetan estas mismas operaciones.
    @abstractmethod
    async def generate(self, messages: list[ChatMessage], params: ModelConfig) -> ModelResponse:
        pass

    @abstractmethod
    def stream(self, messages: list[ChatMessage], params: ModelConfig) -> AsyncGenerator[str, None]:
        pass

    # Los clientes reales cierran su conexión; el Mock no tiene ninguna.
    async def close(self):
        pass

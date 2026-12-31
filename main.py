import asyncio
import argparse
import time
from contextlib import aclosing

PREGUNTA = "¿Qué es la entropía?"
SYSTEM = "Sos un profesor. Respondé en español, de forma clara, concisa y directa en no más de 80 palabras."
TEMPERATURE = 0.7  # Usar None para modelos que no admiten temperatura personalizada.
MAX_TOKENS = 250
MODO_PERSONAL = "2"  # 1 = normal, 2 = streaming, 3 = mixto


def elegir_proveedor(predeterminado):
    proveedores = {"1": "openai", "2": "anthropic", "3": "gemini", "4": "mock"}
    print("1. OpenAI | 2. Anthropic | 3. Gemini | 4. Mock")
    while True:
        opcion = input(f"Proveedor [Enter: {predeterminado}]: ").strip()
        if not opcion:
            return predeterminado
        if opcion in proveedores:
            return proveedores[opcion]
        print("Elegí una opción entre 1 y 4.")


def elegir_modo():
    while True:
        opcion = input("Respuesta: 1. Normal | 2. Streaming | 3. Mixto: ").strip()
        opcion = opcion or MODO_PERSONAL
        if opcion in ("1", "2", "3"):
            return opcion
        print("Elegí 1, 2 o 3.")


async def consultar(manager, mensajes, params, modo):
    correcto = True
    if modo in ("1", "3"):
        print("\n--- Modo normal ---")
        inicio = time.perf_counter()
        respuesta = await manager.generate(mensajes, params)
        if respuesta is None:
            print("No se obtuvo respuesta.")
            return False
        else:
            print(respuesta.content)
            print(f"Tiempo: {time.perf_counter() - inicio:.2f}s")

    if modo in ("2", "3"):
        print("\n--- Modo streaming ---")
        inicio = time.perf_counter()
        primero = None
        fragmentos = 0
        try:
            async with aclosing(manager.stream(mensajes, params)) as flujo:
                async for parte in flujo:
                    if primero is None:
                        primero = time.perf_counter() - inicio
                    print(parte, end="", flush=True)
                    fragmentos += 1
            print(f"\nPrimer fragmento: {primero:.2f}s | Fragmentos: {fragmentos}")
            print(f"Tiempo: {time.perf_counter() - inicio:.2f}s")
        except RuntimeError as error:
            # El manager solo genera mensajes propios, sin datos del SDK.
            print(f"\n{error}")
            correcto = False
    return correcto


async def main(personal=False):
    from config import settings, ConfigError
    from schemas import ChatMessage, ModelConfig
    from fabrica import AsyncLLMManager

    proveedor = settings.llm_provider
    pregunta = PREGUNTA
    modo = "3"  # La demostración de clase muestra las dos respuestas.

    if personal:
        proveedor = elegir_proveedor(proveedor)
        pregunta = input("Pregunta: ").strip() or PREGUNTA
        modo = elegir_modo()

    mensajes = [
        ChatMessage(role="system", content=SYSTEM),
        ChatMessage(role="user", content=pregunta)
    ]
    params = ModelConfig(temperature=TEMPERATURE, max_tokens=MAX_TOKENS)

    try:
        manager = AsyncLLMManager(proveedor)
    except ConfigError as error:
        print(error)
        return 1

    try:
        print(f"\nProveedor: {proveedor} | Modelo: {manager.model}")
        temperatura = params.temperature if proveedor in ("openai", "gemini") else "no se envía"
        print(f"Temperatura: {temperatura} | Max tokens: {params.max_tokens}")
        print(f"Timeout: {manager.timeout}s | Intentos: {manager.intentos}")
        print(f"Pregunta: {pregunta}")
        correcto = await consultar(manager, mensajes, params, modo)
        return 0 if correcto else 1
    finally:
        await manager.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pre-entrega 1 - V1.3")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--personal", action="store_true", help="Elegir proveedor y pregunta")
    grupo.add_argument("--demo", action="store_true", help="Pregunta de clase (igual al modo por defecto)")
    args = parser.parse_args()
    try:
        codigo = asyncio.run(main(args.personal))
    except KeyboardInterrupt:
        print("\nPrograma cancelado.")
        codigo = 130
    except Exception as error:
        print(f"Error controlado: {type(error).__name__}")
        codigo = 1
    raise SystemExit(codigo)

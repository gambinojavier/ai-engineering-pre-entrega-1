# AI Engineering - Entregable 1

**Alumno:** Javier Gambino\
**Curso:** AI Engineering - Coderhouse\
**Comisión:** 102140\
**Lenguaje:** Python 3.12

## Descripción

El objetivo de este trabajo es desarrollar un cliente asíncrono que permita consultar distintos modelos de lenguaje (LLM) desde una misma aplicación de consola. El programa puede trabajar con OpenAI, Anthropic y Google Gemini, además de un cliente Mock que simula las respuestas sin necesidad de conectarse a una API.

La idea es que el programa principal no tenga que conocer la forma en que funciona cada proveedor. Todos los clientes implementan los mismos métodos para obtener una respuesta completa o recibirla por fragmentos (streaming). También se validan los datos con Pydantic y se manejan los errores de conexión mediante tiempos de espera y reintentos.

## Requisitos e instalación

Se necesita Python 3.12, Git (si se descarga mediante clonación) y acceso a Internet para instalar las dependencias. Las claves de API solo son necesarias para consultar proveedores reales.

Los siguientes comandos están pensados para Windows, desde CMD:

```cmd
git clone https://github.com/gambinojavier/ai-engineering-pre-entrega-1.git
cd ai-engineering-pre-entrega-1
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python --version
python -m pip install -r requirements.txt
python -m pip check
```

Si se utiliza PowerShell, el comando de activación es `.\.venv\Scripts\Activate.ps1`. Si se descarga el proyecto como ZIP, basta con descomprimirlo, entrar en su carpeta y continuar desde la creación del entorno virtual.

## Configuración

Crear el archivo `.env` a partir de la plantilla incluida en el repositorio:

```cmd
copy .env.example .env
```

Ejemplo de configuración:

```ini
LLM_PROVIDER=mock

OPENAI_API_KEY=
OPENAI_MODEL=gpt-6-luna

ANTHROPIC_API_KEY=
ANTHROPIC_MODEL=claude-haiku-5-5

GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite

TIMEOUT_SECONDS=30
MAX_ATTEMPTS=3
```

| Variable | Descripción |
| - | - |
| `LLM_PROVIDER` | Proveedor por defecto: `openai`, `anthropic`, `gemini` o `mock`. |
| `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY` | Claves de acceso a cada servicio. |
| `OPENAI_MODEL`, `ANTHROPIC_MODEL`, `GEMINI_MODEL` | Modelo que se utilizará para cada proveedor. |
| `TIMEOUT_SECONDS` | Tiempo máximo por intento, en segundos. |
| `MAX_ATTEMPTS` | Cantidad total de intentos, incluyendo la consulta inicial. |

Para probar Mock se pueden dejar las claves vacías. Para los demás proveedores se debe completar la clave correspondiente y elegir un modelo disponible en la cuenta. Las APIs reales pueden generar cargos o estar sujetas a cuotas de uso.

Las claves se obtienen en [OpenAI Platform](https://platform.openai.com/api-keys), [Anthropic Console](https://console.anthropic.com/) y [Google AI Studio](https://aistudio.google.com/apikey).

El archivo `.env` es privado y está excluido de Git mediante `.gitignore`. La plantilla `.env.example` no debe contener claves reales. Si hay variables de entorno definidas en el sistema, estas tienen prioridad sobre los valores del `.env`.

## Ejecución

Los comandos se deben ejecutar desde la carpeta del proyecto, con el entorno virtual activado.

### Modo normal

```cmd
python main.py
```

El programa utiliza el proveedor configurado en `.env` y realiza la pregunta **¿Qué es la entropía?**. Primero muestra la respuesta completa y luego realiza otra consulta en streaming, para poder observar la diferencia entre ambos métodos.

### Modo personal

```cmd
python main.py --personal
```

En este modo se puede elegir el proveedor, escribir una pregunta y seleccionar cómo recibir la respuesta. Por ejemplo:

```text
1. OpenAI | 2. Anthropic | 3. Gemini | 4. Mock
Proveedor [Enter: mock]: 4
Pregunta: ¿Qué es Python?
Respuesta: 1. Normal | 2. Streaming | 3. Mixto: 2
```

| Presentación | Funcionamiento |
| - | - |
| Normal | Espera a recibir la respuesta completa antes de mostrarla. |
| Streaming | Muestra los fragmentos de texto a medida que se reciben. |
| Mixto | Ejecuta los dos métodos de forma consecutiva. |

Si se presiona Enter sin ingresar una opción, se utiliza el valor predeterminado. El modo mixto realiza dos consultas independientes y puede consumir más tokens que los otros modos.

El programa muestra el proveedor, el modelo, los parámetros de la consulta y el tiempo transcurrido. En streaming también informa el tiempo hasta el primer fragmento y la cantidad de fragmentos recibidos.

## Parámetros de generación

Los parámetros de la consulta se pueden modificar al comienzo de `main.py`:

| Parámetro | Función |
| - | - |
| `PREGUNTA` | Pregunta utilizada en la demostración. |
| `SYSTEM` | Instrucción que orienta el estilo y el contenido de la respuesta. |
| `TEMPERATURE` | Controla la variabilidad de la generación. Se puede usar `None` para omitirla cuando corresponda. |
| `MAX_TOKENS` | Límite de tokens de salida. Un valor bajo puede cortar una respuesta. |
| `MODO_PERSONAL` | Presentación predeterminada: `"1"`, `"2"` o `"3"`. |

La temperatura se valida entre 0 y 2, pero su disponibilidad depende del modelo. El cliente de Anthropic no la envía. Los parámetros específicos de cada API se gestionan en su cliente correspondiente.

Para obtener respuestas breves se puede indicar en `SYSTEM` un máximo aproximado de palabras y reducir `MAX_TOKENS`, por ejemplo a 250.

## Organización del código

```text
pre-entrega-1/
├── main.py
├── schemas.py
├── config.py
├── base.py
├── fabrica.py
├── cliente_openai.py
├── cliente_anthropic.py
├── cliente_gemini.py
├── cliente_mock.py
├── tests/
│   ├── test_schemas.py
│   ├── test_clientes.py
│   └── test_manager.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

| Archivo | Responsabilidad |
| - | - |
| `main.py` | Recibe la consulta, ejecuta el gestor y muestra los resultados. |
| `schemas.py` | Define `ChatMessage`, `ModelConfig` y `ModelResponse` mediante Pydantic. |
| `config.py` | Lee y valida la configuración y las credenciales. |
| `base.py` | Define la clase abstracta `BaseLLMClient` y los métodos comunes. |
| `fabrica.py` | Selecciona el cliente mediante una Factory y contiene `AsyncLLMManager`, encargado de las consultas y los reintentos. |
| `cliente_*.py` | Implementan la comunicación con cada proveedor o la simulación local. |
| `tests/` | Contiene las pruebas automatizadas. |
| `requirements.txt` | Lista las dependencias necesarias para ejecutar y probar el proyecto. |

### Funcionamiento interno

```mermaid
flowchart TD
    A[main.py] --> B[AsyncLLMManager]
    B --> C[Factory: crear_cliente]
    C --> D[OpenAIClient]
    C --> E[AnthropicClient]
    C --> F[GeminiClient]
    C --> G[MockClient]
```

Los cuatro clientes heredan de `BaseLLMClient` e implementan `generate()`, `stream()` y `close()`. Esto permite cambiar de proveedor sin modificar la lógica principal de consulta. Se utilizan los SDK oficiales asíncronos de los tres proveedores reales.

La programación asíncrona se realiza con `asyncio`, `async` y `await`. En el streaming se utiliza `yield` para entregar cada fragmento y `async for` para recorrerlos desde el programa principal. Al finalizar se cierran las conexiones.

### Validación y manejo de errores

Pydantic permite validar los roles de los mensajes, el contenido, la temperatura y la cantidad máxima de tokens antes de enviar una consulta. La configuración utiliza Pydantic Settings y las claves se representan con `SecretStr` para evitar su exposición accidental.

El gestor aplica un timeout de 30 segundos y hasta tres intentos por defecto. Ante errores temporales, como fallos de conexión, HTTP 429 o determinados errores del servidor, espera 2 segundos antes del segundo intento y 4 segundos antes del tercero. Los errores permanentes, como una clave inválida o una solicitud incorrecta, no se reintentan.

Si el streaming se interrumpe después de mostrar texto, el programa informa que la respuesta quedó incompleta en lugar de volver a comenzar y duplicar el contenido. Los mensajes de error no imprimen directamente los detalles originales del SDK para evitar exponer información sensible.



## Problemas frecuentes

| Problema | Qué revisar |
| - | - |
| No se encuentra un módulo | Activar `.venv` e instalar `requirements.txt`. |
| Falta una API key | Completar la variable correspondiente en `.env`. |
| Se sigue utilizando otro modelo | Guardar `.env`, revisar la carpeta actual y las variables de entorno del sistema. |
| Error de autenticación | Revisar la clave y los permisos de la cuenta. |
| Error 400 | Revisar el modelo y los parámetros admitidos por su API. |
| Error 429 | Revisar la cuota, el saldo y los límites de solicitudes. |

El proyecto deja separadas la configuración, la validación y la comunicación con los modelos para poder reutilizar estos conceptos y componentes en los próximos entregables del curso.

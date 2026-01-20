# Agent OS (LangGraph)

Proyecto base para un asistente personal por dominios. Recibe un solo input del usuario, enruta el dominio con LLM y ejecuta el flujo del plugin correspondiente. Hoy solo esta implementado el dominio de clima (weather).

## Que hace
- Expone un endpoint `/chat` que recibe `user_id` + `text`.
- Usa un router LLM para clasificar el dominio.
- Ejecuta un grafo LangGraph por dominio.
- Devuelve una respuesta final en `result`.

## Arquitectura (alto nivel)
- `app/main.py`: FastAPI y bootstrap del orquestador.
- `agent/core/orchestrator/graph.py`: orquestador principal (router + ejecucion de dominio).
- `agent/core/llm.py`: cliente OpenAI y helper `llm_json`.
- `agent/core/registry.py`: registro de plugins por dominio.
- `agent/domains/*`: plugins de dominio (weather hoy).

### Plugins por dominio
Cada dominio implementa un plugin con:
- `domain`: nombre del dominio.
- `run(meta_state)`: ejecuta el grafo del dominio y devuelve `result`.

El orquestador llama a `run` una vez que el router determino el dominio.

## Flujo actual (weather)
1) Router LLM clasifica el texto como `weather` u `unknown`.
2) Si es `weather`, se ejecuta el grafo del dominio:
   - `parse_node`: llama al LLM para extraer `location` y `date_range`.
   - `validate_node`: si falta `location`, pide aclaracion.
   - `fetch_node`: geocodifica y llama a Open-Meteo.
3) Se formatea la respuesta final.

## Requisitos
- Python 3.11+ (probado con 3.13)
- `openai`, `fastapi`, `uvicorn`, `langgraph`, `python-dotenv`

## Configuracion
Crear `.env` en la raiz del repo:
```
OPENAI_API_KEY=tu_api_key
```

## Ejecutar
```
python -m uvicorn app.main:app --reload
```

## Probar
```
curl -s -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id":"carlos","text":"Como esta el clima hoy en Santiago?","channel":"api"}'
```

## Extender con nuevos dominios
1) Crear un paquete en `agent/domains/<dominio>`.
2) Implementar un plugin con `domain` y `run`.
3) Registrar el plugin en `app/main.py`.
4) Ajustar el prompt del router para incluir el nuevo dominio.

## Notas
- El router usa `llm_json` y espera JSON valido.
- Los prompts usan `str.format`, por eso los ejemplos JSON deben escapar llaves (`{{` `}}`).

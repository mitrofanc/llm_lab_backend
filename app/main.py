from fastapi import FastAPI
from app.routers import training, updating_file, experiments, users

app = FastAPI(
    title="LLM Research Lab API",
    description="Бэкенд для платформы исследований языковых моделей",
    version="0.4.0",
)
app.include_router(updating_file.router)
app.include_router(training.router)
app.include_router(experiments.router)
app.include_router(users.router)

@app.get("/health", tags=["System"], summary="Проверить работоспособность системы")
async def health_check():
    return {"status": "ok", "service": "llm-lab-api"}


@app.get("/", tags=["Root"], summary="Получить описание системы")
def root():
    return {
        "service": "LLM Research Lab",
        "databases": {
            "clickhouse": "OLAP — логи инференса",
            "arangodb": "Document + Graph — конфигурации экспериментов и связи форков",
        },
    }


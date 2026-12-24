from fastapi import APIRouter, HTTPException
from app.models import LossRecord, AccuracyRecord
from app.database import get_clickhouse_client, get_arango_db

router = APIRouter(prefix="/training", tags=["Журнал функций потерь (ClickHouse)"])

@router.post("/loss", summary="Сохранить значение функции потерь")
async def log_loss(record: LossRecord):
    """Запись одного шага обучения."""
    client = get_clickhouse_client()
    client.insert(
        "training_loss",
        [[record.experiment_id, record.step, record.loss]],
        column_names=["experiment_id", "step", "loss"],
    )
    return {"status": "logged"}


@router.get("/experiments/{experiment_id}/loss", summary="Получить результаты эксперимента")
async def get_loss_curve(experiment_id):
    """Loss-кривая для эксперимента."""
    client = get_clickhouse_client()
    result = client.query(
        "SELECT step, loss FROM training_loss "
        "WHERE experiment_id = %(id)s ORDER BY step",
        parameters={"id": experiment_id},
    )
    return [{"step": row[0], "loss": row[1]} for row in result.result_rows]

@router.get("/experiments", summary="Получить идентификаторы экспериментов")
async def get_experiment_ids():
    """Различные идентификаторы экспериментов."""
    client = get_clickhouse_client()
    result = client.query(
        "SELECT DISTINCT experiment_id FROM training_loss",
    )
    return [{"experiment_id": row[0]} for row in result.result_rows]


@router.get("/loss/max", summary="Максимальный loss по всем данным или по эксперименту")
def get_max_loss(experiment_id: str | None = None):
    query = "SELECT maxOrNull(loss) FROM training_loss"
    parameters = {}
    if experiment_id is not None:
        query += " WHERE experiment_id = %(id)s"
        parameters["id"] = experiment_id
    result = get_clickhouse_client().query(query, parameters=parameters)
    return {"max_loss": result.result_rows[0][0]}


@router.post("/accuracy", summary="Записать точность модели на шаге обучения")
def log_accuracy(record: AccuracyRecord):
    if not get_arango_db().collection("users").has(record.user_id):
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    get_clickhouse_client().insert(
        "training_accuracy",
        [[record.experiment_id, record.user_id, record.step, record.accuracy]],
        column_names=["experiment_id", "user_id", "step", "accuracy"],
    )
    return {"status": "logged"}


@router.get("/experiments/{experiment_id}/accuracy", summary="Получить точность модели по шагам")
def get_accuracy(experiment_id: str):
    result = get_clickhouse_client().query(
        "SELECT user_id, step, accuracy FROM training_accuracy "
        "WHERE experiment_id = %(id)s ORDER BY step",
        parameters={"id": experiment_id},
    )
    return list(result.named_results())

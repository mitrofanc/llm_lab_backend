from fastapi import APIRouter, HTTPException

from app.database import get_arango_db
from app.models import User

router = APIRouter(prefix="/users", tags=["Пользователи (ArangoDB)"])


@router.post("", summary="Создать пользователя")
def create_user(user: User):
    result = get_arango_db().collection("users").insert(user.model_dump())
    return {"_key": result["_key"]}


@router.get("/{user_id}", summary="Получить пользователя по ключу")
def get_user(user_id: str):
    user = get_arango_db().collection("users").get(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return {"_key": user["_key"], "name": user["name"], "email": user["email"]}

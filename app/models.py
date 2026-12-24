from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any


class LossRecord(BaseModel):
    """Контракт для записи одного шага обучения."""
    experiment_id: str = Field(..., description="ID эксперимента")
    step: int = Field(..., ge=0, description="Номер шага")
    loss: float = Field(..., ge=0, description="Значение loss")


class User(BaseModel):
    name: str = Field(min_length=1, examples=["Иван"])
    email: str = Field(min_length=1, examples=["ivan@example.com"])


class AccuracyRecord(BaseModel):
    experiment_id: str = Field(min_length=1)
    user_id: str = Field(min_length=1, description="Ключ _key пользователя из ArangoDB")
    step: int = Field(ge=0, le=4294967295)
    accuracy: float = Field(ge=0, le=1, examples=[0.95])


class Experiment(BaseModel):
    """Конфигурация эксперимента (для ArangoDB).
    
    Гибкая схема: hyperparameters — вложенный JSON, структура зависит от типа эксперимента.
    """
    name: str = Field(..., examples=["Llama-2 Zero-shot v1"])
    researcher: str = Field(..., examples=["ivanov@uni.ru"])
    model: str = Field(..., examples=["meta-llama/Llama-2-7b"])
    hyperparameters: Optional[Dict[str, Any]] = Field(
        None,
        description="Гиперпараметры эксперимента (структура зависит от типа)",
        examples=[{"learning_rate": 0.0001, "epochs": 3, "batch_size": 16}],
    )

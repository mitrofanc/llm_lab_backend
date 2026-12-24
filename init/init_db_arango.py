"""
Скрипт инициализации ArangoDB.
Запускается init-контейнером один раз при поднятии инфраструктуры.
Идемпотентен — можно запускать повторно.
"""
import os
from arango import ArangoClient

from arango.exceptions import DatabaseCreateError, CollectionCreateError

import sys
sys.path.append("/code") # Для импорта app

from app.database import get_arango_db, get_arango_system_db


def init_arangodb() -> bool:
    sys_db = get_arango_system_db()

    # Создаем рабочую БД
    db_name = "llm_lab"
    if not sys_db.has_database(db_name):
        try:
            sys_db.create_database(db_name)
        except DatabaseCreateError as e:
            return False
    
    # Подключаемся к рабочей БД
    db = get_arango_db()
    print("Выполнено успешное подключение к базе данных")

    # Document-коллекция (узлы графа)
    if not db.has_collection('experiments'):
        try:
            db.create_collection('experiments')
            print("Создана коллекция experiments")
        except CollectionCreateError as e:
            return False

    if not db.has_collection('users'):
        try:
            db.create_collection('users')
            print("Создана коллекция users")
        except CollectionCreateError:
            return False

    # Edge-коллекция (рёбра графа)
    if not db.has_collection('forked_from'):
        try:
            db.create_collection('forked_from', edge=True)
            print("Создана edge-коллекция forked_from")
        except CollectionCreateError as e:
            return False
    return True


if __name__ == "__main__":
    success = init_arangodb()
    exit(0 if success else 1)
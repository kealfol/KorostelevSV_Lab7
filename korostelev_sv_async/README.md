# Лабораторная работа № 7

Фоновые задачи, WebSockets и асинхронность в FastAPI.

**Выполнил:** Коростелев С.В.

## Задание 1. Подготовка проекта

Создан проект `korostelev_sv_async`, инициализирован Git, добавлены исключения для Python, виртуального окружения и локальных настроек. С помощью uv создано окружение и установлены `fastapi`, `uvicorn`, `httpx`, `pydantic-settings`. Версии зависимостей зафиксированы в `uv.lock`.

Создана структура `app/` и `app/routers/`. Добавлены настройки приложения и базовый маршрут `GET /`. Роутеры объявлены и подключены; их обработчики будут реализованы в следующих заданиях.

### Запуск

Из директории проекта:

```powershell
uv sync
uv run uvicorn app.main:app --reload
```

При отсутствии uv, если окружение уже создано:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### Проверка

- `GET /`: HTTP 200, `{"message":"Hello, Async FastAPI!"}`.
- `GET /docs`: HTTP 200, доступен Swagger UI.
- `GET /openapi.json`: HTTP 200, название `FastAPI Async Lab`, зарегистрирован маршрут `/`.

![Swagger UI](screenshots/01-swagger.png)

![Ответ базового маршрута](screenshots/01-root.png)

Отчёт будет дополнен по мере выполнения остальных заданий. По заданию 7 файл README.md фиксируется отдельным коммитом.

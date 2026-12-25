# Микросервисы Marketplace и Recommendations

Проект из практической работы по Protocol Buffers и gRPC.

## Состав

- `protos/recommendations.proto` — общий контракт сообщений и gRPC-сервиса.
- `recommendations/` — gRPC-сервис, который выдаёт случайные книги по категории.
- `marketplace/` — REST-приложение FastAPI. Оно получает рекомендации у gRPC-сервиса.
- `compose.yaml` — запуск обоих сервисов в Docker Compose.

## Запуск локально в Windows (PowerShell)

Нужен Python 3.10+.

Откройте PowerShell в папке `microservices`:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r recommendations/requirements.txt
python -m pip install -r marketplace/requirements.txt
```

Если PowerShell запрещает активацию окружения, выполните для текущего окна:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Сгенерируйте Python-код из `.proto` отдельно для каждого сервиса:

```powershell
Push-Location recommendations
python -m grpc_tools.protoc -I ../protos --python_out=. --pyi_out=. --grpc_python_out=. ../protos/recommendations.proto
Pop-Location

Push-Location marketplace
python -m grpc_tools.protoc -I ../protos --python_out=. --pyi_out=. --grpc_python_out=. ../protos/recommendations.proto
Pop-Location
```

Запустите сервисы в двух терминалах VS Code. В первом:

```powershell
cd recommendations
python recommendations.py
```

Во втором (из папки `microservices`):

```powershell
cd marketplace
$env:RECOMMENDATIONS_HOST = "localhost"
python -m uvicorn marketplace:app --host 127.0.0.1 --port 8000
```

Откройте `http://127.0.0.1:8000/` или документацию API `http://127.0.0.1:8000/docs`.

Пример запроса:

```text
http://127.0.0.1:8000/api/v1/recommendations?user_id=1&category=science_fiction&max_results=2
```

## Тестирование

Пока оба сервиса запущены, из каталога `microservices` выполните:

```powershell
Push-Location recommendations
python -m pytest -q
Pop-Location

Push-Location marketplace
python -m pytest -q test_marketplace_integration.py
Pop-Location
```

## Запуск через Docker Compose

Нужны Docker Desktop и запущенный Docker Engine. Из каталога `microservices`:

```powershell
docker compose up --build -d
docker compose ps
docker compose logs -f marketplace
```

После запуска откройте `http://127.0.0.1:8000/docs`.

Тесты в контейнерах:

```powershell
docker compose exec recommendations pytest -q
docker compose exec marketplace pytest -q test_marketplace_integration.py
```

Остановка:

```powershell
docker compose down
```

Marketplace доступен на порту 8000. Recommendations работает внутри сети Compose и не публикует порт на хост.

## Важное замечание

Файлы `*_pb2.py`, `*_pb2_grpc.py` и `*_pb2.pyi` генерируются из `.proto`. Их можно не хранить в Git: генерация выполняется перед локальным запуском и автоматически во время сборки Docker-образов.

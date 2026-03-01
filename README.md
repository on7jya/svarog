# Svarog 2.0.0

![Svarog Logo](https://upload.wikimedia.org/wikipedia/commons/thumb/3/3e/Svarozhich.svg/200px-Svarozhich.svg.png)

**Мультиагентная система для автоматической генерации микросервисов на Python**

> "Славянский бог-кузнец, выковывающий микросервисы"

## 📋 Описание

Svarog — это продвинутая мультиагентная система для автоматической генерации микросервисов по спецификации. Система использует LangGraph для оркестрации нескольких специализированных агентов с точками Human-in-the-loop для контроля качества.

### 🎯 Особенности

- **5 агентов**: Architect, Supervisor, 3xCoder, Reviewer, Infrastructure
- **3 точки Human-in-the-loop**: уточнение требований, подтверждение архитектуры, подтверждение деплоя
- **MCP-сервер**: для тестирования и сборки Docker-образов
- **Чекпоинты**: SQLiteSaver для сохранения состояния
- **Метрики**: токены, test pass rate, quality score

## 🏗️ Архитектура

```
START → Architect → HumanClarification (HITL1)
         ↓
     ArchitectureApproval (HITL2)
         ↓
    Supervisor → ParallelCoders
                     ↓
                  Reviewer
                     ↓
               Infrastructure
                     ↓
            DeploymentApproval (HITL3)
                     ↓
                  Finalizer → END
```

### Агенты

| Агент | Роль | Модель | Температура |
|-------|------|--------|-------------|
| Architect | Архитектор микросервисов | gpt-4o | 0.1 |
| Supervisor | Супервизор кодеров | gpt-4o-mini | 0.0 |
| Coder (x3) | Генератор кода | gpt-4o | 0.2 |
| Reviewer | Ревьюер кода | gpt-4o | 0.0 |
| Infrastructure | Инфраструктурщик | gpt-4o-mini | 0.0 |

## 🚀 Быстрый старт

### Установка

```bash
# Клонирование репозитория
git clone https://github.com/your-org/svarog.git
cd svarog

# Установка зависимостей
pip install -r requirements.txt

# Запуск MCP-сервера (в отдельном терминале)
python scripts/mcp_server.py

# Запуск основного приложения
python main.py --request "Создай API для управления задачами"
```

### Использование

```bash
# Одиночный запрос
python main.py --request "Создай API для управления задачами"

# Интерактивный режим
python main.py --interactive

# Демо-режим
python main.py --demo
```

## 📁 Структура проекта

```
svarog/
├── src/
│   ├── agents/           # Агенты
│   │   ├── __init__.py
│   │   ├── architect.py
│   │   ├── supervisor.py
│   │   ├── coder.py
│   │   ├── reviewer.py
│   │   └── infrastructure.py
│   ├── graph/            # LangGraph определение
│   │   ├── __init__.py
│   │   ├── state.py      # Определение состояния
│   │   └── workflow.py   # Граф и edges
│   ├── tools/            # Инструменты агентов
│   │   ├── __init__.py
│   │   ├── code_tools.py
│   │   └── mcp_client.py
│   ├── config.py         # Конфигурация
│   └── metrics.py        # Сбор метрик
├── mcp_server/           # MCP-сервер для тестирования и сборки
│   ├── __init__.py
│   └── server.py
├── scripts/              # Скрипты
│   ├── save_service.py
│   └── test_mcp.py
├── tests/                # Тесты
│   ├── __init__.py
│   ├── test_agents.py
│   └── test_workflow.py
├── generated/            # Сгенерированные микросервисы
├── config.yaml           # Конфигурация
├── requirements.txt
└── main.py               # Точка входа
```

## 🔧 Конфигурация

Конфигурация хранится в `config.yaml`:

```yaml
llm:
  base_url: "http://192.168.1.43:1234/v1"
  primary_model:
    name: "qwen/qwen3-coder-next"
    temperature: 0.1
  # ...
```

## 📊 Метрики

- **Количество потребленных токенов** на одну успешную генерацию
- **Проход тестов (test pass rate)**
- **Оценка кода LLM-as-a-judge** (1-10)

## 🛠️ MCP-сервер

MCP-сервер обеспечивает изолированное тестирование и сборку:

```bash
# Запуск MCP-сервера
python mcp_server/server.py

# Тестирование MCP
python scripts/test_mcp.py
```

## 🤝 Вклад

Мы приветствуем вклад! Пожалуйста, создавайте issue или pull request.

## 📄 Лицензия

MIT License

---

*Выковывай микросервисы с Svarog!*

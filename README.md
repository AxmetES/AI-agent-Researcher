Вот README для нашего проекта:

```markdown
# 🤖 AI Research Agent

Автономный исследовательский агент на Python, который самостоятельно планирует задачи,
ищет информацию в интернете, сохраняет знания в векторную базу данных и выполняет шаги параллельно.

## Возможности

- **Spec-driven планирование** — агент сам разбивает задачу на шаги
- **Поиск в интернете** — реальный поиск через DuckDuckGo
- **Векторная память** — ChromaDB хранит знания между сессиями
- **Параллельная оркестрация** — шаги выполняются асинхронно
- **Evals** — автоматическое тестирование качества ответов
- **Локальная модель** — работает полностью офлайн на LFM2.5:8b

## Архитектура

```
ai_agent/
  olllama_agent.py   # основная логика агента
  model_client.py    # async HTTP клиент для Ollama
  db.py              # ChromaDB векторная память
  config.py          # настройки
  evals.py           # тестирование качества
  check_db.py        # просмотр содержимого БД
```

## Установка

1. Клонируй репозиторий:
```bash
git clone https://github.com/username/ai-research-agent
cd ai-research-agent
```

2. Создай виртуальное окружение:
```bash
python -m venv .venv
source .venv/bin/activate
```

3. Установи зависимости:
```bash
pip install -r requirements.txt
```

4. Установи и запусти Ollama:
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull lfm2.5:8b
```

5. Создай `.env` файл:
```
GROQ_API_KEY=your_key_here  # опционально
```

## Использование

```bash
python olllama_agent.py
```

Или измени задачу в конце файла:
```python
asyncio.run(run_agent(
    task="Исследуй LangChain и CrewAI, сравни их",
    model=settings.model
))
```

## Тестирование

```bash
python evals.py
```

Результаты сохраняются в `eval_results.json`.

## Просмотр памяти

```bash
python check_db.py
```

## Стек

- **Python 3.12**
- **Ollama** — локальный запуск LLM
- **LFM2.5:8b** — языковая модель (Liquid AI)
- **ChromaDB** — векторная база данных
- **DuckDuckGo** — поиск в интернете
- **httpx** — async HTTP клиент
- **asyncio** — параллельная оркестрация

## 📊 Результаты evals

| Задача | Оценка | Время |
|--------|--------|-------|
| Что такое LangChain? | 100% | 9с |
| Что такое ChromaDB? | 83% | 10с |
| Сравни LangChain и CrewAI | 83% | 37с |
| **Итого** | **89%** | — |
```

Создай файл `README.md` в корне проекта и вставь это. Потом загружаем на GitHub!
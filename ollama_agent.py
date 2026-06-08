# agent.py
import ollama
import json
import asyncio
import requests

from bs4 import BeautifulSoup
from ddgs import DDGS

from db import save_note, read_memory
from model_client import call_model_async

from config import settings


def search_web(query: str) -> str:
    with DDGS() as ddgs:
        results = ddgs.text(query, max_results=3)  # было 5, стало 3

    if not results:
        return "Ничего не найдено"

    output = ""
    for r in results:
        output += f"Заголовок: {r['title']}\n"
        output += f"Описание: {r['body'][:200]}\n\n"  # обрезаем до 200 символов
    return output


async def create_plan(task: str, model: str) -> list[str]:
    response = await call_model_async(
        messages=[
            {
                "role": "system",
                "content": "You are a planning assistant. "
                           "Given a task, return a JSON list of steps to complete it."
                           " Example: [\"step 1\", \"step 2\"]."
                           " Return ONLY the JSON list, nothing else."
            },
            {"role": "user", "content": task}
        ],
        tools=settings.tools)

    import re
    text = response.get("content")
    try:
        match = re.search(r'\[.*?\]', text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except json.JSONDecodeError:
        pass


def open_url(url: str) -> str:
    try:
        response = requests.get(url, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')
        return soup.get_text()[:1000]  # первые 1000 символов
    except Exception as e:
        return f"Ошибка: {e}"


async def execute_step(step: str, task: str = '') -> tuple[str, str]:
    memory_content = read_memory(query=step)
    memory_block = f'Context from memory:\n{memory_content}\n\n' if memory_content else ''

    messages = [
        {
            "role": "system",
            "content": f"You are a research agent working on: '{task}'. "
                       f"ALWAYS start by calling read_memory to check what you already know. "
                       f"Use search_web if memory doesn't have the answer. "
                       f"After each search, call save_note to save key facts. "
                       f"Respond in Russian."
        },
        {"role": "user", "content": f'{memory_block}Task: {step}'}
    ]

    max_steps = 7
    steps = 0

    while True:
        msg = await call_model_async(
            messages=messages,
            tools=settings.tools
        )
        messages.append(msg)

        tool_calls = msg.get("tool_calls", [])

        if not tool_calls or steps >= max_steps:
            return step, msg.get("content") or ""

        for tool_call in tool_calls:
            name = tool_call['function']['name']
            args = tool_call['function']['arguments']
            if isinstance(args, str):
                args = json.loads(args)
            if not isinstance(args, dict):
                args = {}

            print(f"  🔧 {name}({args})")

            try:
                result = TOOLS[name](**args)
            except Exception as e:
                result = f"Ошибка: {e}"

            messages.append({
                "role": "tool",
                "content": str(result)
            })

            steps += 1


TOOLS = {
    "search_web": search_web,
    "save_note": save_note,
    "read_memory": read_memory,
    "open_url": open_url,
}

async def run_agent(task: str, model:str):
    print(f"\n🤖 Задача: {task}\n")

    # Составляем план
    plan = await create_plan(task, model)
    print("📋 План:")
    for i, step in enumerate(plan, 1):
        print(f"  {i}. {step}")
    print()

    parallel_steps = plan[:-1]
    final_step = plan[-1]

    print("🚀 Выполнение параллельных шагов...")
    coroutines = [execute_step(step, task) for step in parallel_steps]
    results = await asyncio.gather(*coroutines)
    parallel_results = {step: result for step, result in  results}
    context = "\n\n".join([
        f"Шаг {step}:\n{res}"
        for step, res in parallel_results.items()])

    print(f"\n▶️ Финальный шаг: {final_step}")
    _, final_result = await execute_step(
        f"{final_step}\n\nРезультаты:\n{context}",
        task)

    print(f"\n✅ Итог:\n{final_result}")
    return final_result


if __name__ == "__main__":
    # run_agent("Найди информацию про LangChain и сохрани ключевые факты")
    # run_agent(task="Исследуй LangChain и CrewAI, сравни их", model=settings.model)
    asyncio.run(run_agent(
        task="Исследуй LangChain и CrewAI, сравни их",
        model=settings.model
    ))
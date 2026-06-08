# evals.py
import asyncio
import json
from datetime import datetime
from ollama_agent import run_agent
from config import settings


TEST_CASES = [
    {
        "task": "Что такое LangChain?",
        "expected_keywords": ["фреймворк", "языковых моделей", "агент", "Python"],
        "min_length": 100
    },
    {
        "task": "Что такое ChromaDB?",
        "expected_keywords": ["векторная", "база данных", "эмбеддинг"],
        "min_length": 50
    },
    {
        "task": "Сравни LangChain и CrewAI",
        "expected_keywords": ["LangChain", "CrewAI", "анализ"],
        "min_length": 200
    }
]


def evaluate_result(result: str, expected_keywords: list, min_length: int) -> dict:
    """Оценивает результат агента"""

    # 1. Проверяем длину
    length_ok = len(result) >= min_length

    # 2. Проверяем ключевые слова
    result_lower = result.lower()
    keywords_found = [kw for kw in expected_keywords if kw.lower() in result_lower]
    keywords_score = len(keywords_found) / len(expected_keywords)

    # 3. Итоговая оценка
    score = (keywords_score + (1 if length_ok else 0)) / 2

    return {
        "length_ok": length_ok,
        "length": len(result),
        "keywords_found": keywords_found,
        "keywords_missing": [kw for kw in expected_keywords if kw.lower() not in result_lower],
        "keywords_score": keywords_score,
        "score": score
    }


async def run_evals():
    print("🧪 Запуск evals...\n")

    results = []
    total_score = 0

    for i, test in enumerate(TEST_CASES, 1):
        print(f"📝 Тест {i}/{len(TEST_CASES)}: {test['task']}")
        print("-" * 50)

        start = datetime.now()

        try:
            result = await run_agent(test["task"], settings.model)
            elapsed = (datetime.now() - start).seconds

            eval_result = evaluate_result(
                result,
                test["expected_keywords"],
                test["min_length"]
            )

            print(f"⏱️  Время: {elapsed}с")
            print(f"📊 Оценка: {eval_result['score']:.0%}")
            print(f"✅ Ключевые слова: {eval_result['keywords_found']}")
            print(f"❌ Не найдены: {eval_result['keywords_missing']}")
            print()

            total_score += eval_result["score"]
            results.append({
                "task": test["task"],
                "elapsed": elapsed,
                **eval_result
            })

        except Exception as e:
            print(f"❌ Ошибка: {e}\n")
            results.append({"task": test["task"], "error": str(e), "score": 0})

    avg_score = total_score / len(TEST_CASES)
    print("=" * 50)
    print(f"🏆 Итоговая оценка агента: {avg_score:.0%}")

    # Сохраняем результаты
    with open("eval_results.json", "w", encoding="utf-8") as f:
        json.dump({
            "date": datetime.now().isoformat(),
            "avg_score": avg_score,
            "results": results
        }, f, ensure_ascii=False, indent=2)

    print("💾 Результаты сохранены в eval_results.json")


if __name__ == "__main__":
    asyncio.run(run_evals())
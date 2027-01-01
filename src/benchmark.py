"""Compares each model alone with the three cells together, on questions with one right answer.

Run it with Ollama on:  python benchmark.py [number of questions]
It writes benchmark_result.json, so every figure can be checked.
"""
import json
import random
import re
import sys
import time

from hospital_nucleus import CellError, ollama_call, run_cells, state


def questions(n):
    rng = random.Random(7)  # The same questions every time.
    for _ in range(n):
        a, b, c = rng.randint(12, 90), rng.randint(3, 19), rng.randint(5, 60)
        yield rng.choice([
            (f"A box holds {a} apples. There are {b} boxes, and {c} apples are eaten. How many apples are left?", a * b - c),
            (f"Mina has {a * b} coins and splits them equally among {b} friends. Each friend then finds {c} more. How many coins does each friend have?", a + c),
            (f"A train travels {a} km each hour for {b} hours, then {c} km more. How many km is that in total?", a * b + c),
        ])


def right(answer, expected):
    numbers = re.findall(r"-?\d+(?:\.\d+)?", answer.replace(",", ""))
    return bool(numbers) and float(numbers[-1]) == expected


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    ways = {state.active_models[c]: (lambda q, m=state.active_models[c]: ollama_call(m, q)) for c in ("Matrix", "Synth", "Cortex")}
    ways["three cells together"] = lambda q: list(run_cells(q))[-1]["text"]
    result = {"hardware": state.profile, "models": state.active_models, "questions": n, "results": {}, "answers": []}
    for name, ask in ways.items():
        good, start = 0, time.time()
        for text, expected in questions(n):
            answer = ask(text + " End with the number only.")
            good += right(answer, expected)
            result["answers"].append({"by": name, "question": text, "expected": expected, "answer": answer, "right": right(answer, expected)})
        result["results"][name] = {"right": good, "seconds_per_question": round((time.time() - start) / n, 1)}
        print(f"{name}: {good}/{n} right, {result['results'][name]['seconds_per_question']}s each", flush=True)
    with open("benchmark_result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    try:
        main()
    except CellError as e:
        sys.exit(str(e))

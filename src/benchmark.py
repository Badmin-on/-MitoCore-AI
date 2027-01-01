"""Compares each model alone with the three cells together, on questions with one right answer.

Run it with Ollama on:  python benchmark.py [number of questions] [Cell=model ...]
For example:            python benchmark.py 20 Matrix=gemma3:4b Synth=phi3.5:latest
Half of the questions are in Korean.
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
    for i in range(n):
        a, b, c = rng.randint(12, 90), rng.randint(3, 19), rng.randint(5, 60)
        kind = rng.randrange(3)
        english = [
            (f"A box holds {a} apples. There are {b} boxes, and {c} apples are eaten. How many apples are left?", a * b - c),
            (f"Mina has {a * b} coins and splits them equally among {b} friends. Each friend then finds {c} more. How many coins does each friend have?", a + c),
            (f"A train travels {a} km each hour for {b} hours, then {c} km more. How many km is that in total?", a * b + c),
        ]
        korean = [
            (f"상자 하나에 사과가 {a}개씩 들어 있습니다. 상자는 {b}개이고 사과 {c}개를 먹었습니다. 남은 사과는 몇 개입니까?", a * b - c),
            (f"미나는 동전 {a * b}개를 친구 {b}명에게 똑같이 나눠 주었습니다. 그 뒤 친구마다 동전을 {c}개씩 더 주웠습니다. 친구 한 명이 가진 동전은 몇 개입니까?", a + c),
            (f"기차가 한 시간에 {a}km씩 {b}시간을 달린 뒤 {c}km를 더 갔습니다. 모두 몇 km를 갔습니까?", a * b + c),
        ]
        yield (korean if i % 2 else english)[kind]


def right(answer, expected):
    numbers = re.findall(r"-?\d+(?:\.\d+)?", answer.replace(",", ""))
    return bool(numbers) and float(numbers[-1]) == expected


def main():
    n = next((int(a) for a in sys.argv[1:] if a.isdigit()), 20)
    for a in sys.argv[1:]:
        cell, _, model = a.partition("=")
        if model:
            if cell not in state.active_models:
                sys.exit(f"Unknown cell: {cell}")
            state.active_models[cell] = model
    ways = {state.active_models[c]: (lambda q, m=state.active_models[c]: ollama_call(m, q)) for c in ("Matrix", "Synth", "Cortex")}
    ways["three cells together"] = lambda q: list(run_cells(q))[-1]["text"]
    result = {"hardware": state.profile, "models": state.active_models, "questions": n, "results": {}, "answers": []}
    for name, ask in ways.items():
        good, start = 0, time.time()
        for text, expected in questions(n):
            answer = ask(text + " Work it out step by step, then write the answer as a number alone on the last line.")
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

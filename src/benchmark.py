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
        a, b, c, d = rng.randint(23, 97), rng.randint(6, 19) * 2, rng.randint(15, 90), rng.randint(3, 9)
        kind = rng.randrange(3)
        english = [
            (f"A shop gets {b} boxes with {a} apples each. Half of the boxes are sold. From the rest, {c} apples go bad and are thrown away. Then {d} more boxes of the same size arrive. How many apples are in the shop?", a * b // 2 - c + a * d),
            (f"Mina has {a * b} coins. Her {b} friends have none. She gives each friend {d} coins, then splits all the coins she has left equally among the same friends. One friend then loses {d} coins and finds {c}. How many coins does that friend have now, counting both gifts?", a - d + c),
            (f"A train travels {a} km each hour for {b} hours, turns around and goes back {c} km, then goes forward again at double the first speed for {d} hours. How many km is it from the start?", a * b - c + 2 * a * d),
        ]
        korean = [
            (f"가게에 사과가 {a}개씩 든 상자가 {b}개 들어왔습니다. 상자의 절반을 팔았습니다. 남은 사과 중 {c}개가 상해서 버렸습니다. 그 뒤 같은 크기의 상자가 {d}개 더 들어왔습니다. 지금 가게에 있는 사과는 몇 개입니까?", a * b // 2 - c + a * d),
            (f"미나는 동전 {a * b}개가 있고, 친구 {b}명은 동전이 없습니다. 미나가 친구마다 {d}개씩 준 뒤, 남은 동전을 그 친구들에게 똑같이 나눠 주었습니다. 그중 한 명이 동전 {d}개를 잃어버리고 {c}개를 주웠습니다. 두 번 받은 것을 모두 합쳐, 그 친구가 지금 가진 동전은 몇 개입니까?", a - d + c),
            (f"기차가 한 시간에 {a}km씩 {b}시간을 달린 뒤, 방향을 돌려 {c}km를 되돌아갔습니다. 다시 앞으로 처음 속도의 두 배로 {d}시간을 달렸습니다. 출발한 곳에서 몇 km 떨어져 있습니까?", a * b - c + 2 * a * d),
        ]
        yield (korean if i % 2 else english)[kind]


def right(answer, expected):
    numbers = re.findall(r"-?\d+(?:\.\d+)?", answer.replace(",", ""))
    return not answer.startswith("[failed]") and bool(numbers) and float(numbers[-1]) == expected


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
        good, failed, start = 0, 0, time.time()
        for text, expected in questions(n):
            try:
                answer = ask(text + " Work it out step by step, then write the answer as a number alone on the last line.")
            except CellError as e:
                # Counted as wrong, so one failure does not lose the whole run.
                answer = f"[failed] {e}"
                failed += 1
            good += right(answer, expected)
            result["answers"].append({"by": name, "question": text, "expected": expected, "answer": answer, "right": right(answer, expected)})
        result["results"][name] = {"right": good, "failed": failed, "seconds_per_question": round((time.time() - start) / n, 1)}
        print(f"{name}: {good}/{n} right, {result['results'][name]['seconds_per_question']}s each" + (f", {failed} gave no answer" if failed else ""), flush=True)
    with open("benchmark_result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    try:
        main()
    except CellError as e:
        sys.exit(str(e))

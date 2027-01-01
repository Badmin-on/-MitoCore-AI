import json
import logging
import re
import time

import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from profiler import HardwareProfiler

# Not "localhost": Windows tries IPv6 first there, which adds about 2 seconds to every call.
OLLAMA = "http://127.0.0.1:11434"
# The first call loads a model into memory, which can take minutes on a slow disk.
TIMEOUT = 300
# A small model can run on without end, so each answer and each prompt has a limit.
LIMITS = {"num_ctx": 8192, "num_predict": 1200}

# @service[MitoCoreNucleus] layer:BACKEND
app = FastAPI(title="MitoCore-AI: Organic Intelligence Engine")

# Only the local interface may call this server.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_methods=["*"],
    allow_headers=["*"],
)


class Turn(BaseModel):
    role: str
    content: str


class Query(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    history: list[Turn] = []


class SystemState:
    def __init__(self):
        self.profile = HardwareProfiler.get_hardware_profile()
        self.active_models = HardwareProfiler.get_optimal_models(self.profile["tier"])
        self.is_custom = False


state = SystemState()


class CellError(Exception):
    pass


# @fn[installed_models]
# @returns: list of names, or None when Ollama is not running
def installed_models():
    try:
        return [m["name"] for m in requests.get(f"{OLLAMA}/api/tags", timeout=3).json()["models"]]
    except (requests.RequestException, ValueError, KeyError):
        return None


# @fn[ollama_call]
def ollama_call(model, prompt):
    try:
        response = requests.post(
            f"{OLLAMA}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False, "options": LIMITS},
            timeout=TIMEOUT,
        )
    except requests.Timeout:
        raise CellError(f"{model} did not answer within {TIMEOUT} seconds.")
    except requests.RequestException:
        raise CellError("Ollama is not running. Start it, then try again.")
    if response.status_code == 404:
        raise CellError(f"{model} is not installed. Run: ollama pull {model}")
    try:
        body = response.json()
    except ValueError:
        body = {}
    answer = body.get("response", "").strip()
    if not response.ok or not answer:
        reason = str(body.get("error") or f"status {response.status_code}").strip().splitlines()[-1][:300].rstrip(".")
        # Ollama's memory saving setting does not fit every model, and only Ollama's own settings can change it.
        hint = " This model does not fit the OLLAMA_KV_CACHE_TYPE setting on this computer. Choose another model in Engine Settings." if "cache type" in reason.lower() else ""
        raise CellError(f"{model} gave no answer: {reason}.{hint}")
    return answer


# Small models often drift to English unless the language is named.
def language_rule(text):
    if re.search(r"[가-힣]", text):
        return "Answer in Korean. 반드시 한국어로 답하세요."
    return "Answer in the language of the question."


# @fn[run_cells]
# @returns: yields one event per finished cell. Each cell really sees the work of the cells before it.
def run_cells(text, history=()):
    models = state.active_models
    recent = "\n".join(f"{t.role}: {t.content[:600]}" for t in list(history)[-6:])
    context = f"Earlier conversation:\n{recent}\n\n" if recent else ""
    same = language_rule(text)

    matrix = ollama_call(models["Matrix"], f"{context}Question: {text}\n\nRestate what is being asked, then draft an answer. {same}")
    yield {"cell": "Matrix", "model": models["Matrix"], "text": matrix}

    synth = ollama_call(models["Synth"], f"Question: {text}\n\nDraft answer:\n{matrix[:3000]}\n\nFirst answer the question yourself, step by step. Then compare your answer with the draft. Name only mistakes you are sure of, and anything important that is missing. If the draft is right, say so briefly. {same}")
    yield {"cell": "Synth", "model": models["Synth"], "text": synth}

    cortex = ollama_call(models["Cortex"], f"{context}Question: {text}\n\nDraft answer:\n{matrix[:3000]}\n\nReview of the draft:\n{synth[:2000]}\n\nThe draft and the review can both be wrong. Where they disagree, work it out again. Write only the final answer, without mentioning the draft or the review. {same}")
    yield {"cell": "Cortex", "model": models["Cortex"], "text": cortex}


@app.get("/status")
def get_status():
    installed = installed_models()
    wanted = [state.active_models[c] for c in ("Matrix", "Synth", "Cortex")]
    return {
        "profile": state.profile,
        "models": state.active_models,
        "is_custom": state.is_custom,
        "ollama": installed is not None,
        "missing": [] if installed is None else [m for m in wanted if m not in installed and f"{m}:latest" not in installed],
    }


@app.post("/config/models")
def update_models(new_models: dict[str, str]):
    unknown = [c for c in new_models if c not in state.active_models]
    if unknown or not all(m.strip() for m in new_models.values()):
        raise HTTPException(400, "Unknown cell or empty model name")
    state.active_models.update(new_models)
    state.is_custom = True
    return {"status": "success", "active_models": state.active_models}


# One JSON object per line, sent as soon as each cell finishes.
@app.post("/chat")
def chat(query: Query):
    def events():
        start = time.time()
        try:
            for event in run_cells(query.text, query.history):
                yield json.dumps({**event, "seconds": round(time.time() - start, 1)}) + "\n"
            yield json.dumps({"done": True, "seconds": round(time.time() - start, 1), "tier": state.profile["tier"]}) + "\n"
        except CellError as e:
            yield json.dumps({"error": str(e)}) + "\n"
        except Exception:
            logging.exception("Chat failed")
            yield json.dumps({"error": "Something went wrong in the backend. See its window for details."}) + "\n"

    return StreamingResponse(events(), media_type="application/x-ndjson")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)

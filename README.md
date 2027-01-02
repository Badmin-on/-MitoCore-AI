# 🧠 MitoCore-AI: The Organic Intelligence Engine
> **"Unlocking High-Performance AI on Consumer Hardware via Bio-Inspired Synergy."**

---

> [!IMPORTANT]
> ### 💡 THE PARADIGM SHIFT: BEYOND MONOLITHIC AI
> **This project is more than just a tool—it is a proof-of-concept for a new way of thinking about intelligence.** 
> While we provide a working design, we invite you to focus on the **APPROACH and IDEAS** behind MitoCore-AI. 
>
> We propose that **Intelligence Density** (Intelligence per Watt/VRAM) is achieved not through bigger models, but through **Organic Synergy**. The true value here is the insight that SLMs can be orchestrated as cellular organelles to transcend their individual limitations. Use this code to gain new perspectives on how to build resilient, sovereign, and decentralized AI systems on the edge.

---

MitoCore-AI is a next-generation **Organic Mixture-of-Experts (MoE)** framework designed to extract maximum intelligence from low-spec hardware (optimized for **8GB VRAM**). 

![MitoCore-AI Hero Image](./mitocore_ai_hero.png)

While initially applied to the medical domain, MitoCore-AI is a generalized technology for **Edge-AI Optimization**. It transforms a collection of Small Language Models (SLMs) into one system where each model checks or completes the work of the others.

---

## 🔬 The Technology: Intelligence Density
MitoCore-AI addresses the "VRAM Wall" by treating model serving as a biological signaling process:
- **Matrix (Linguistic Hub):** Handles context and linguistic nuance (e.g., Gemma 3 4B).
- **Synth (Logic Core):** Enforces analytical reasoning and safety (e.g., Gemma 3 4B).
- **Cortex (Executive Nucleus):** Synthesizes multi-agent signals into strategic outputs (e.g., Gemma 3 4B).
- **Echo (State Memory):** Planned. It will manage long-term context using the **Feedback Memory** protocol.

---

## ⚡ What Works Today
![MitoCore-AI chat screen with the work of each cell opened](./docs/screenshot.png)

- **Three cells in a row:** Matrix drafts an answer, Synth reviews the draft, and Cortex writes the final answer from both.
- **Visible work:** the screen follows each cell as it finishes, and you can open what each one wrote.
- **Short memory:** the last few messages are sent along with each question.
- **Hardware check:** models are picked to fit your graphics memory, and you can change them in Engine Settings.
- **Clear problems:** the screen says when Ollama is off or a model is missing.

### Ideas Not Built Yet
- vLLM PagedAttention and Multi-LoRA serving
- Long-term memory with the Echo cell (arXiv:2603.12091)
- Decentralized coordination between cells (arXiv:2603.12096)

---

## 🚀 One-Click Installation
MitoCore-AI runs entirely on your own computer.

> [!WARNING]
> This is an experimental prototype. It has not been clinically tested and must not be used for diagnosis, treatment or any other medical decision.

### 1. Requirements
- **OS:** Windows for the scripts below. The Python and web code also run on Linux and macOS.
- **Tools:** Python 3.9+ and Node.js 22.12+ (or 20.19+)
- **Hardware:** 8GB VRAM (NVIDIA RTX 3060/4060 class or better)
- **Software:** [Ollama](https://ollama.com) installed and running.

### 2. Setup
Clone the repository and run the automated installer:
```powershell
git clone https://github.com/Badmin-on/-MitoCore-AI.git MitoCore-AI
cd MitoCore-AI
./setup_hospital.ps1
```

### 3. Launch
```powershell
./start_hospital.ps1
```

---

## 📑 Research & Publications
MitoCore-AI is based on original research conducted within the Antigravity Hub ecosystem. For detailed technical methodologies, benchmarks, and scaling dynamics, refer to the following:

- **[MitoCore-AI Research Paper](./research/MitoCore_AI_Research_Paper.md):** *Living AI Cell: A Biologically-Inspired MoE Architecture for High-Performance Inference on Consumer Edge Hardware.*
- **Feedback Memory Logic:** Inspired by *arXiv:2603.12091*.
- **Decentralized Multi-Agent Coordination:** Inspired by *arXiv:2603.12096*.

---

## 📊 Benchmarks
There are no verified figures that show a gain yet. Earlier numbers were removed because their raw results were not published. The figures in the research paper have the same limit.

**First result, 2027-01-01,** on a laptop with an 8 GB RTX 4070. These are the 16 arithmetic questions with clear wording:

| Setup | `gemma3:4b` alone | Three cells together |
|---|---|---|
| All cells `gemma3:4b` (default) | 9 right, 3.6s each | 9 right, 12.4s each |
| `phi3.5` as the reviewer | 11 right, 4.8s each | 10 right, 44.4s each |

The cells showed no gain in this small test, and took more than three times as long. Whether cooperating small models can beat one model is still an open question here.

Each run had 30 questions. 14 of them, about coins, were worded unclearly and are not counted above. That wording has since been fixed. The times cover all 30. Every question and answer: [default](./docs/benchmark-default.json), [phi3.5 as reviewer](./docs/benchmark-phi-review.json).

To measure it on your own computer, start Ollama and run:
```powershell
cd src
../venv/Scripts/python benchmark.py
```
It asks the same questions to each model alone and to the three cells together, and saves every question and answer in `benchmark_result.json`.

---

## ⚖️ License & Open Source Integrity
MitoCore-AI is released under the **MIT License**. This means the code, architecture, and research methodologies are free to use, modify, and distribute without any restrictions.

### Model Weight Licenses
The models orchestrated by MitoCore-AI typically follow their respective open-weight licenses:
- **EXAONE-3.5:** [EXAONE AI Model License Agreement](https://github.com/LG-AI-Research/EXAONE-3.5) (Research/NC)
- **Gemma 3:** [Gemma Terms of Use](https://ai.google.dev/gemma/terms)
- **Phi-3.5:** [MIT License](https://huggingface.co/microsoft/Phi-3-mini-4k-instruct/blob/main/LICENSE) (Permissive)
- **Llama-3.2:** [Llama 3.2 Community License](https://llama.meta.com/llama3/license/) (Permissive)
- **Qwen-2.5:** [Apache 2.0](https://github.com/QwenLM/Qwen2.5) (Permissive)

MitoCore-AI is committed to the **Democratization of AI**, ensuring that high-performance intelligence remains a public and personal asset.

**Author:** Alex
**Hub:** Antigravity (Advanced Agentic Architecture)

<div align="center">
  <a href="https://satyamjha108.github.io">
    <img src="./assets/header.svg" alt="Satyam Kumar — Local-First AI Systems & Edge MLOps" width="100%" />
  </a>

  <p>
    <a href="https://satyamjha108.github.io">Portfolio</a> ·
    <a href="https://linkedin.com/in/satyamkumarjhha">LinkedIn</a> ·
    <a href="https://instagram.com/satyam_jhha_">Instagram</a> ·
    <a href="https://github.com/Satyamjha108?tab=repositories">GitHub Repositories</a>
  </p>
</div>

---

### Flagship Systems

| Project | Description | Live App | Stack |
| :--- | :--- | :--- | :--- |
| **[Phone Link for Mac](https://github.com/Satyamjha108/phone-link-mac)** | Native macOS + Android continuity suite over local Wi-Fi: notifications, 22 FPS screen mirroring & touch control, two-way call audio, SMS inbox, and File Explorer. | [Launch Site ↗](https://satyamjha108.github.io/phone-link-mac/) | `SwiftUI` · `Kotlin` · `Network.framework` · `AVAudioEngine` |
| **[CampusOS](https://github.com/Satyamjha108/campus-os)** | Unified AI campus platform with student ERP, 75% attendance bunk planner, Zwinkit commerce/print queue, hostel gate-pass, and Hybrid RAG syllabus & scholarship engine. | [Launch App ↗](https://satyamjha108.github.io/campus-os/) | `React 19` · `TypeScript` · `FastAPI` · `Ollama` · `Docker` |
| **[Sentinel DevOps Agent](https://github.com/Satyamjha108/sentinel-devops-agent)** | Autonomous LangGraph PR reviewer with regex/entropy secret redaction, prompt-injection firewall, and ephemeral Docker verification sandboxes. | [Launch App ↗](https://satyamjha108.github.io/sentinel-devops-agent/) | `LangGraph` · `FastAPI` · `Docker SDK` · `OpenTelemetry` |
| **[Edge Vision MLOps](https://github.com/Satyamjha108/edge-vision-mlops)** | Real-time INT8 ONNX computer vision pipeline with FP32 vs. INT8 latency telemetry, ADWIN/PSI concept-drift detection, and automated LoRA retraining. | [Launch App ↗](https://satyamjha108.github.io/edge-vision-mlops/) | `ONNX Runtime` · `OpenCV` · `WebSockets` · `PyTorch` |

<details>
<summary><strong>▶ Click to Inspect System Architectures (Mermaid Flow)</strong></summary>

```mermaid
flowchart LR
  LAB["Apple Silicon 16GB Local AI Lab"] --> COS["CampusOS (Hybrid BM25 + Dense RRF)"]
  LAB --> SEN["Sentinel DevOps Agent (LangGraph + Docker Sandbox)"]
  LAB --> EDG["Edge Vision MLOps (ONNX INT8 + ADWIN/PSI)"]
  COS --> OLL["Ollama Q4_K_M / MLX"]
  SEN --> OLL
  SEN --> DOC["network_disabled=True Container"]
  EDG --> RET["Automated LoRA Retrain + INT8 Export"]
```

</details>

<details>
<summary><strong>▶ Click to View Apple Silicon Quantization &amp; Latency Benchmarks</strong></summary>

| Workload | Runtime / Precision | Memory Footprint | Measured Latency / Throughput |
| :--- | :--- | :--- | :--- |
| **CampusOS Hybrid RAG** | `Ollama Q4_K_M` + BM25 RRF | `5.4 GB` weights · `1.8 GB` KV | `94.8%` RRF Precision · `18.4 ms` retrieval |
| **Sentinel Docker Sandbox** | `sentinel-sandbox:py311` (`512MB` cap) | `4.8 GB` coder · `1.4 GB` runtime | `175 ms` cold start · `100%` secret redaction |
| **Edge Vision Inference** | `ONNX Runtime INT8` vs `FP32` | `-75%` tensor memory vs FP32 | `14.2 ms` INT8 p50 (`70 FPS`) vs `38.6 ms` FP32 |

</details>

---

### Open-Source Contributions

- **[BerriAI/litellm (`PR #58464` · Open)](https://github.com/BerriAI/litellm/pull/58464)** — Propagates top-level `require_approval` in MCP chat completions handler.
- **[traceloop/openllmetry (`PR #4855` · Open)](https://github.com/traceloop/openllmetry/pull/4855)** — Records token usage and duration metrics from OpenAI Agents span-end hooks.
- **[traceloop/openllmetry (`PR #4856` · Open)](https://github.com/traceloop/openllmetry/pull/4856)** — Handles tool-only chunks with missing or null content in Ollama chat streams.

---

### Technical Stack

- **AI & LLM Systems:** `Ollama` · `PyTorch` · `PEFT / LoRA` · `GGUF Quantization` · `LangGraph` · `Hybrid RAG (BM25 + Dense RRF)` · `Pydantic`
- **MLOps & Vision:** `ONNX Runtime (INT8/FP32)` · `OpenCV` · `ADWIN / PSI Drift Detection` · `OpenTelemetry` · `Prometheus`
- **Backend, Native & Web:** `SwiftUI` · `Kotlin` · `Python 3.11+` · `FastAPI` · `WebSockets / SSE` · `Docker` · `TypeScript` · `React 19` · `Tailwind CSS`

---

<div align="center">
  <img src="https://raw.githubusercontent.com/Satyamjha108/Satyamjha108/output/github-contribution-grid-snake-dark.svg" alt="Contribution Snake" width="100%" />
</div>

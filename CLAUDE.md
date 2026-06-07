# MyAI — Project Instructions for Claude

## Session start (mandatory)

Before doing ANY work, read these two files in order:

1. **[CODEBASE_STATE.md](CODEBASE_STATE.md)** — ground-truth architecture, component
   inventory, reference code map, performance targets, and completed/remaining list.
2. **[IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)** — prioritised roadmap (P0→P4),
   demo run-of-show, risks, open questions for the user.

These files are the source of truth. Do not rely on memory or guess at architecture
details — read them.

## After making changes (mandatory)

Whenever you complete a feature, fix a bug, or change any architecture detail, update
**CODEBASE_STATE.md** to reflect the new state:

- Mark items in §9 (Completed Features) and move them out of `IMPLEMENTATION_PLAN.md` §5.
- Update the component inventory table in §2 (Status column).
- Add a "Last updated: YYYY-MM-DD (session N — short summary)" line at the top.

Whenever you complete an item from the implementation plan, update
**IMPLEMENTATION_PLAN.md**:

- Add `**Status:** Done YYYY-MM-DD` to the relevant task.
- Remove it from §10 (Implementation Sequence) at the bottom.

## Project context

- **Theme:** Qualcomm Sparq 2026 — *Pervasive AI: Edge + Cloud Compute on Snapdragon*.
  Track: *Edge + Cloud AI by Product — On-Device Mobile AI*. Idea #5: **MyAI**.
- **Judging:** Innovation · Impact · Demo Maturity · Code Quality.
- **Headline claim:** privacy-first personal AI that works in airplane mode. The default
  APK declares **no `android.permission.INTERNET`** — kernel-enforced privacy, not a
  marketing claim. A second opt-in APK adds verified-cloud companion (Apple-PCC-style)
  to satisfy the Edge+Cloud theme literally.
- **4-tier routing:** T0 keyword (<1 ms) → T1 personal MLP 12-64-101 (<10 ms, online SGD)
  → T2 Qwen 2.5-1.5B INT4 via Genie/QNN (~100–200 ms) → T3 Llama 3.2 3B / Phi-3.5-mini
  INT4 via Genie (~200–600 ms).
- **Dream Cycle:** WorkManager(charging+idle+battery>50%) → rank-8 LoRA fine-tune on T2
  + online SGD on T1 → adapter hot-swap on next launch.

## Reference projects

| Path | Use for |
|---|---|
| `sparq-hackathon-2026/GenieInferenceEngine/` | Android Genie SDK template (text + image+text, JNI to libGenie.so) — port into `android/modules/tier-genie/`. |
| `sparq-hackathon-2026/LlamaCpp/` | llama.cpp ARM AAR fallback path for non-NPU phones. |
| `cabinai/` | Style guide for `CLAUDE.md` / `CODEBASE_STATE.md` / `IMPLEMENTATION_PLAN.md`; QGenie OpenAI-compatible call pattern (`backend/agents/agent6_complex.py`); BGE-small ONNX embedder pattern (`backend/agents/agent7_rag.py`); SSL bypass pattern (`httpx.Client(verify=False)` + `pip_system_certs`). |
| `ai-hub-models/` (symlink) | AI Hub export recipes for Llama, Qwen, Whisper. |
| `ai-hub-apps/` (symlink) | Production-quality Genie ChatApp template. |

## Code style

- **Kotlin** (Compose-first) for the Android app; **Java** only when required by the
  Genie SDK reference (port unchanged from `sparq-hackathon-2026`).
- Mirror cabinai conventions:
  - No comments unless the *why* is non-obvious.
  - No trailing summaries after edits.
  - No new abstractions beyond what the task requires.
  - Security: never log or expose `QAIC_API_KEY`, `APIGEE_TOKEN`, or `QGENIE_API_KEY`.
- `:app` (the headline build) MUST NOT declare `android.permission.INTERNET`. CI / unit
  test enforces this. `:app-plus` is the only build that may declare it.
- Every cloud-bound code path goes through `soft-cloud` module + a per-query consent
  modal + an audit-log write. No silent network calls — ever.

## File-organisation conventions

- One module per tier (`tier-router`, `tier1-mlp`, `tier-genie`, `tier-llamacpp`).
- One module per cross-cutting concern (`memory`, `voice`, `vision`, `dreamcycle`,
  `privacy`, `soft-cloud`).
- Models are external (`models/`, gitignored). Loaders take a path, not a bundled asset.
- The web companion (`web/index.html`, lifted from `myai/index.html`) is a *dashboard*
  only — never the source of truth for tier counts, memory, etc.

## When in doubt

Open questions live in `IMPLEMENTATION_PLAN.md` §8. If a session would be blocked on
one of them, surface it to the user via `AskUserQuestion` rather than guessing.

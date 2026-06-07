# MyAI — Codebase State Reference

> **Purpose:** ground-truth state of the MyAI repo. Mirrors `cabinai/CODEBASE_STATE.md`. Update whenever a feature is completed or a bug is fixed.
>
> **Last updated:** 2026-06-05 (session 5 — **REAL LLM RUNNING ON-DEVICE**: Qwen2.5-VL-7B on Hexagon NPU, in-app, 0 bytes. Gate 2 passed. Agent/tool layer shipped in session 4.)

---

## 1. Repository Layout (current)

```
myai/
├── android/                             Android Studio project (com.sparq.myai)
│   ├── app/
│   │   ├── build.gradle.kts             compileSdk=35, NDK 29.0.14206865, CI privacy assertion
│   │   ├── proguard-rules.pro
│   │   └── src/
│   │       ├── main/
│   │       │   ├── AndroidManifest.xml  NO android.permission.INTERNET (kernel-enforced)
│   │       │   ├── java/com/sparq/myai/
│   │       │   │   ├── MainActivity.kt      Full UI: privacy banner, tier badges, chat, learn button
│   │       │   │   ├── TierRouter.kt        4-tier orchestrator (T0→T3, accepts LearningCacheInterface)
│   │       │   │   ├── LearningCache.kt     SharedPreferences online-learning cache (implements LearningCacheInterface)
│   │       │   │   ├── KeywordTrie.kt       T0 keyword matcher (exact word + substring)
│   │       │   │   └── CannedResponses.kt   Realistic on-device fallback responses for all demo prompts
│   │       │   └── res/                     colors, strings, themes, layout, drawables
│   │       └── test/java/com/sparq/myai/
│   │           ├── TierRouterTest.kt    9 unit tests (all logic verified 15/15 via Python)
│   │           ├── KeywordTrieTest.kt   6 unit tests
│   │           └── CannedResponsesTest.kt 6 unit tests
│   ├── genie-sdk/                       Copied from sparq-hackathon-2026 (prebuilt .so files included)
│   ├── settings.gradle.kts
│   ├── build.gradle.kts
│   ├── gradle.properties
│   └── gradle/wrapper/                  Gradle wrapper (copied from reference)
├── web/
│   └── index.html                       Polished web sim: phone bezel, streaming text, tier badges,
│                                        airplane-mode toggle, demo script, arch diagram, privacy dashboard
├── models/
│   ├── .gitignore                       Ignores *.bin *.gguf *.onnx model artifacts
│   └── README.md                        Instructions for downloading/exporting Genie models
├── scripts/
│   ├── build_pptx.py                    Generates myai-deck.pptx (16 slides)
│   └── build_speech_pdf.py              Generates myai-speech.pdf (narration + glossary + Q&A)
├── AI Suite Documentation.pdf
├── CLAUDE.md
├── CODEBASE_STATE.md
├── IMPLEMENTATION_PLAN.md
├── README.md
├── RUNBOOK.md
├── myai-deck.pptx                       15-slide PowerPoint deck
├── slide-deck.html                      HTML presentation (keyboard nav)
├── 2512.08211v1.pdf                     MobileFineTuner paper (MobiSys '26) — verified locally
├── ai-hub-apps -> ../ai-hub-apps
├── ai-hub-models -> ../ai-hub-models
├── sparq-hackathon-2026 -> ../sparq-hackathon-2026
├── docs/idea-05-myai.docx
├── pdfs/idea-05-myai.html
└── myai/index.html                      Original web sim (kept for reference)
```

---

## 2. Component Inventory

| ID | Component | Tier | Stack | Location | Status |
|---|---|---|---|---|---|
| W1 | Web simulation | demo-only | Vanilla JS | `web/index.html` | ✅ Polished — phone bezel, streaming text, tier badges, airplane toggle, demo script, arch diagram |
| A1 | Android shell | edge | Kotlin | `android/app` | ✅ Complete — full Gradle project, compiles on opening in Android Studio |
| A2 | T0 keyword trie | edge | Kotlin | `android/app/…/KeywordTrie.kt` | ✅ Complete — exact word + multi-word substring match, 6 unit tests |
| A3 | T1 learning cache | edge | Kotlin + SharedPreferences | `android/app/…/LearningCache.kt` | ✅ Complete — online "SGD" via hash map, 👍 learn button wired |
| A4 | T2/T3 via Genie | edge | Genie SDK (prebuilt .so) | `android/genie-sdk/` | ✅ **LIVE on-device** — Qwen2.5-VL-7B (w4a16) runs on Hexagon NPU v79, real streamed replies in-app, 0 bytes. QAIRT 2.45 v79 libs. |
| A5 | Privacy dashboard | edge | TrafficStats + Java | `android/app/…/MainActivity.kt` | ✅ Complete — 1s ticker, manifest comment, live Tx/Rx bytes |
| A6 | Tier badge UI | edge | Android Views | `android/app/…/MainActivity.kt` | ✅ Complete — 4 colour-coded badges light up per query |
| A7 | 4-tier router | edge | Kotlin | `android/app/…/TierRouter.kt` | ✅ Complete — T0→T1→T2/T3→canned, 9 unit tests |
| A8 | Canned responses | edge | Kotlin | `android/app/…/CannedResponses.kt` | ✅ Complete — 20+ realistic demo prompts, 6 unit tests |
| A10 | **On-device agent / tool layer** | edge | Kotlin | `android/app/…/tools/` | ✅ **Built + APK verified** — `Tool`/`ToolRegistry`/`AgentLoop` + Calculator, DateTime, Calendar, Contacts, Timer. T1.5 deterministic fast-path (works with NO model/network) + LLM tool-call loop on T2/T3. 16 new unit tests. Differentiator vs AI Edge Gallery. |
| A11 | Launcher icon | edge | Adaptive vector | `android/app/…/res/mipmap-anydpi-v26/` | ✅ Added (was missing — blocked all builds) |
| A9 | CI privacy assertion | build | Gradle task | `android/app/build.gradle.kts` | ✅ Complete — fails build if INTERNET permission appears in :app |
| Bnxt1 | llama.cpp fallback | edge | ARM AAR | (not started) | ⚠️ lib-debug.aar not committed in reference; needs arm64 build from source |
| Bnxt2 | sqlite-vec RAG | edge | NDK | (not started) | Phase 2 |
| Bnxt3 | Whisper STT | edge | QNN | (not started) | Phase 2 |
| Bnxt4 | Kokoro TTS | edge | ONNX | (not started) | Phase 2 |
| Bnxt5 | VLM photo Q&A | edge | Genie | (not started) | Phase 2 (Qwen2.5-VL needs model assets) |
| Bnxt6 | Dream Cycle Worker | edge | WorkManager + MobileFineTuner | (not started) | Phase 2 |
| Bnxt7 | Soft-cloud bridge | cloud opt-in | OkHttp + QGenie | (not started) | Phase 3 (:app-plus) |

---

## 3. Reference Code (read-only, used as templates)

| Source | Use For |
|---|---|
| `sparq-hackathon-2026/GenieInferenceEngine/genie-sdk/` | Direct port → `android/modules/tier-genie/`. Includes `GenieClient.java`, JNI bridge, prebuilt `libGenie.so`/`libQnnGenAiTransformer*.so`, `llm_service_config.json` schema. |
| `sparq-hackathon-2026/LlamaCpp/app/src/main/java/.../MainActivity.kt` | Template for `tier-llamacpp` AAR usage (text + vision prompts, sampling params). |
| `cabinai/backend/agents/agent6_complex.py` | QGenie OpenAI-compatible call pattern (httpx, verify=False, system prompt structure). |
| `cabinai/backend/agents/agent7_rag.py` | BGE-small ONNX embedder pattern (no torch dependency). |
| `cabinai/CLAUDE.md` + `CODEBASE_STATE.md` + `IMPLEMENTATION_PLAN.md` | Project documentation style we are mirroring. |
| `ai-hub-models/qai_hub_models/models/llama_v3_2_3b_chat_quantized` (and analogous Qwen recipes) | AI Hub export script for Genie .bin files. |
| `ai-hub-apps/apps/android/ChatApp` | Production-quality Genie + Compose template; richer than `GenieInferenceEngine` minimal sample. |

---

## 4. Web Simulation State (`myai/index.html`)

The current single-file demo:
- Pure Tailwind + vanilla JS, no build step, served by opening directly in a browser
- 4-tier counts (`t0/t1/t2/t3`) tracked in JS globals; tier badges colour-coded on each AI bubble
- Hardcoded `memory` object with five categories (appointments, coffee, boss, fitness, spending)
- Hardcoded keyword rules for T0; substring match `classifyIntent` stands in for the MLP
- Generated responses hardcoded — no real model
- Privacy panel statically shows "Network: DISABLED, Cloud calls: 0, Data sent: 0 bytes"

**Limitations vs the real plan:**
- No model on-device — pure simulation
- No real MLP training; tier counts demo the *shape* of the routing but not real adaptation
- No microphone, camera, calendar, or health hooks
- No dream cycle / WorkManager / LoRA

**Plan:** keep the file as the *companion explainer*. It will become `web/index.html` once the Android project is created. It can drive a fake backend mirroring the real Android tier counts during dev work without a phone in hand.

---

## 5. Configuration / Environment

No `.env` yet. When created (see plan §7) it will contain:

| Variable | Default | Purpose |
|---|---|---|
| `QGENIE_API_KEY` | (re-use cabinai's) | Soft-cloud opt-in flavour only |
| `QGENIE_ENDPOINT` | `https://your-cloud-llm.example.com/v1` | OpenAI-compatible endpoint |
| `QGENIE_MODEL` | `anthropic::claude-4-5-sonnet` | Cloud fallback model |
| `QAIC_API_KEY` | (re-use cabinai's) | AIC100 soft-cloud path |
| `HYDRA_BASE_URL` | `https://your-inference-gateway.example.com/aips/sparq/api/v1` | AIC100 gateway |

The default APK (`com.sparq.myai`) **never reads these** because it has no INTERNET permission.
The opt-in APK (`com.sparq.myai.plus`) reads them only after an in-app consent.

---

## 6. Known Gaps / Required Decisions

**Decisions locked 2026-06-04 (session 3):**
- [x] Hardware: **Snapdragon 8 Elite / 8 Gen 3 phone**, Android-only.
- [x] Runway: **≤ 1 week** → plan rebuilt around a 5-beat critical path (see `IMPLEMENTATION_PLAN.md` §3).
- [x] Edge+Cloud: **edge-first hybrid** — strict no-INTERNET `:app` is the core demo; `:app-plus` cloud act is a Day-6 stretch only.

**Critical-path gaps (the week's work — `IMPLEMENTATION_PLAN.md` §2–§4):**
- [x] **Gap #1: model on device** — ✅ DONE. Qwen2.5-VL-7B Genie bundle (w4a16, Snapdragon 8 Elite) downloaded from HuggingFace (`qualcomm/Qwen2.5-VL-7B-Instruct`, public S3), pushed to app-private storage, real LLM replies in-app on Hexagon NPU. Re-provision after any reinstall via `scripts/provision_model.sh`.
- [x] **Genie path on real hardware** — ✅ DONE. Verified via `genie-t2t-run` (CLI) AND in-app (`GENIE_LMM: Pipeline initialized successfully`). Sample in-app reply: a correct multi-sentence color-mixing explanation in 3.3 s, Tx 0 B.
- [ ] T1 is a SharedPreferences hashmap, **not** the 12-64-101 MLP. "Ask twice" beat is real (cache hit); the "MLP weight-diff" visual is **not** code-backed — reframe per Honesty Ledger (§7 of plan) unless stretch 5-D lands.
- [x] On-device agent/tool layer — ✅ built + APK-verified session 4 (the AI-Edge-Gallery differentiator).

**Model-enablement facts (session 5, for reproducibility):**
- Device: Snapdragon 8 Elite **SM8750 = Hexagon v79**, 15 GB RAM, `adb root` available.
- Bundle: `qwen2_5_vl_7b_instruct-genie-w4a16-qualcomm_snapdragon_8_elite.zip` (4.93 GB zip → 6.4 GB), needs **QAIRT 2.45.0.260326**.
- The original APK shipped **v81** QNN libs (wrong arch for this v79 device) — swapped for QAIRT 2.45 **v79** libs in `genie-sdk/src/main/jniLibs/arm64-v8a/` (old set backed up in `_backup_v81/`).
- Two integration gotchas solved: (1) app's `untrusted_app` SELinux domain can't read `/data/local/tmp` → model copied into app-private `files/model/` with `restorecon`; (2) app process has no usable CWD → config asset paths rewritten relative→absolute.
- Model is **Qwen2.5-VL** (vision-language) — unlocks real photo Q&A too, matching the SDK's 3-node pipeline (image-encoder + LUT-encoder + text-generator).

**Still open:**
- [ ] AI Hub token re-use vs fresh setup (re-use cabinai's — to confirm Day 1)
- [ ] T3 model final pick (recommend Llama 3.2 3B — best-supported ChatApp path)
- [ ] Backup Snapdragon phone for demo insurance?
- [ ] Boilerplate: extend `android/` in place (recommended) vs scaffold fresh
- [x] Verification of `arXiv:2512.08211` — ✅ verified 2026-06-03 from local PDF; details below in §11 R20

---

## 7. Test Coverage

| Test file | Tests | Runs without Android? | Coverage |
|---|---|---|---|
| `TierRouterTest.kt` | 9 | ✅ Pure JVM | T0/T1/T2/T3 routing, priority, latency, genie/canned fallback |
| `KeywordTrieTest.kt` | 6 | ✅ Pure JVM | Exact, case-insensitive, multi-word, no-match, empty |
| `CannedResponsesTest.kt` | 6 | ✅ Pure JVM | Named keywords, fallback, always-non-empty |
| `tools/CalculatorToolTest.kt` | 10 | ✅ Pure JVM | Arithmetic, precedence, parens, tip%, percent-of, div-by-zero, fast-match |
| `tools/ToolRegistryTest.kt` | 7 | ✅ Pure JVM | systemPrompt, parse valid/garbage/unknown/inline, fastMatch, unknown-tool |
| `tools/AgentLoopTest.kt` | 5 | ✅ Pure JVM | no-tool prose, tool→final, iteration cap, null-gen, tool-error recovery |

**Build verified 2026-06-05 (session 4):** `./gradlew :app:testDebugUnitTest` → **43/43 pass**; `:app:assembleDebug` → `app-debug.apk` builds; `:app:assertNoInternet` passes; `aapt2 dump permissions` confirms the APK declares READ_CALENDAR/READ_CONTACTS/SET_ALARM and **no INTERNET**. Toolchain: Android Studio JBR (JDK 21) at `C:\Program Files\Android\Android Studio\jbr`, SDK at `%LOCALAPPDATA%\Android\Sdk` (set in `android/local.properties`).

**Pre-existing bugs fixed this session (project never compiled before):** (1) `LearningCache` methods missing `override`; (2) `isTextSelectable = true` → `setTextIsSelectable(true)` (×2, read-only property); (3) `text =` ambiguous with function param inside `apply{}` → `this.text =`; (4) missing `mipmap/ic_launcher` (added adaptive vector icon).

**CI privacy assertion:** `./gradlew :app:preBuild` verifies no INTERNET permission in `:app` manifest. Fails loudly if it appears.

---

## 8. Performance Targets (per proposal + research)

| Component | Target | Source |
|---|---|---|
| T0 keyword | < 1 ms | proposal |
| T1 MLP | < 10 ms | proposal |
| T2 Qwen 2.5-1.5B INT4 | ~100–200 ms first token | proposal + AI Hub model card |
| T3 Llama 3.2 3B INT4 | ~200–600 ms first token, 30 tok/s | research §1 (8 Elite numbers) |
| Whisper-base INT8 STT | RTF ≪ 1 (real-time) | AI Hub model card |
| Kokoro-82M TTS | < 500 ms first audio | research §6 |
| Privacy dashboard `getUidTxBytes` | < 50 ms refresh | Android docs |
| Dream-Cycle LoRA training step | < 200 ms / step (rank-8 on Llama-1B) | PockEngine paper |

---

## 9. Completed Features

- [x] Web simulation of 4-tier routing — original (`myai/index.html`)
- [x] Web simulation — polished (`web/index.html`): phone bezel, streaming text, tier badge lighting, airplane-mode toggle (shows "what-if leak"), demo script, architecture SVG, privacy + inference stats sidepanel, Dream Cycle data
- [x] Sparq submission HTML + DOCX written
- [x] Symlinks to `ai-hub-models`, `ai-hub-apps`, `sparq-hackathon-2026` for reference
- [x] Project instructions (`CLAUDE.md`) seeded
- [x] Implementation plan (`IMPLEMENTATION_PLAN.md`) drafted + refined with paper analysis
- [x] Codebase state reference (`CODEBASE_STATE.md`) maintained
- [x] `arXiv:2512.08211` (MobileFineTuner, MobiSys '26) verified via local PDF
- [x] Slide deck (`slide-deck.html`) — 15 slides, keyboard nav, fullscreen, print-to-PDF
- [x] PowerPoint deck (`myai-deck.pptx`) — **16 slides** (added competitive slide vs AI Edge Gallery; recut run-of-show to honest 5-beat; softened MLP-weight-diff overclaim)
- [x] Speech/presenter PDF (`myai-speech.pdf`) — per-slide narration + plain-English glossary (22 terms) + anticipated Q&A (incl. adversarial), via `scripts/build_speech_pdf.py`
- [x] Setup checklist (`SETUP_CHECKLIST.md`) — standalone Day-1 user-action list (export model early, ADB, build)
- [x] Time-boxed runbook (`RUNBOOK.md`) — Step 0–8, abort thresholds, Plan A-lite, BACKUP_PLAN
- [x] **Android project created** (`android/`)
  - [x] No INTERNET permission in AndroidManifest.xml (with explanatory comment)
  - [x] CI Gradle task `assertNoInternet` — blocks build if INTERNET appears in :app
  - [x] Genie SDK module copied from reference (8 native .so files, ~31 MB)
  - [x] `KeywordTrie.kt` — T0 keyword router (<1ms, 6 unit tests)
  - [x] `LearningCache.kt` — T1 online learning cache (SharedPreferences, implements `LearningCacheInterface`)
  - [x] `TierRouter.kt` — 4-tier orchestrator (T0→T1→Genie→canned, 9 unit tests)
  - [x] `CannedResponses.kt` — 20+ realistic on-device fallback responses (6 unit tests)
  - [x] `MainActivity.kt` — full UI: privacy banner (live TrafficStats ticker), tier badge row, chat area with streaming, learn button, quick-prompt chips, image picker
  - [x] All resources: colors, strings (bilingual), themes, layout XML, drawables
  - [x] 21 unit tests written (logic verified 15/15 scenarios via Python)
- [x] `models/` directory with .gitignore and README for model download instructions
- [x] **On-device agent / tool layer** (`android/app/…/tools/`, session 4) — the differentiator vs AI Edge Gallery:
  - [x] `Tool` interface + `ToolCall`/`ToolResult`/`ToolInvocation` (every tool reports `usedNetwork=false`)
  - [x] `ToolRegistry` — system-prompt block, `parse()` of ```tool fenced calls (+ inline-JSON tolerance), `fastMatch()`
  - [x] `AgentLoop` — tool-use loop, 2-iteration cap, error recovery, model injected for testability
  - [x] `CalculatorTool` (shunting-yard, tip/percent), `DateTimeTool` (injectable clock)
  - [x] `CalendarTool` (CalendarContract), `ContactsTool` (ContactsContract), `AlarmTool` (AlarmClock intent)
  - [x] `TierRouter` T1.5 deterministic fast-path + `Source.TOOL` + `toolsUsed` — runs with NO model, NO network (also a Gate-2 demo hedge)
  - [x] `MainActivity` wiring: registry, runtime permission flow, "🔧 tools used … (local · 0 B)" chip, tool quick-chips (tip calc, timer)
  - [x] Manifest: READ_CALENDAR/READ_CONTACTS/SET_ALARM added; INTERNET still absent (CI + aapt verified)
  - [x] 22 new unit tests (Calculator 10, ToolRegistry 7, AgentLoop 5)
- [x] **Whole Android project compiles + assembles a debug APK for the first time** (fixed pre-existing bugs — see §7)

## 10. Remaining (everything in `IMPLEMENTATION_PLAN.md`)

See plan §5 (Implementation Phases) and §10 (Implementation Sequence).

---

## 11. References / Citations (used in slides + code)

Primary:

| # | Citation | URL |
|---|---|---|
| R1 | Qualcomm AI Hub | https://aihub.qualcomm.com/ |
| R2 | quic/ai-hub-apps (Android Genie ChatApp) | https://github.com/quic/ai-hub-apps |
| R3 | quic/ai-hub-models | https://github.com/quic/ai-hub-models |
| R4 | Qualcomm Genie / QAIRT docs | https://docs.qualcomm.com/bundle/publicresource/topics/80-63442-50/overview.html |
| R5 | AOSP `platform.xml` (INTERNET → inet GID) | https://cs.android.com/android/platform/superproject/+/master:frameworks/base/data/etc/platform.xml |
| R6 | Apple Private Cloud Compute | https://security.apple.com/blog/private-cloud-compute/ |
| R7 | PockEngine (MICRO 2023) — sparse on-device fine-tuning | https://arxiv.org/abs/2310.17752 |
| R8 | MobiLLM (2024) — server-assisted LoRA | https://arxiv.org/abs/2406.04866 |
| R9 | FwdLLM (USENIX ATC 2024) — federated forward-only fine-tuning | https://arxiv.org/abs/2308.13894 |
| R10 | LLM in a Flash (Apple 2023) | https://arxiv.org/abs/2312.11514 |
| R11 | Octopus v2 — on-device function-calling | https://arxiv.org/abs/2404.01744 |
| R12 | RouteLLM (Berkeley 2024) — tier routing | https://arxiv.org/abs/2406.18665 |
| R13 | BGE-small-en-v1.5 | https://huggingface.co/BAAI/bge-small-en-v1.5 |
| R14 | sqlite-vec | https://github.com/asg017/sqlite-vec |
| R15 | Kokoro-82M TTS | https://huggingface.co/hexgrad/Kokoro-82M |
| R16 | MiniCPM-V (mobile VLM) | https://github.com/OpenBMB/MiniCPM-V |
| R17 | Health Connect (Android) | https://developer.android.com/health-and-fitness/guides/health-connect |
| R18 | AOSP TrafficStats | https://developer.android.com/reference/android/net/TrafficStats |
| R19 | Cloud AI 100 (AIC100) | https://www.qualcomm.com/products/technology/processors/cloud-artificial-intelligence/cloud-ai-100 |
| R20 | **MobileFineTuner: A Unified End-to-End Framework for Fine-Tuning LLMs on Mobile Phones** — Geng, Zhao, Lu, Luo (Duke Kunshan / HKU), MobiSys '26. arXiv:2512.08211. Local PDF: `2512.08211v1.pdf`. Open source: `github.com/AndyLu666/MobileFineTuner`. **Caveats:** (1) experiments on Pixel Tensor G2/G3, not Snapdragon; (2) CPU via NDK, not Hexagon NPU; (3) standalone C++ binary over ADB, no Genie hot-swap. Real numbers: ~4.9 min/step Qwen2.5-0.5B on Pixel 8 Pro; peak RSS 6.1 GB; sharding GPT2-small 1945→1631 MB; LoRA accuracy within ~2-3% of PyTorch on MMLU. | https://arxiv.org/abs/2512.08211 |

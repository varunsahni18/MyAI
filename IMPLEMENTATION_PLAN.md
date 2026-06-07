# MyAI — Implementation Plan (Sparq 2026)

> **Status:** v1.1 — 2026-06-05. Rewritten around a **1-week critical path to a live on-device demo**. **Session 4 update:** on-device agent/tool layer built; whole project now compiles + assembles a debug APK; 43 unit tests pass (see CODEBASE_STATE §7).
> **Hardware (confirmed):** Snapdragon **8 Elite / 8 Gen 3 phone**, Android 15+. Android-only (no iOS).
> **Goal:** Win the Qualcomm Sparq 2026 demo. Theme: *Pervasive AI: Edge + Cloud Compute on Snapdragon*. Track: *Edge + Cloud AI by Product — On-Device Mobile AI*. Idea #5: **MyAI**.
> **Judging:** Innovation · Impact · Demo Maturity & Readiness · Code Quality.

---

## 0. How to read this plan

The previous plan was a 13-day, P0→P4 wishlist (voice, vision, sqlite-vec, federated LoRA, X Elite laptop…). With **one week** and **one phone**, that scope guarantees a half-finished demo. This plan inverts it:

- **§3 Critical Path** is the *only* thing that must work on demo day. Five things. Nothing else.
- **§4 Day-by-day** sequences those five against a 7-day runway with hard go/no-go gates.
- **§5 Stretch** is everything that improves the demo *if* the critical path lands early. None of it is load-bearing.
- **§6 Cut list** says explicitly what we are *not* building, so we never half-build it.

The headline claim — **no `android.permission.INTERNET`, kernel-enforced, provable on stage** — is already true in the repo today ([android/app/src/main/AndroidManifest.xml](android/app/src/main/AndroidManifest.xml)). The week's job is to put a *real model* behind it and make the *"learns you"* beat real.

---

## 1. Decisions locked for this build

| Decision | Choice | Rationale |
|---|---|---|
| Hardware | 8 Elite / 8 Gen 3 phone | Confirmed available. Hexagon NPU + Android 15 → Genie runs Qwen/Llama on-device. Full live demo is the centerpiece, not a sim. |
| Platform | Android only | Per user. No iOS, no laptop build this week. |
| Edge + Cloud act | **Edge-first hybrid.** Strict no-INTERNET APK (`:app`) is the star and the entire core demo. The opt-in cloud APK (`:app-plus`) is a **Day-6 stretch** (§5-A) — built only if Days 1–5 land. If cut, it degrades cleanly to one architecture slide labelled "roadmap." | Theme says "Edge + Cloud," but a flaky live cloud call can sink the demo. We satisfy the theme on the slide and in `:app-plus` *if* time allows, while the bulletproof part of the demo never touches a network. |
| Centerpiece beats | (1) Privacy proof, (2) Real LLM reply on NPU, (3) "Ask twice → instant" learning, (4) Tier-badge routing, (5) Live privacy dashboard | These are the four judging criteria made visible. See §3. |
| Dream Cycle / voice / vision | **Roadmap, not demo.** Shown as a recorded clip / dev-panel log / architecture slide, honestly labelled "Phase 2." | Each is multi-day on its own. MobileFineTuner is a C++/ADB binary (not in-app) — wiring it into a WorkManager LoRA hot-swap in a week is not credible. |

---

## 2. Where the code is today (verified 2026-06-04)

**Real and working:**
- Full Android Studio project, `com.sparq.myai`, compiles. No INTERNET permission + explanatory comment.
- [TierRouter.kt](android/app/src/main/java/com/sparq/myai/TierRouter.kt) — T0→T1→T2/T3→canned, interface-driven, blocking Genie call via `CountDownLatch`.
- [KeywordTrie.kt](android/app/src/main/java/com/sparq/myai/KeywordTrie.kt) (T0), [LearningCache.kt](android/app/src/main/java/com/sparq/myai/LearningCache.kt) (T1, SharedPreferences hashmap), [CannedResponses.kt](android/app/src/main/java/com/sparq/myai/CannedResponses.kt).
- [MainActivity.kt](android/app/src/main/java/com/sparq/myai/MainActivity.kt) — privacy `TrafficStats` ticker, tier badges, chat, 👍 learn button, image picker, quick chips.
- **Genie SDK fully ported** into [android/genie-sdk/](android/genie-sdk/): `GenieClient`, JNI bridge, image preprocessors, all 8 `arm64-v8a` `.so` files present (~31 MB).
- CI privacy assertion (`assertNoInternet`). 21 unit tests (logic validated via Python).

**The gaps that stand between "compiles" and "demos" (this week's work):**

| Gap | Impact on demo | Fixed in |
|---|---|---|
| **No model `.bin` on device** — T2/T3 fall through to `CannedResponses` | Without this the "real LLM" beat is fake. **This is gap #1.** | §4 Day 1–2 |
| Genie path **never tested on real hardware** | Unknown if `GenieClient` + our `.so` + AI Hub `.bin` actually load. Highest-risk unknown. | §4 Day 2 |
| T1 is a **hashmap, not the 12-64-101 MLP** | The "learns you" beat works (cache hit is instant + real), but the *MLP weight-diff* visual in the deck is not backed by code. | Reframe (§3-C) or §5-D |
| `:app-plus` cloud flavour | Theme "Edge+Cloud" only shown on a slide, not live | §5-A (stretch) |
| Voice / vision / sqlite-vec / Dream Cycle | Deck currently implies these are live | Recut as roadmap (§6) |

---

## 3. The Critical Path — the five things that must work on stage

Each maps to a judging criterion and a demo beat. If we have *only* these five, we have a winning demo.

### 3-A · Privacy proof *(Innovation + Demo Maturity)* — **already done, must stay done**
- App has no INTERNET permission; `TrafficStats` ticker shows `0 B` live.
- **Acceptance:** on the demo phone in airplane mode, `adb shell dumpsys package com.sparq.myai | grep INTERNET` prints nothing; the in-app dashboard shows `Tx 0 B / Rx 0 B` and stays there for the entire demo.
- **Work remaining:** none functionally. Add a one-line "INTERNET permission: ❌ NOT DECLARED" row to the dashboard if not already prominent. Verify `dumpsys` output on the actual phone.

### 3-B · Real LLM reply on the NPU *(Demo Maturity + Code Quality)* — **gap #1, highest priority**
- Export **one** model from AI Hub (recommend **Llama 3.2 3B INT4** — ChatApp's out-of-the-box path, best-supported), push the `.bin` bundle + `tokenizer.json` + `genie_config.json` to the device, point `GenieClient` at it, get a streamed reply on the Hexagon NPU.
- **Acceptance:** typing "Explain why the sky is blue in one sentence" returns a coherent streamed answer in <2 s first-token, T3 badge lit, `TrafficStats` still `0 B`.
- **Why Llama 3.2 3B not Qwen-1.5B first:** it is the *documented, tested* ChatApp path (`pip install "qai-hub-models[llama-v3-2-3b-instruct]"`, prompt format already in the SDK). Getting *any* model live de-risks everything. Add Qwen-1.5B as T2 only after T3 works (§5-C).

### 3-C · "Ask twice → instant" learning *(Innovation)* — **works today, reframe honestly**
- First ask of a novel question → T3 (full LLM, ~600 ms+). User taps 👍 → `LearningCache.learn()`. Same question again → T1 cache hit, <10 ms, badge flips green.
- **Acceptance:** demonstrable latency drop from hundreds of ms (T3) to single-digit ms (T1) on the second identical ask, with the tier badge visibly changing.
- **Honesty fix:** the deck/speech currently imply a *12-64-101 MLP weight diff*. The cache is real and the latency story is real, but **drop the "MLP weight-diff" visual** unless §5-D lands. Narrate it as "the router learned this answer and now serves it locally in 8 ms" — true and impressive without overclaiming. (See §7 Honesty Ledger.)

### 3-D · Visible tier routing *(Innovation + Demo Maturity)* — **done, polish**
- Per-message badge: T0 red / T1 green / T2 amber / T3 yellow + latency + source label. Already in `MainActivity`.
- **Acceptance:** every message shows its tier + measured latency; the four header badges light correctly.
- **Work remaining:** sanity-check colors/labels on the phone screen at projector distance (bump font sizes if needed).

### 3-E · Live privacy dashboard *(Impact + Demo Maturity)* — **done, polish**
- Live `getUidTxBytes/RxBytes`, network-state line, manifest hash.
- **Acceptance:** readable from across a room; updates every 1 s; survives the whole demo at `0 B`.
- **Work remaining:** add manifest SHA-256 line (precompute, display static) and "Last network attempt: never" for rhetorical punch.

### 3-F · On-device agent / tools *(Innovation — the AI-Edge-Gallery differentiator)* — **built session 4, APK-verified**
- The model uses **on-device tools**: calculator/tip, date/time, calendar, contacts, set-a-timer. Deterministic T1.5 fast-path runs them with **no model and no network**; the LLM can also call them via a tool-use loop on T2/T3. Every answer shows "🔧 tools used … (local · 0 B)".
- **Why it matters:** Google AI Edge Gallery matches us on chat/vision/audio but **cannot use tools**. This is the wedge — "a chatbot vs an agent that acts, sealed by the OS." It's also a **Gate-2 hedge**: calculator/timer/calendar work live even if Genie never loads.
- **Acceptance (verified in code/tests; confirm on phone):** "18% tip on $47.50" → "$8.55 (local · 0 B)" with no model; "Set a 10-minute timer" → system timer fires; calendar query → real on-device events after one permission grant; `TrafficStats` stays `0 B`.

---

## 4. Day-by-day (7-day runway)

> Dates are relative (Day 1 = first focused build day). Each day ends with a **GATE** — a yes/no you can answer in 2 minutes. A failed gate triggers the named fallback, not a scramble.

### Day 1 — Hardware bring-up + model export kickoff *(de-risk the two biggest unknowns first)*
- **You (user):** confirm phone is ADB-debuggable; confirm AI Hub token works (`qai-hub configure`); kick off `python -m qai_hub_models.models.llama_v3_2_3b_instruct.export --device "Snapdragon 8 Elite QRD" --output-dir genie_bundle --skip-profiling --skip-inferencing` (1–2 h, can run unattended). See §8 checklist.
- **Me/we:** build the existing `:app` debug APK, install on the phone, verify it launches, privacy ticker runs, canned responses work, `dumpsys` shows no INTERNET.
- **GATE 1:** APK runs on the phone + model export job submitted. *Fallback if export blocked (proxy/token):* use a community-mirrored pre-exported Llama/Qwen Genie bundle, or fall back to ChatApp's downloadable binaries.

### Day 2 — Get the model talking through Genie *(the make-or-break day)*
- Push `genie_bundle/*.bin` + `tokenizer.json` to app's files dir; adapt `genie_config.json` paths (the SDK resolves `<models_path>` / `<tokenizer_path>` placeholders).
- Wire `GenieClient.initialize()` to the on-device model dir; get one streamed reply.
- **GATE 2 (critical):** a typed question returns a real streamed NPU answer. *Fallback if Genie won't load on this phone's meta-build (a known ChatApp limitation):* (a) try lower context length (2048) re-export; (b) try the `genie-sdk-release.aar` prebuilt path; (c) **worst case** — run the demo with high-quality canned responses + a *recorded* clip of Genie working on a QDC device, and lead harder on the privacy + routing story. Decide by end of Day 2 so the rest of the week adapts.

### Day 3 — Make the demo flow bulletproof
- Tune system prompt + sampling for crisp, short, on-brand answers ("running entirely on your Snapdragon, no internet").
- Lock the 5-beat run-of-show (§9). Pre-seed `LearningCache` with the exact demo questions so the "ask twice" beat is deterministic.
- Add manifest SHA-256 + "last network attempt: never" to dashboard.
- **GATE 3:** full 5-beat flow runs end-to-end on the phone twice in a row without a hiccup.

### Day 4 — Demo hardening + first deck/script pass against reality
- Failure-mode handling: model-not-loaded → graceful canned fallback (already there); long generations → cap tokens; thermal → keep ≤4 T3 calls in a row (§ risk table).
- Record a backup screen-capture of the full working demo (insurance against live failure).
- Update deck + speech PDF to match exactly what runs (no aspirational beats on slides).
- **GATE 4:** backup recording exists; deck matches reality.

### Day 5 — Polish + dry run
- Projector-distance readability pass (font sizes, badge contrast).
- Two full dry runs, timed to 5 min, including the "judge picks up the phone in airplane mode" moment.
- Prep the three runtime proofs (§9 props): `dumpsys` terminal, dashboard, airplane-mode settings screen.
- **GATE 5:** timed dry run ≤5 min, twice, clean.

### Day 6 — Stretch (only if Gates 1–5 all green)
- Pick **one** from §5, in priority order: A (`:app-plus` cloud act) → C (Qwen-1.5B as real T2) → D (real MLP). Do not start two.
- **GATE 6:** stretch item works *or* is fully reverted (no half-built code in the demo build).

### Day 7 — Freeze + rehearse
- Code freeze. Final APK signed + installed on the demo phone *and* a backup phone if available.
- Rehearse narration (speech PDF) 3×. Confirm backup recording plays.
- Pack the runbook (§9) on paper.

---

## 5. Stretch (do at most one or two, only after the critical path is green)

- **5-A · `:app-plus` soft-cloud act** *(best theme payoff)* — new build flavour with INTERNET + a `soft-cloud` path to QGenie reusing cabinai's `agent6_complex.py` pattern (httpx/OkHttp, OpenAI-compatible). Per-query consent modal + attestation hash badge + audit-log row. `NetworkSecurityConfig` allowlist = `your-cloud-llm.example.com` only. **Acceptance:** one long-doc summary round-trips with consent modal + audit entry; default `:app` still shows `0 B`.
- **5-C · Real T2 (Qwen 2.5-1.5B INT4)** — second model so the demo shows a genuine T2→T3 split, not just "short query" heuristic. Adds a real "small model classifies, big model answers" beat.
- **5-D · Real 12-64-101 MLP** — BGE-small ONNX embedder + hand-written MLP + online SGD, replacing the cache. Unlocks the "MLP weight-diff" visual honestly. Multi-day; lowest priority for a 1-week window.
- **5-E · Voice in/out** — Whisper-base STT + Kokoro TTS. High demo wow, high integration cost. Roadmap unless wildly ahead.

## 6. Explicitly NOT building this week (the cut list)

So we never half-build these: **sqlite-vec RAG, Health Connect / Calendar / Contacts ingestion, photo Q&A / VLM, OCR, the real Dream-Cycle WorkManager + MobileFineTuner LoRA hot-swap, federated LoRA over BLE, X Elite laptop build, llama.cpp CPU fallback.** All appear in the deck **as roadmap**, shown via the architecture slide and (for Dream Cycle) an honest "Phase-2 goal" label + a dev-panel mock log. None are in the live demo path.

---

## 7. Honesty Ledger (what we claim vs what is literally true on stage)

Judges include engineers. One overstated claim caught live costs more than three honest "that's our Phase 2." Every row below is how we phrase it.

| Claim | Literal truth on demo day | How we say it |
|---|---|---|
| "No INTERNET — kernel-enforced" | **Fully true.** Provable by `dumpsys` + `TrafficStats`. | Say it flat out. Invite the judge to verify. |
| "Runs a real LLM on the NPU" | True **iff** Gate 2 passes. | If Gate 2 fails, say "running on QDC hardware here in this recording; the on-device build is the same code path." Never imply live if it's recorded. |
| "Learns you — ask twice, instant" | The **cache** is real; latency drop is real. The **MLP weight-diff** is not backed unless 5-D lands. | "The router learned this answer and now serves it on-device in 8 ms." Drop weight-diff visual unless 5-D done. |
| "Dream Cycle fine-tunes overnight" | **Not live.** MobileFineTuner is a C++/ADB binary on Pixel CPU (~4.9 min/step Qwen2.5-0.5B); Genie hot-swap is our Phase-2 design. | "Here's the design and the published per-step numbers from MobiSys '26 — wiring it into our WorkManager hot-swap is our next sprint." |
| "Edge + Cloud, same .bin two backends" | True as architecture; live cloud only if 5-A lands. | If 5-A cut: "the opt-in cloud APK is built on this same router — here's the design." |
| "~4.9 min/step, 68 steps overnight" | Real, but **Pixel 8 Pro CPU**, not Snapdragon NPU. | Always cite "MobileFineTuner §6.2.3, Pixel 8 Pro" on the slide and out loud. |

---

## 8. Setup YOU need to do (at your end)

Ordered; items 1–4 are the critical path, do them Day 1.

| # | Task | Time | Command / Notes |
|---|---|---|---|
| 1 | Confirm phone is ADB-debuggable | 5 min | Enable Developer Options → USB debugging. `adb devices` lists it. |
| 2 | Confirm Android Studio builds the repo | 10 min | Open `myai/android/` in Android Studio → Gradle sync → Build `:app` debug. JDK 17 must be on PATH (Studio bundles one). |
| 3 | Confirm AI Hub token works | 5 min | `cabinai/.venv312/Scripts/python.exe -m qai_hub configure` (re-use cabinai's token). |
| 4 | **Export the model** (run unattended, ~1–2 h) | 5 min to start | `pip install "qai-hub-models[llama-v3-2-3b-instruct]"` then the `...llama_v3_2_3b_instruct.export --device "Snapdragon 8 Elite QRD" --output-dir genie_bundle --skip-profiling --skip-inferencing` command. Save output to `myai/models/`. |
| 5 | Confirm QAIRT/QNN SDK version matches AI Hub's | 15 min | Check the AI Hub compile-job page for the QAIRT version; mismatch causes load failures. (Our `.so` files came from `sparq-hackathon-2026` — verify same family.) |
| 6 | (Stretch 5-A only) Confirm QGenie API key | 2 min | `QGENIE_API_KEY` from cabinai `.env`. Only needed if we build `:app-plus`. |
| 7 | Decide: do you want me to scaffold a fresh boilerplate folder, or extend `myai/android/` in place? | discussion | The repo already has a working project — I recommend **extending in place**. If you'd rather start clean, create the folder in Android Studio and I'll port the modules in. |

> **Bottom line for you Day 1:** items 1–4. The single most important thing is **kicking off the model export early** — it's the long pole and the highest-risk unknown.

---

## 9. Demo Run-of-Show (5 min, matches what actually runs)

| Time | Beat | What the judge sees |
|---|---|---|
| 0:00 | **Airplane mode** | You show Settings → Network all off. Judge can hold the phone. Open MyAI. |
| 0:20 | **Privacy proof** | Dashboard: `INTERNET: ❌ NOT DECLARED`, `Tx 0 B / Rx 0 B`, manifest hash. Optional: laptop terminal runs `dumpsys … | grep INTERNET` → nothing. |
| 1:00 | **Real LLM, on the NPU** | Type a general question → streamed answer, **T3** badge, latency shown, still `0 B`. "That ran on the Hexagon NPU. Nothing left the phone." |
| 2:00 | **Ask twice → instant** | Ask "what's my usual coffee order?" → T3 reply. Tap 👍. Ask again → **T1**, single-digit ms. Badge flips green. "It learned. Now it's local and instant." |
| 3:00 | **Tier routing** | Fire 3 quick chips of different complexity → badges light T0/T1/T3 with latencies. "Cheapest tier that can answer wins." |
| 3:45 | **Roadmap (honest)** | One slide / dev-panel: Dream Cycle design + MobiSys '26 numbers (cited as Pixel CPU) + the `:app-plus` cloud architecture. "Same router, opt-in cloud, by consent only." |
| 4:30 | **Close** | Back to dashboard: still `0 B sent`. "Privacy the OS enforces. Personal AI that runs itself. The cloud is a tap you choose — never a default." |

**Props checklist:** demo phone (charged, airplane mode, app installed) · backup phone or recording · laptop with ADB for `dumpsys` · projector mirroring · printed narration (speech PDF) · this run-of-show on paper.

---

## 10. Risks & Mitigations

| Risk | Likelihood | Mitigation |
|---|---|---|
| **Genie won't load on this phone's meta-build** (documented ChatApp limitation on some consumer Android 14/early-15) | Medium-High | Decide at Gate 2. Try ctx-len 2048 + `genie-sdk-release.aar`. Worst case: canned + recorded-on-QDC clip; lead on privacy/routing. |
| AI Hub export fails (proxy/token) | Medium | cabinai SSL-bypass pattern; community pre-exported bundles; ChatApp downloadable binaries. |
| Model `.bin` too big / OOM on phone | Low-Med | Llama 3.2 3B INT4 ≈ 1.5–2 GB, fits 8 Elite (12–16 GB). If tight, use Qwen-1.5B as the single model. |
| Thermal throttle mid-demo | Low | Keep ≤4 consecutive T3 calls; phone cool at start; show throttle telemetry as a feature if it happens. |
| Live demo failure on stage | Medium | Day-4 backup recording. Practiced "let me show the recording" pivot. |
| Judge: "is no-INTERNET really enforced?" | Expected | This is a *strength* — `dumpsys` live, explain the `inet` GID mechanism. Best question we can get. |
| Overclaiming caught live | Medium | The Honesty Ledger (§7). Rehearse the honest phrasings. |

---

## 11. Open Questions (surface before they block)

1. **Model choice for T3:** Llama 3.2 3B (best-supported, recommended) vs Phi-3.5-mini vs Qwen-3B? I recommend Llama 3.2 3B — least likely to fight us. Confirm or override.
2. **Boilerplate:** extend `myai/android/` in place (recommended) or scaffold fresh? (§8 item 7.)
3. **`:app-plus`:** worth the Day-6 stretch, or keep cloud purely as a roadmap slide? My default: build it only if Gate 5 is green by end of Day 5.
4. **Backup phone:** is a second Snapdragon device available as demo insurance?

---

*Citations consolidated in [CODEBASE_STATE.md](CODEBASE_STATE.md) §11.*

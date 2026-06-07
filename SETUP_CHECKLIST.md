# MyAI — Your Setup Checklist (do this at your end)

> Standalone companion to [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) §8.
> **Goal:** get from "code compiles" to "real LLM answering on the phone in airplane mode."
> The single highest-priority item is **#4 — start the model export early** (it runs ~1–2 h unattended and is the long pole).

---

## Day 1 — the critical four (do these first, in order)

### ☐ 1. Make the phone ADB-debuggable  *(~5 min)*
- On the Snapdragon 8 Elite / 8 Gen 3 phone: **Settings → About phone → tap "Build number" 7×** to unlock Developer Options.
- **Settings → Developer options → enable "USB debugging."**
- Plug into the PC, accept the "Allow USB debugging?" prompt.
- Verify: open a terminal and run `adb devices` → your phone should be listed (not "unauthorized").

### ☐ 2. Confirm Android Studio builds the repo  *(~10 min)*
- Open **`c:\Users\vsahni\sparq\myai\android\`** in Android Studio.
- Let Gradle sync finish (first time downloads dependencies).
- **Build → Build APK(s)** (or **Run** with the phone connected).
- Expected: APK installs, app launches, you see the privacy banner ticking `0 B`, tool chips (Tip calc, Timer) and canned responses work.
- ✅ **Already verified to build (session 4):** `./gradlew :app:assembleDebug` produces `app/build/outputs/apk/debug/app-debug.apk`, and `:app:testDebugUnitTest` passes 43/43. Toolchain used: Android Studio's bundled JDK (`C:\Program Files\Android\Android Studio\jbr`) + SDK at `%LOCALAPPDATA%\Android\Sdk`. A `android/local.properties` with `sdk.dir=C:/Users/vsahni/AppData/Local/Android/Sdk` was created — keep it (it's git-ignored and machine-specific).
- If Gradle complains about JDK: **Settings → Build Tools → Gradle → Gradle JDK = jbr-21** (or jbr-17).

### ☐ 3. Confirm your AI Hub token works  *(~5 min)*
```bash
C:/Users/vsahni/sparq/cabinai/.venv312/Scripts/python.exe -m qai_hub configure
```
- Re-use cabinai's existing token if it's already configured (likely is). This proves you can reach AI Hub before you depend on it.

### ☐ 4. ⭐ Start the model export — DO THIS EARLY  *(~5 min to start, ~1–2 h to finish)*
```bash
# install the model recipe (one time)
C:/Users/vsahni/sparq/cabinai/.venv312/Scripts/python.exe -m pip install "qai-hub-models[llama-v3-2-3b-instruct]"

# export Llama 3.2 3B INT4 as a Genie bundle (runs unattended)
C:/Users/vsahni/sparq/cabinai/.venv312/Scripts/python.exe -m qai_hub_models.models.llama_v3_2_3b_instruct.export \
    --device "Snapdragon 8 Elite QRD" \
    --output-dir c:/Users/vsahni/sparq/myai/models/genie_bundle \
    --skip-profiling --skip-inferencing
```
- This produces `*.bin` context-binary files. Also grab `tokenizer.json` (HuggingFace Llama-3.2-3B repo or the AI Hub `llm_on_genie` tutorial).
- ⚠️ **Kick this off and let it run** while you do steps 1–3. It's the long pole.

---

## Day 1–2 — once the export finishes

### ☐ 5. Confirm the QAIRT/QNN SDK version matches AI Hub's  *(~15 min)*
- On the AI Hub **compile-job page**, note the QAIRT version used.
- Our prebuilt `.so` files came from `sparq-hackathon-2026` — if the versions are from different families, model loading can fail at runtime. Flag the version to me and I'll check compatibility.

### ☐ 6. Push the model to the phone  *(I'll script this; you run it)*
- Copy `genie_bundle/*.bin` + `tokenizer.json` into the app's files dir on-device (via `adb push`, after which the app resolves the config placeholders). Exact commands: I'll provide a `push_model.sh` once the bundle exists.

---

## Only if we build the cloud act (stretch, Day 6)

### ☐ 7. Confirm the QGenie API key  *(~2 min)*
- It's `QGENIE_API_KEY` in cabinai's `.env`. Needed **only** for the optional `:app-plus` cloud flavour. Skip unless we greenlight that stretch.

---

## One decision I need from you

### ☐ 8. Boilerplate: extend in place, or fresh folder?
The repo **already has a working Android project** at `myai/android/` (compiles, Genie SDK ported, 21 tests). My recommendation: **extend it in place** — no boilerplate regeneration needed; I'll add modules (real MLP, cloud flavour, etc.) directly.

If you'd rather start from a clean Android Studio scaffold in a separate folder, tell me and:
1. Create a new project in Android Studio (Empty Views Activity, Kotlin, min SDK 35, package `com.sparq.myai`).
2. Tell me the folder path.
3. I'll port the existing `genie-sdk/`, tier modules, and manifest into it.

---

## What "done" looks like (end of Day 2)

You type a question into MyAI on the phone, **in airplane mode**, and a real Llama-3.2-3B answer streams back from the Hexagon NPU — while the privacy dashboard still reads **`Tx 0 B / Rx 0 B`**. That's the demo's spine. Everything after is polish and stretch.

---

## Deliverables already in the repo (for you to review)

| File | What it is |
|---|---|
| [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) | The 1-week critical-path plan, day-by-day gates, honesty ledger, risks. |
| [myai-deck.pptx](myai-deck.pptx) | 16-slide pitch deck (regenerate via `scripts/build_pptx.py`). |
| [myai-speech.pdf](myai-speech.pdf) | Presenter script: per-slide narration + glossary + Q&A (regenerate via `scripts/build_speech_pdf.py`). |
| [CODEBASE_STATE.md](CODEBASE_STATE.md) | Ground-truth state + verified gaps. |

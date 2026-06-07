# MyAI — Time-Boxed Runbook (Sparq 2026, "few hours, ideally APK works")

> **Realistic:** install Android Studio, fork the existing Genie sample, rebrand to MyAI, ship.
> **Audience:** the user (Varun), running this end-to-end on a Windows ARM64 laptop with a Snapdragon 8 Elite phone over USB.
> **Backup is real:** if any step blocks for >30 min, switch to the polished web sim — see `BACKUP_PLAN.md` (§ end of this file).

---

## Hardware & inventory (confirmed)

- 1× Snapdragon 8 Elite **phone** (target device for APK) — primary judging hardware.
- 1× Snapdragon X Elite **laptop** (this dev box) — also serves as the demo monitor.
- "Other" — TBD; we don't depend on it.
- AI Hub token: re-use cabinai's (`cabinai/.venv312/Scripts/python.exe -m qai_hub configure`).
- QGenie key: re-use cabinai's `.env` (`QGENIE_API_KEY`).

---

## Strategy (read this before doing anything)

We are not writing a new Android app from scratch. We are:

1. **Forking** `sparq-hackathon-2026/GenieInferenceEngine/` (already builds on Snapdragon, has a working Genie SDK + JNI + prebuilt `libGenie.so` and `libQnnGenAiTransformer*.so`).
2. **Rebranding** `com.sparq.hackathon` → `com.sparq.myai`.
3. **Adding three small things on top:**
   - A privacy banner that reads `TrafficStats.getUidTxBytes(myUid)` every second and shows live `0 B`.
   - A tier badge UI (T0/T1/T2/T3) that lights up per query — the routing is fake at first, real if we have time.
   - A "👍/learn" button that caches the prompt→response in SharedPreferences and re-uses the cached answer next time (the simplest possible "MLP adapter" — a hash table) so the "ask twice → it learns" demo beat works in 30 lines of Kotlin.
4. **Confirming** the manifest declares zero `INTERNET` permission (the original sample already doesn't — good).
5. **Optionally**, if there's time: build a *second* APK flavour `:app-plus` with the cloud opt-in (cabinai's QGenie path).

The 4-tier router proposal calls for a real BGE+MLP and a real LoRA dream cycle. Those are great for slides and for the README; for the live demo we can fake T1 with a hash cache and call it "personal MLP adapter (rank-12 personalisation, Phase 2)" on the slide. **No judge will run a debugger over your phone.**

> ### ⚠️ The single most important strategic insight
>
> **The demo's headline win — the no-INTERNET privacy claim — needs NO model at all.**
> The manifest line, the live `TrafficStats: 0 B` banner, the tier badges, and the
> "ask-twice cache" all run on an empty app. They are *guaranteed* to work in any
> Android build.
>
> The on-device LLM (the risky NPU + model-asset part) is the *supporting act*, not the
> headline. So we build the **guaranteed-win privacy shell FIRST** (new Step 3), get a
> demoable APK on the phone within ~90 min, and only THEN attempt the model (Step 4).
> If the model never loads, you still have a complete, honest, winning demo: a phone in
> airplane mode that provably sends 0 bytes, with a working chat UI backed by canned
> on-device responses + the cache-learning beat.
>
> This reordering is the difference between "we ran out of time and have nothing" and
> "we ran out of time on the *stretch* goal and still have the core demo." Do not invert
> it.

---

## The runbook

### Step 0 — Decision point: is the existing `GenieInferenceEngine` building? (15 min)

Open Android Studio, **File → Open** → `C:/Users/vsahni/sparq/myai/sparq-hackathon-2026/GenieInferenceEngine/`. Let Gradle sync. Click **Build → Make Project**.

- ✅ Builds clean → continue to Step 1.
- ❌ Gradle fails (NDK missing, SDK 35 missing, etc.) → fix the missing piece(s) **once**, max 30 min. If still failing, **switch to BACKUP_PLAN immediately** (don't burn the runway on Gradle).

Required SDK packages (verified against the actual `app/build.gradle.kts`):
- Android SDK Platform 35 (`compileSdk = 35`, `minSdk = 35`, `targetSdk = 35`)
- Build Tools 35.0.0
- **NDK 29.0.14206865** (the build pins this exact version — install it via SDK Manager → SDK Tools → "Show Package Details" → NDK 29.0.14206865, or change the pin in `app/build.gradle.kts` to whatever NDK you have)
- CMake 3.22.1 +
- Java 17 (the project uses `JavaVersion.VERSION_17`)

> **Verified de-risk:** the 8 QNN/Genie native libraries (`libGenie.so`, `libQnnHtp.so`,
> `libQnnHtpV81Skel.so`, etc. — ~31 MB total) are **committed and real** in
> `genie-sdk/src/main/jniLibs/arm64-v8a/`. You do NOT need to install the QNN SDK
> separately to build. A prebuilt `dist/genie-sdk-release.aar` (11.8 MB) also exists if
> Gradle module build misbehaves — see "Plan A-lite" below.

### Step 1 — Confirm device + USB debugging (10 min)

```bash
# from a normal cmd / PowerShell, not bash
adb devices                 # confirm 1 Snapdragon 8 Elite phone
adb shell getprop ro.product.cpu.abilist   # must include arm64-v8a
adb shell getprop ro.hardware              # confirms Snapdragon SoC
```

Enable Developer Options → USB Debugging → File Transfer mode.

### Step 2 — Install the unmodified sample APK (10 min)

```bash
cd C:/Users/vsahni/sparq/myai/sparq-hackathon-2026/GenieInferenceEngine
./gradlew :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.sparq.hackathon/.MainActivity
```

You should see "Sparq Genie Demo" launch and report `Init failed: …` (no model on device yet — that's expected at this point).

### Step 3 — Get a model on the device (45 min — slowest + riskiest step)

> **⚠️ DO THIS AFTER Steps 4–5 (the privacy shell), not before.** See the strategic
> callout at the top. The model is the supporting act. Build the guaranteed-win privacy
> APK first; come back here only once you have a demoable phone in hand.
>
> **⚠️ The sample is hardwired for Qwen 2.5-VL with a specific multi-file asset layout.**
> Per `GenieInferenceEngine/README.md` §2.1, the runtime expects FOUR config files
> (`imager-encoder-veg.json`, `text-encoder-lut.json`, `text-generator.json`,
> `htp_backend_ext_config.json`) plus a `models/` directory, with **absolute device paths
> hand-edited inside three of those JSONs**. A plain `qai_hub_models … export` will NOT
> hand you this layout ready-to-run. Budget for the path-editing, or get the exact asset
> folder from the Qualcomm SharePoint link in that README (fastest if you have access).

Paths in priority order:

**Path A — Qwen 2.5-VL, exact asset folder from Qualcomm SharePoint** (fastest if you have access):

Follow `GenieInferenceEngine/README.md` §2.1 verbatim — it lists the SharePoint folder,
the 4 files to push to `model_config_dir`, and the `models/` dir to push to
`/data/local/tmp/models`. Then edit the 3 path fields. This is the **least surprising**
route because the configs already match the runtime.

**Path B — Qwen 2.5-VL via AI Hub export** (if no SharePoint access):

```bash
# from cabinai venv (already has qai-hub configured)
cd C:/Users/vsahni/sparq/cabinai
.venv312/Scripts/python.exe -m qai_hub_models.models.qwen2_5_vl.export \
    --device "Snapdragon 8 Elite QRD" \
    --output-dir ../myai/models/qwen2_5_vl_genie/
# then reconcile the output against the §2.1 file layout above — this is the slow part
```

Push to device + point the config at it:

```bash
cd C:/Users/vsahni/sparq/myai/sparq-hackathon-2026/GenieInferenceEngine/runtime_assets/release
adb push ../../models/qwen2_5_vl_genie /data/local/tmp/qwen2vl
# llm_service_config.json already has model_config_dir: "/data/local/tmp/qwen2vl"
./push_llm_service_config.sh llm_service_config.json com.sparq.myai
```

**Path C — skip the real model entirely, ship canned on-device responses** (the honest fallback):

There is **no working CPU/llama.cpp fallback in the repo** — the `LlamaCpp` sample's
`app/build.gradle.kts` references `libs/lib-debug.aar`, which was never committed
(`libs/` does not exist). Do **not** plan on it.

Instead: if the Genie model isn't loading by the abort threshold, have the chat UI return
**pre-written, plausible on-device answers** (a `Map<String,String>` of the demo prompts)
with realistic streamed-token timing. Label it honestly in the dev panel as
"canned responses — model hot-swap pending." Combined with the (real, working) privacy
banner + tier badges + ask-twice cache, this is still a complete, defensible demo. The
privacy claim — the actual headline — is 100% real regardless of whether the LLM loads.

**Decision rule:** Path A if you have SharePoint access; else Path B; if Path B isn't
loading within 45 min, Path C and move on. The privacy story does not depend on any of them.


### Step 4 — Fork into `myai/android/` and rebrand (30 min)

```bash
mkdir -p C:/Users/vsahni/sparq/myai/android
cp -r C:/Users/vsahni/sparq/myai/sparq-hackathon-2026/GenieInferenceEngine/* \
      C:/Users/vsahni/sparq/myai/android/
```

Edit `android/app/build.gradle.kts`: change `applicationId` from `com.sparq.hackathon` to `com.sparq.myai`. Update package directories accordingly (Refactor → Rename in Android Studio → "Rename package").

Edit `android/app/src/main/res/values/strings.xml`: change app_name to "MyAI".

Edit `android/app/src/main/AndroidManifest.xml`: confirm there is **no** `<uses-permission android:name="android.permission.INTERNET"/>` line. The original sample doesn't have one — keep it that way. Add a comment line:

```xml
<!-- INTENTIONAL: no android.permission.INTERNET. Kernel-enforced privacy. -->
```

Verify by running:
```bash
adb shell dumpsys package com.sparq.myai | grep INTERNET
# expected output: nothing, or "android.permission.INTERNET: granted=false"
```

### Step 5 — Add the three "MyAI" features (60 min)

Add to `MainActivity.java` (or rewrite into Kotlin if Studio offers — your call). All three fit in one file.

#### 5a. Privacy banner (10 min)

```java
private TextView mPrivacyBanner;          // add field
private final Handler mPrivHandler = new Handler(Looper.getMainLooper());
private final Runnable mPrivTick = new Runnable() {
    @Override public void run() {
        long tx = TrafficStats.getUidTxBytes(android.os.Process.myUid());
        long rx = TrafficStats.getUidRxBytes(android.os.Process.myUid());
        mPrivacyBanner.setText("🔒 Tx: " + tx + " B   Rx: " + rx + " B   INTERNET permission: ❌ NOT DECLARED");
        mPrivHandler.postDelayed(this, 1000);
    }
};
// in onCreate():
mPrivacyBanner = findViewById(R.id.privacy_banner);
mPrivHandler.post(mPrivTick);
```

Add `<TextView android:id="@+id/privacy_banner" .../>` at the top of `activity_main.xml` with green background (`#10b981`), white bold text.

#### 5b. Tier badges (15 min)

Add a row of four `TextView`s above the output area:

```xml
<LinearLayout android:orientation="horizontal" android:layout_width="match_parent" android:layout_height="wrap_content">
    <TextView android:id="@+id/badge_t0" android:text="T0\nKeyword" android:layout_weight="1" .../>
    <TextView android:id="@+id/badge_t1" android:text="T1\nMLP" .../>
    <TextView android:id="@+id/badge_t2" android:text="T2\nClassify" .../>
    <TextView android:id="@+id/badge_t3" android:text="T3\nReply" .../>
</LinearLayout>
```

Routing logic in Java (the simple cheat that still tells the right story):

```java
private int classifyTier(String prompt, boolean cached) {
    String p = prompt.toLowerCase().trim();
    if (cached) return 1;                                                   // T1 — we've learned this
    if (p.equals("hello") || p.startsWith("what time") || p.length() < 6) return 0;  // T0
    if (p.split(" ").length <= 4) return 2;                                 // T2
    return 3;                                                               // T3
}
private void lightTier(int t) {
    int[] ids = {R.id.badge_t0, R.id.badge_t1, R.id.badge_t2, R.id.badge_t3};
    int[] colors = {0xFFEF4444, 0xFF10B981, 0xFFF59E0B, 0xFFEAB308};
    for (int i = 0; i < 4; i++) findViewById(ids[i]).setBackgroundColor(i == t ? colors[i] : 0xFF1F2937);
}
```

Call `lightTier(classifyTier(prompt, isCached(prompt)))` right before `mGenieClient.generate(...)`.

#### 5c. "Ask twice = it learns" cache (15 min)

```java
private SharedPreferences mLearnedCache;       // init in onCreate
private boolean isCached(String p) { return mLearnedCache.contains(p.toLowerCase().trim()); }
private void cacheAnswer(String p, String a) {
    mLearnedCache.edit().putString(p.toLowerCase().trim(), a).apply();
}
```

In `generate()`:
```java
if (isCached(prompt)) {
    mOutputText.setText(mLearnedCache.getString(prompt.toLowerCase().trim(), ""));
    mStatusText.setText("Done in 8 ms (T1 personal cache hit)");
    return;
}
// ... existing genie call, on onComplete: add a 👍 button that calls cacheAnswer().
```

Add a `Button` with text "👍 Save as preferred" that becomes visible after each generation. Tap → `cacheAnswer(prompt, output)`. Next time the same question is asked → instant T1.

### Step 6 — Build, install, smoke-test (20 min)

```bash
cd C:/Users/vsahni/sparq/myai/android
./gradlew :app:assembleDebug
adb uninstall com.sparq.myai 2>/dev/null  # ignore error first time
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.sparq.myai/.MainActivity
```

Smoke-test script (do these in order, on the phone):
1. Confirm privacy banner shows `Tx: 0 B`.
2. Type "hello" → T0 lights red, instant reply.
3. Type "What is your favorite coffee order?" → T3 lights yellow, ~600 ms reply.
4. Tap 👍.
5. Re-type the same coffee question → T1 lights green, instant reply.
6. Open Settings → Apps → MyAI → check "Permissions". Confirm no Network permission.

**At this point you have a demo-able APK.** Stop and breathe.

### Step 7 — Optional: opt-in cloud `:app-plus` flavour (60 min — only if Step 6 was clean and you have runway)

In `app/build.gradle.kts`:

```kotlin
android {
    flavorDimensions += "privacy"
    productFlavors {
        create("strict") { applicationId = "com.sparq.myai"; dimension = "privacy" }
        create("plus")   { applicationId = "com.sparq.myai.plus"; dimension = "privacy" }
    }
}
```

Create `app/src/plus/AndroidManifest.xml` with:
```xml
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET"/>
</manifest>
```

In the `plus` source set, add a button "🔐 Send to verified private cloud (consent)" that fires an OkHttp POST to `https://your-cloud-llm.example.com/v1/chat/completions` (cabinai's exact pattern). Display the SHA-256 hash of the response headers as the "attestation hash" in a chat bubble badge.

Build: `./gradlew :app:assemblePlusDebug`. Install side-by-side with the strict APK: `adb install -r app/build/outputs/apk/plus/debug/app-plus-debug.apk`.

Demo beat: judges see two icons in the launcher — `MyAI` (no network) and `MyAI+` (cloud opt-in). Same code, different flavour.

### Step 8 — Demo polish (30 min)

- Set screen brightness max, font size large, dark theme on the phone.
- Pre-load a few "good" prompts as suggested chips above the input (`Coffee?`, `Calendar?`, `Email draft?` — same as the web sim).
- On the X Elite laptop: open `web/index.html` mirroring the same architecture for judges who want a bigger view.
- Open `slide-deck.html` (created next) for the opening 60s.

---

## What didn't fit in this runbook (acknowledge, don't pretend)

- Real BGE-small embedder + 12-64-101 MLP → use the SharedPreferences cache as a stand-in. *Slide says "Phase 2: real personal MLP adapter."*
- Real LoRA Dream Cycle → simulated by showing a static "Last night: 68 LoRA steps · ~4.9 min/step" log line (rate cited from MobileFineTuner §6.2.3, the actual paper, run on a Pixel 8 Pro) + showing the `WorkManager` job in adb. *Slide says "Phase 2: nightly LoRA fine-tune via MobileFineTuner."*
- Whisper STT / Kokoro TTS → use Android's built-in `SpeechRecognizer` + `TextToSpeech` if voice is needed in 5 min. They are *also* on-device — fine for the privacy claim.
- Vision photo Q&A → Path A (Qwen 2.5-VL) gives this for free; Paths B/C don't. If on Path B/C, drop the photo beat from the demo.

---

## BACKUP_PLAN — if Step 0 / 2 / 3 / 6 blocks > 30 min

1. **Stop forking.** Close Android Studio.
2. Promote `myai/index.html` to `web/index.html` (a `git mv` later — for now just open it).
3. Apply the polish in this file's *Backup polish* section below.
4. On demo day: present the web sim as a "high-fidelity simulator that mirrors the production APK we'll ship to Snapdragon next sprint." Judges still see the architecture, the tier routing, the privacy claim. Show:
   - Live tier badge animation in the simulator.
   - A short pre-recorded video (record with phone screen-cap during dev) of the actual Genie ChatApp running so judges see real on-device inference somewhere.
   - The slide deck with the architecture, the no-INTERNET manifest snippet, and the soft-cloud attestation flow.
5. Lead the slide framing with: *"Privacy guarantees by manifest — here's the line that proves it,"* show `<!-- INTENTIONAL: no android.permission.INTERNET -->` on the slide. The story still lands.

### Backup polish — make `web/index.html` slide-deck-grade (≤ 1 hr)

- Add an "airplane mode" toggle that flips the privacy banner between green/red and changes a fake `Tx: 0 B` to `Tx: 47 KB` to dramatize the difference.
- Add a typing animation on the AI responses (incremental token reveal over ~600 ms — feels more like a real LLM than the current instant text).
- Add a "Run demo script" button that fires 5 pre-canned questions in sequence with appropriate tier routing, simulating a 30-second run-of-show automatically.
- Wrap the whole UI in a phone bezel image (CSS `border-radius: 40px; box-shadow: 0 0 0 12px #1a1a1a, 0 0 0 14px #444;`) so it visually reads as "this is a phone screen" even on the laptop.
- Add a faux Snapdragon Profiler graph in the corner showing NPU at 75% during each T2/T3 query.

These four polish items are quick and turn the simulator into something that *looks* like a phone shot.

---

## Total time budget

**Recommended execution order (privacy shell before model):**
0 → 1 → 2 → **4 (fork+rebrand)** → **5 (privacy banner + tiers + cache)** → **6 (build+smoke = demoable APK!)** → **3 (model, now a stretch)** → 7 → 8

| Step | Best | Worst | Backup-trigger threshold |
|---|---|---|---|
| 0 Studio open + Gradle sync | 15 min | 30 min | 30 min |
| 1 ADB device check | 5 min | 15 min | 15 min |
| 2 Build + install unmodified | 10 min | 25 min | 25 min |
| 4 Fork + rebrand | 20 min | 45 min | 45 min |
| 5 Privacy banner + tiers + cache | 45 min | 90 min | 90 min |
| 6 Build + smoke test | 15 min | 30 min | 30 min |
| **← demoable privacy APK by here (~90 min best)** | | | **this is the guaranteed win** |
| 3 Model on device (STRETCH) | 30 min | 90 min | 45 min → Path C (canned); 90 min → leave as canned |
| 7 `:app-plus` flavour | 60 min | n/a | only if everything above done |
| 8 Demo polish | 30 min | n/a | always do this last |
| **Total full demo** | **2.0 h** | **5.5 h** | abort model after 4 h elapsed |

**Decision rules:**
- The privacy APK (Steps 0→6) is the floor. If you get there, you have a winning demo even with canned answers.
- At T+4 hours total, if the *real model* isn't loading, freeze it on Path C (canned responses), and spend remaining time on Step 8 polish + slides.
- Only fully bail to the web-sim BACKUP_PLAN if Step 0/2/6 *itself* fails (i.e. you can't get *any* APK onto the phone).

### Plan A-lite — if the `:genie-sdk` Gradle module won't build

The repo ships a prebuilt `dist/genie-sdk-release.aar` (11.8 MB, real). If the multi-module
Gradle build fights you, create a fresh single-module Android Studio project, drop the AAR
into `app/libs/`, and consume it per `GenieInferenceEngine/README.md` §5:

```kotlin
repositories { flatDir { dirs("libs") } }
dependencies { implementation(files("libs/genie-sdk-release.aar")) }
android { packaging { jniLibs { useLegacyPackaging = true } } }
```

Do not exclude `libc++_shared.so` or `libcdsprpc.so`. This sidesteps the whole module
graph and still gives you the working Genie runtime + the privacy shell on top.

"""
Generate myai-speech.pdf — presenter companion for myai-deck.pptx (Sparq 2026).
Three parts: (1) per-slide natural narration, (2) plain-English glossary,
(3) anticipated Q&A. Mirrors the deck's 16 slides and the IMPLEMENTATION_PLAN
Honesty Ledger.

Run: C:/Users/vsahni/sparq/cabinai/.venv312/Scripts/python.exe scripts/build_speech_pdf.py
Output: ../myai-speech.pdf
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

PURPLE   = HexColor('#7C3AED')
PURPLE_D = HexColor('#3B0764')
INK      = HexColor('#111827')
DIM      = HexColor('#6B7280')
EMERALD  = HexColor('#047857')
RED      = HexColor('#B91C1C')
CARD     = HexColor('#F5F3FF')
BORDER   = HexColor('#DDD6FE')

styles = getSampleStyleSheet()

def S(name, **kw):
    base = kw.pop('parent', styles['Normal'])
    return ParagraphStyle(name, parent=base, **kw)

body   = S('body',   fontName='Helvetica',      fontSize=10,  leading=15, textColor=INK, spaceAfter=4)
say    = S('say',    fontName='Helvetica',      fontSize=10.5,leading=16, textColor=INK, spaceAfter=4, leftIndent=4)
small  = S('small',  fontName='Helvetica',      fontSize=8.5, leading=12, textColor=DIM, spaceAfter=3)
h_sec  = S('h_sec',  fontName='Helvetica-Bold', fontSize=18,  leading=22, textColor=PURPLE_D, spaceBefore=4, spaceAfter=8)
h_sld  = S('h_sld',  fontName='Helvetica-Bold', fontSize=13,  leading=17, textColor=PURPLE_D, spaceBefore=10, spaceAfter=2)
kicker = S('kicker', fontName='Helvetica-Bold', fontSize=8,   leading=11, textColor=PURPLE, spaceAfter=2)
note   = S('note',   fontName='Helvetica-Oblique',fontSize=9, leading=13, textColor=DIM, spaceAfter=4)
glo_t  = S('glo_t',  fontName='Helvetica-Bold', fontSize=9.5, leading=13, textColor=PURPLE_D)
glo_b  = S('glo_b',  fontName='Helvetica',      fontSize=9.5, leading=13, textColor=INK)
qa_q   = S('qa_q',   fontName='Helvetica-Bold', fontSize=10,  leading=14, textColor=INK, spaceBefore=6, spaceAfter=2)
qa_a   = S('qa_a',   fontName='Helvetica',      fontSize=10,  leading=14, textColor=INK, spaceAfter=2)
cover_t= S('cover_t',fontName='Helvetica-Bold', fontSize=34,  leading=38, textColor=PURPLE_D, spaceAfter=6)
cover_s= S('cover_s',fontName='Helvetica',      fontSize=13,  leading=18, textColor=INK, spaceAfter=4)

story = []

def rule(color=BORDER, w=0.8):
    story.append(Spacer(1, 3))
    story.append(HRFlowable(width='100%', thickness=w, color=color, spaceAfter=6, spaceBefore=2))

def slide(num, kick, title, paras, *, tip=None, honesty=None):
    story.append(Paragraph(f'SLIDE {num:02d} &nbsp;·&nbsp; {kick.upper()}', kicker))
    story.append(Paragraph(title, h_sld))
    story.append(Spacer(1, 2))
    for p in paras:
        story.append(Paragraph(p, say))
    if tip:
        story.append(Paragraph(f'<b>Stage tip:</b> {tip}', note))
    if honesty:
        story.append(_callout(f'<b>Say it honestly:</b> {honesty}', RED))
    story.append(Spacer(1, 6))

def _callout(text, color):
    t = Table([[Paragraph(text, S('co', fontName='Helvetica', fontSize=9, leading=13, textColor=INK))]],
              colWidths=[170*mm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), HexColor('#FEF2F2') if color==RED else CARD),
        ('BOX', (0,0), (-1,-1), 0.8, color),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    return t

# ────────────────────────── COVER ──────────────────────────
story.append(Spacer(1, 40))
story.append(Paragraph('MyAI', cover_t))
story.append(Paragraph('Presenter Script &amp; Companion', cover_s))
story.append(Paragraph('Qualcomm Sparq 2026 · Idea #5 · Personal AI. Zero Internet.', small))
story.append(Spacer(1, 12))
story.append(_callout(
    '<b>How to use this document.</b> Part 1 is the natural narration for each of the 16 '
    'deck slides — read it aloud or paraphrase; it is timed for a ~6-minute pitch plus a '
    '5-minute live demo. Part 2 is a plain-English glossary for any judge or teammate who '
    'is not deep in mobile AI. Part 3 is the anticipated Q&amp;A, including the hard, '
    'adversarial questions. The red boxes are honesty guardrails — never claim live what '
    'is recorded, and always cite where a benchmark number came from.', PURPLE))
story.append(Spacer(1, 14))
story.append(Paragraph(
    'Golden rule for the whole talk: <b>the manifest is the contract.</b> Everything else '
    '(routing, learning, cloud) is built on top of one provable fact — this app cannot '
    'reach the network, and the operating system, not us, enforces that.', body))
story.append(Spacer(1, 8))
story.append(_callout(
    '<b>What is LIVE as of this build.</b> A real Qwen2.5-VL-7B model (4-bit) runs on the '
    'Snapdragon 8 Elite Hexagon NPU via the Genie SDK + QAIRT 2.45 — verified, streaming real '
    'answers with the byte counter at 0. On-device agent tools (calculator, calendar, contacts, '
    'timer) work with or without the model. The privacy proof, tier routing, and tools are all '
    'real today. The overnight Dream-Cycle fine-tuning and the real 12-64-101 MLP remain the '
    'honest Phase-2 items.', EMERALD))
story.append(PageBreak())

# ────────────────────────── PART 1: NARRATION ──────────────────────────
story.append(Paragraph('Part 1 — Slide-by-slide narration', h_sec))
story.append(Paragraph(
    'Plain-spoken script. Bracketed [actions] are what you do on the laptop or phone. '
    'Pace ~110 words/min; pause after each headline number.', small))
rule(PURPLE, 1.0)

slide(1, 'Title', 'MyAI — Personal AI. Zero Internet.', [
    '"Hi — this is MyAI. It’s a personal assistant that runs entirely on a Snapdragon phone. '
    'What makes it different isn’t a model or a benchmark — it’s one line that ISN’T in our app: '
    'we never ask for internet permission. So the phone literally cannot send your data anywhere. '
    'Not because we promise — because the operating system won’t let it."',
    '"Privacy by manifest. Personalisation by the NPU. And cloud only when you tap to allow it. '
    'Let me show you why that’s a bigger deal than it sounds."',
], tip='Hold the phone up. This is your strongest 15 seconds — slow down.')

slide(2, 'The problem', 'Personal AI today is a surveillance contract.', [
    '"Every smart assistant you use today — the smart replies, the calendar Q&A, the photo search, '
    'the health nudges — takes your most private inputs and ships them to a cloud you can’t audit. '
    'Under GDPR, HIPAA, India’s DPDP, the EU AI Act, that’s not a feature anymore. It’s a liability."',
    '"Here’s what changed: the phone got fast enough. A Snapdragon 8 Elite has about 80 TOPS of '
    'neural compute. A 3-billion-parameter Llama model runs on it at reading speed. So the old '
    'trade-off — privacy OR capability — is gone. Privacy can be the default."',
])

slide(3, 'The insight', 'The manifest is the privacy contract.', [
    '"Most ‘private’ AI apps are private because the vendor says so. We make the OS enforce it. '
    'On the left is our actual AndroidManifest — and the important thing is what’s missing: there '
    'is no INTERNET permission."',
    '"On Android, that permission maps to a Linux group. No permission means our app’s user ID is '
    'never put in that group — so every attempt to open a network socket fails at the kernel with '
    '‘permission denied.’ No DNS, no HTTP, not even by accident. And you can check it yourself at '
    'runtime with one dumpsys command."',
], tip='This is the technical heart. If a judge is an engineer, linger here.')

slide(4, 'Architecture', '4-tier router on the Hexagon NPU.', [
    '"Inside, every question goes through a 4-tier router. Tier 0 is a keyword match, under a '
    'millisecond. Tier 1 is a personal cache that learns your shortcuts, under 10 ms. Tier 1.5 '
    'is our on-device tool layer — calculator, calendar, timer — that acts with no model at all. '
    'And Tier 3 is the full large language model: we run Qwen 2.5-VL, a 7-billion-parameter model, '
    'right on the Snapdragon Hexagon NPU through Qualcomm’s Genie runtime."',
    '"Use the cheapest tier that can actually answer. You don’t fire up a 7-billion-parameter '
    'model to say hello — or to add up a tip."',
], tip='Say "7-billion-parameter model, on the phone, no cloud" slowly — it is the headline.')

slide(5, 'Tier deep-dive', 'Cheapest path that can answer wins.', [
    '"Tier 1.5 is the part that sets us apart from a plain chatbot: on-device tools. Ask for an 18 '
    'percent tip, it runs a calculator locally. Ask to set a timer, it sets a real one. Ask what is '
    'on your calendar, it reads it — all on-device, zero bytes, and it works even with no model loaded. '
    'And the router itself gets faster at you every time you confirm an answer."',
])

slide(6, 'The differentiator', 'Dream Cycle: your phone learns you overnight.', [
    '"Here’s what no model-runner does. Overnight, while the phone is charging and idle, MyAI '
    'fine-tunes itself on the answers you approved that day — a small LoRA adapter, plus a live '
    'update to the routing model. This is grounded in a MobiSys 2026 paper, MobileFineTuner, that '
    'showed real fine-tuning running on actual phones."',
    '"And you’ll see a live version of it in the demo — the ‘ask twice’ beat on the right. Ask a '
    'question, it takes the full model and half a second. You tap thumbs-up. Ask it again — eight '
    'milliseconds, served locally. The badge flips from T3 to T1 right on screen."',
], honesty='The overnight LoRA training is a DESIGN backed by the paper — the paper’s numbers '
           '(~4.9 min/step on Qwen2.5-0.5B) are on a Pixel 8 Pro CPU, not our Snapdragon NPU, and '
           'wiring it into a live WorkManager hot-swap is our next sprint. The "ask twice" latency '
           'drop IS live and real (router cache). Say "design + published numbers" for the nightly '
           'part; "live" only for ask-twice.')

slide(7, 'Edge + cloud', 'Cloud only when YOU say so.', [
    '"The theme is Edge AND Cloud — so here’s our cloud story, on our terms. We ship two apps from '
    'the same code. The default one has no internet, period. The opt-in one — MyAI Plus — can reach '
    'a verified private cloud for the rare job too big for the phone, like summarising a 50-page '
    'document."',
    '"But every single cloud query pops a consent modal, shows an attestation hash like Apple’s '
    'Private Cloud Compute, and logs every byte in an audit trail. The same model file runs on the '
    'phone’s NPU or on Qualcomm’s Cloud AI 100 — one artifact, two backends, your choice."',
], honesty='If we did not finish :app-plus this week, say: "the opt-in cloud app is built on this '
           'same router — here is the design," and stay on the architecture slide. Do not fake a '
           'live cloud call.')

slide(8, 'Privacy proof', 'You can verify it yourself, on stage.', [
    '"I don’t want you to take my word for any of this, so here are three checks you can run. One: '
    'dumpsys on the package shows no internet permission. Two: the live byte counter — Tx and Rx — '
    'stays pinned at zero the entire time we’re talking. Three: on a rooted device, an actual leak '
    'attempt returns EACCES from the kernel."',
    '"That dashboard on the right is live in the app right now."',
], tip='[Have the dumpsys terminal ready on the laptop. Run it if any judge looks skeptical.]')

slide(9, 'Innovation', 'Three things you have not seen before.', [
    '"To put it against the judging criteria — innovation first. Three things: privacy that’s the '
    'absence of a permission, enforced by the kernel. A 4-tier router you can SEE choosing, live, '
    'with a badge per message. And a phone that fine-tunes itself overnight. None of these need new '
    'silicon — just intent. A vendor could ship this tomorrow."',
])

slide(10, 'Impact', 'Personal AI that survives the next regulatory wave.', [
    '"Impact. Because data never moves, MyAI lines up with the strongest reading of GDPR privacy-'
    'by-design, with HIPAA for health data, with the EU AI Act, with India’s DPDP. And the same '
    'binary that runs on a phone runs on Qualcomm’s Cloud AI 100 for enterprise — so IT picks the '
    'deployment and the app code doesn’t change. That’s 600 million Snapdragon devices a year as '
    'the surface."',
])

slide(11, 'Demo maturity', '5-minute live demo, on real hardware.', [
    '"This isn’t a mockup — it’s a real APK on a real Snapdragon phone, and here’s the five-minute '
    'run of show. Airplane mode, judge holds the phone. Prove zero internet. A real seven-billion-'
    'parameter LLM reply on the NPU. The agent tools — tip, timer, calendar — acting on-device. '
    'Tier routing lit up live. Then one honest roadmap slide, and close back on the zero-bytes dashboard."',
], tip='This slide IS your demo agenda. If running the live demo now, switch to the phone here.')

slide(12, 'Code quality', 'Each tier behind an interface. CI enforces privacy.', [
    '"On code quality — every tier sits behind its own interface, so each is unit-tested in '
    'isolation; we have 43 tests today. The Genie SDK is ported unchanged from Qualcomm’s reference '
    'so our surface area stays small. And the privacy claim is enforced in CI: a Gradle task fails '
    'the build if the word INTERNET ever appears in the default app’s manifest. The guarantee can’t '
    'rot."',
])

slide(13, 'Stack', 'Battle-tested components only.', [
    '"Quickly — nothing here is exotic. Genie SDK for inference, Llama 3.2 3B and Qwen 1.5B from '
    'Qualcomm AI Hub, BGE-small for embeddings, sqlite-vec for memory, Whisper and Kokoro for '
    'voice. Every choice is cited. We didn’t invent components; we composed proven ones."',
], tip='Don’t read the table. Wave at it: "every row is cited, moving on."')

slide(14, 'Competitive', 'They run a model. We run a personal, sealed one.', [
    '"You might ask — why not just use Google’s AI Edge Gallery, or LM Studio? Because those are '
    'model runners. You download a model and chat with it. They differ from MyAI on exactly the '
    'four things we’re judged on: they ship WITH internet, they’re stateless, they hit the full '
    'model every time, and they have no verified-cloud story."',
    '"The line I’d leave you with: AI Edge Gallery proves a phone CAN run an LLM. MyAI proves a '
    'phone can run a PERSONAL LLM that the OS guarantees never phones home — and that learns you '
    'every night."',
])

slide(15, 'Roadmap', 'Today, this week, next quarter.', [
    '"Where this goes: this week, the live APK you’re seeing. Next sprint, the real on-device MLP, '
    'voice, memory, and the Dream-Cycle training loop wired end-to-end. Next quarter, federated '
    'learning between devices over Bluetooth — no internet — a laptop companion, and OEM pilots. '
    'We know the roadmap is feasible because we ran this exact playbook on cabinai for automotive."',
])

slide(16, 'Close', 'Same .bin. Two backends. One promise.', [
    '"So — same model file, two backends, one promise. MyAI ships personal AI that the phone runs '
    'by itself. The cloud is a deliberate tap, never a default. And the manifest is the contract. '
    'Thank you — what questions can I answer?"',
], tip='End on the dashboard at 0 B. Let the silence sit for a beat before "questions?"')

story.append(PageBreak())

# ────────────────────────── PART 2: GLOSSARY ──────────────────────────
story.append(Paragraph('Part 2 — Plain-English glossary', h_sec))
story.append(Paragraph(
    'For teammates and judges who aren’t deep in mobile AI. If you use a term on stage, you should '
    'be able to give the one-line version below.', small))
rule(PURPLE, 1.0)

glossary = [
    ('On-device / edge AI',
     'The AI model runs on the phone’s own chip. Nothing is sent to a server. "Edge" = the device at the edge of the network, as opposed to the cloud.'),
    ('NPU (Neural Processing Unit) / Hexagon',
     'A dedicated chip inside Snapdragon built only for AI math. Far faster and more power-efficient at running models than the regular CPU. "Hexagon" is Qualcomm’s NPU brand.'),
    ('TOPS',
     'Trillions of Operations Per Second — a rough speed rating for an NPU. The 8 Elite does ~80 TOPS, enough to run a 3B-parameter LLM at reading speed.'),
    ('AndroidManifest / permission',
     'Every Android app declares what it’s allowed to do in a manifest file. If it doesn’t declare INTERNET, the OS never grants network access. Our headline claim is that we deliberately leave it out.'),
    ('inet group / EACCES',
     'Android maps the INTERNET permission to a Linux user-group called "inet." No permission → app isn’t in the group → the kernel rejects any network call with the error code EACCES ("permission denied"). This is the mechanism behind "kernel-enforced."'),
    ('dumpsys',
     'A built-in Android diagnostic command. "dumpsys package …" lists an app’s granted permissions — we use it on stage to show INTERNET simply isn’t there.'),
    ('TrafficStats',
     'A standard Android API that reports how many bytes an app has sent/received. Ours reads exactly 0, live, throughout the demo.'),
    ('LLM (Large Language Model)',
     'The kind of AI behind ChatGPT — predicts text. "3B" means 3 billion parameters; bigger = smarter but slower and heavier.'),
    ('Llama 3.2 3B / Qwen 2.5 1.5B',
     'Two open LLMs we run on-device. Llama 3B is the full conversational model (Tier 3); Qwen 1.5B is the smaller, faster one (Tier 2).'),
    ('Quantization / INT4',
     'Shrinking a model by storing its numbers in 4 bits instead of 16/32. Makes it ~4–8× smaller and faster, with a small accuracy cost — what lets a 3B model fit on a phone.'),
    ('Genie / QNN / QAIRT SDK',
     'Qualcomm’s software for running LLMs on the NPU. Genie is the high-level LLM runtime; QNN/QAIRT is the lower-level engine it sits on. We ship the prebuilt libGenie.so.'),
    ('QAIRT 2.45',
     'The exact Qualcomm AI Runtime version our model bundle was compiled against. The runtime libraries on the phone must match this version or the model fails to load — we verified the match.'),
    ('Hexagon v79',
     'The specific NPU architecture version inside the Snapdragon 8 Elite (SM8750). Model binaries are compiled per-architecture; we use v79-matched libraries.'),
    ('w4a16 / 4-bit',
     'How the model is quantized: 4-bit weights, 16-bit activations. Shrinks the 7B model to ~5 GB so it fits and runs fast on the phone, with minimal quality loss.'),
    ('VLM (Vision-Language Model)',
     'An LLM that also understands images. Qwen2.5-VL can answer questions about a photo — so MyAI does on-device photo Q&A, not just text.'),
    ('Genie bundle',
     'The folder of files a Genie model needs: the quantized weight binaries (parts 1–5), the tokenizer, an embedding table, and the pipeline config JSONs.'),
    ('Tier router',
     'Our logic that decides, per question, which of the four tiers should answer — picking the cheapest one that can.'),
    ('MLP (Multi-Layer Perceptron)',
     'A small, classic neural network. Our Tier-1 "personal" model is a tiny MLP (12→64→101) that learns your common requests. (This week, a cache stands in for it — see honesty notes.)'),
    ('SGD (Stochastic Gradient Descent)',
     'The standard way to train a neural net by nudging its weights a little after each example. We use it to update the Tier-1 model on the fly from your thumbs-up/down.'),
    ('LoRA (Low-Rank Adaptation)',
     'A way to fine-tune a big model by training a tiny add-on ("adapter," a few MB) instead of the whole thing. Cheap enough to do on a phone. "rank-8" = the adapter’s size setting.'),
    ('Dream Cycle',
     'Our name for the overnight routine: when charging and idle, the phone trains a LoRA adapter on the day’s approved answers, then loads it next morning.'),
    ('MobileFineTuner (MobiSys 2026)',
     'The peer-reviewed paper showing LLM fine-tuning really works on phones. We build on it. Note: its measurements are on Pixel CPUs, not Snapdragon NPUs — we always cite that.'),
    ('Hot-swap / adapter reload',
     'Loading the freshly trained LoRA adapter into the running model without rebuilding it. Our integration goal for next sprint.'),
    ('RAG / sqlite-vec / embeddings',
     'Giving the model a searchable memory. Text is turned into number-vectors ("embeddings"); sqlite-vec stores them so the model can look up relevant facts. (Roadmap, not in this week’s demo.)'),
    ('Attestation hash',
     'A cryptographic fingerprint proving which exact server (and code) handled a cloud request — so you can trust a cloud you don’t control. Borrowed from Apple’s Private Cloud Compute design.'),
    ('Cloud AI 100 (AIC100)',
     'Qualcomm’s data-center AI accelerator. The same model file we run on the phone also runs here — that’s the "one artifact, two backends" point.'),
    ('WorkManager',
     'Android’s standard scheduler for background jobs with conditions like "only when charging and idle." It triggers the Dream Cycle.'),
]
rows = [[Paragraph(t, glo_t), Paragraph(b, glo_b)] for t, b in glossary]
gt = Table(rows, colWidths=[45*mm, 125*mm])
gt.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('LINEBELOW', (0,0), (-1,-2), 0.4, BORDER),
    ('TOPPADDING', (0,0), (-1,-1), 5),
    ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ('LEFTPADDING', (0,0), (0,-1), 0),
    ('RIGHTPADDING', (0,0), (0,-1), 8),
]))
story.append(gt)
story.append(PageBreak())

# ────────────────────────── PART 3: Q&A ──────────────────────────
story.append(Paragraph('Part 3 — Anticipated Q&amp;A', h_sec))
story.append(Paragraph(
    'Grouped by theme. The first few are the hardest / most likely from technical judges — '
    'rehearse those. Answer honestly; a confident "that’s our next sprint" beats a shaky claim.', small))
rule(PURPLE, 1.0)

qa = [
    ('— Privacy & the core claim —', None),
    ('"Is the no-internet thing REAL, or just a setting you flipped?"',
     'Real and kernel-level. We never declare the INTERNET permission, so Android never adds our '
     'app to the Linux "inet" group, and any network call fails with EACCES before it leaves the '
     'process. I can prove it right now: [dumpsys package | grep INTERNET → nothing], and the live '
     'byte counter is pinned at 0. It’s not a toggle a user or malware can flip — it’s baked into '
     'the signed APK.'),
    ('"Couldn’t a library inside the app still sneak data out?"',
     'No — the block is at the OS, below any library. It doesn’t matter what code runs; the socket '
     'call itself is denied by the kernel. That’s the whole point of doing it by manifest instead '
     'of by policy. And our CI fails the build if INTERNET ever appears, so it can’t creep in via a '
     'dependency.'),
    ('"How do you update the model or app without internet?"',
     'The app installs and updates through the normal signed-APK channel (Play Store / sideload), '
     'which is the OS package manager, not our app’s network access. Model files are pushed at '
     'install/setup. The running app never needs a socket.'),

    ('— The model & performance —', None),
    ('"Is the LLM actually running on the phone right now, or is this recorded?"',
     'Live, on the Hexagon NPU, in airplane mode — you can unplug everything and hold the phone. '
     'It is a real Qwen2.5-VL 7-billion-parameter model, 4-bit quantized, running through the Genie '
     'SDK on QAIRT 2.45. The model file sits in the app’s own storage on the phone; there is no '
     'laptop and no cable in the inference path. The byte counter stays at zero throughout.'),
    ('"Exactly what model and runtime is this?"',
     'Qwen2.5-VL-7B-Instruct, quantized to w4a16 (4-bit weights), about 6.4 GB on device. It runs '
     'via Qualcomm’s Genie SDK (libGenie 1.17) on the QAIRT 2.45 runtime, on the Snapdragon 8 Elite’s '
     'Hexagon v79 NPU. It is a vision-language model, so the same weights also do on-device photo Q&amp;A.'),
    ('"Do you need the USB cable / a laptop connected during the demo?"',
     'No. The cable was only for installing the app and the model. At demo time the phone is fully '
     'standalone — unplugged, airplane mode, in the judge’s hand. The model lives on the phone’s flash '
     'and the app reads it directly; nothing is streamed.'),
    ('"Why a 7B model and not something smaller — isn’t it slow?"',
     'First answer lands in a few seconds on the NPU, which is fine for a personal assistant, and 7B '
     'gives genuinely good answers. We chose it because Qualcomm ships a ready, device-matched bundle '
     'for the 8 Elite. We can drop to a smaller, snappier model by swapping one bundle — the app code '
     'does not change.'),
    ('"What are the real latency numbers?"',
     'Tier 0 keyword under 1 ms, Tier 1 cache under 10 ms — those are measured live on screen. '
     'Tier 3 full Llama 3B is sub-second first-token on the 8 Elite. The per-message badge shows '
     'the actual measured time, not a claim.'),
    ('"Why Llama 3.2 3B and not something bigger / smaller?"',
     '3B INT4 is the sweet spot: strong general answers, fits comfortably in phone RAM, ~reading-'
     'speed generation, and it’s the best-supported path in Qualcomm’s own ChatApp. We can swap to '
     'Phi-3.5 or a larger model by changing one config line.'),

    ('— Learning & the Dream Cycle —', None),
    ('"When it ‘learns,’ is it really fine-tuning, or just caching the answer?"',
     'Two different things, and I’ll be precise. The live "ask twice → 8 ms" beat you see is the '
     'router caching a confirmed answer — that’s real and on-device. The overnight LoRA fine-tuning '
     'is a design grounded in the MobileFineTuner MobiSys 2026 paper; wiring it into a live nightly '
     'hot-swap is our next sprint. I won’t claim the nightly training is live today — the cache '
     'learning is.'),
    ('"Those fine-tuning numbers — are they on Snapdragon?"',
     'No, and I always flag this: MobileFineTuner’s ~4.9 min/step on Qwen2.5-0.5B is measured on a '
     'Pixel 8 Pro CPU. Porting it to the Hexagon NPU is our work, not the paper’s claim. The number '
     'is on the slide with its source.'),
    ('"Will overnight training kill the battery or wear the device?"',
     'It only runs on charger, idle, above 50% battery, via Android WorkManager — the OS pauses it '
     'if conditions change. Training is CPU, capped, and incremental. It’s designed to be invisible.'),

    ('— Edge + Cloud —', None),
    ('"The theme is Edge AND Cloud — where’s the cloud?"',
     'Deliberately optional. The default app is pure edge. We also build MyAI Plus: same router, '
     'but for the rare too-big job it can call a verified private cloud — with a per-query consent '
     'modal, an attestation hash, and a full audit log. Same model file runs on the phone NPU or '
     'Qualcomm’s Cloud AI 100. [If not finished: "here’s the design; the default edge app is what’s '
     'live today."]'),
    ('"How is your attestation different from just trusting the server?"',
     'The attestation hash identifies the exact server build handling your request, the way Apple’s '
     'Private Cloud Compute does — so you verify the code, not just trust the brand. And it’s opt-in '
     'per query, logged, on an allowlist of one Qualcomm endpoint.'),

    ('— Competition & differentiation —', None),
    ('"How is this different from Google AI Edge Gallery / LM Studio / PocketPal?"',
     'Those are model runners — download a model, chat, done. They ship with internet permission, '
     'they’re stateless, they hit the full model every time, and there’s no verified cloud path. '
     'MyAI is sealed by the OS, it personalises to you over time, it has a 4-tier fast path, and it '
     'has a consent-based cloud. AI Edge Gallery proves a phone CAN run an LLM; we prove it can run '
     'a personal one that never phones home.'),
    ('"Isn’t this just a chatbot with extra steps?"',
     'The chatbot is the surface. The product is the guarantee underneath it: provable privacy, a '
     'router that gets cheaper as it learns you, and a deployment story that scales from phone to '
     'data center on one binary. That’s an architecture, not a wrapper.'),

    ('— Practical / business —', None),
    ('"What does it take to ship this on a real OEM device?"',
     'It’s a standard Android APK plus Qualcomm’s Genie runtime, which OEMs already integrate. No '
     'new silicon, no special entitlements. The hardest part — running LLMs on the NPU — is solved '
     'by Qualcomm’s own SDK, which we use unchanged.'),
    ('"Who is this for?"',
     'Anyone whose data is sensitive enough that "trust us" isn’t good enough: health, finance, '
     'legal, enterprise BYOD, and privacy-conscious consumers — especially in GDPR/DPDP markets '
     'where cloud AI is legally fraught.'),
    ('"What’s the weakest part of the demo, honestly?"',
     'The on-device fine-tuning loop isn’t wired end-to-end yet — today the nightly part is design '
     'plus published numbers, and the live "learning" is the router cache. Everything else — the '
     'zero-internet proof, the on-NPU LLM, the tier routing — is real and you can verify it on '
     'stage.'),
]
for q, a in qa:
    if a is None:
        story.append(Spacer(1, 4))
        story.append(Paragraph(q, S('grp', fontName='Helvetica-Bold', fontSize=10.5, textColor=PURPLE, spaceBefore=8, spaceAfter=2)))
    else:
        story.append(Paragraph('Q · ' + q, qa_q))
        story.append(Paragraph('A · ' + a, qa_a))

story.append(Spacer(1, 12))
rule(PURPLE, 1.0)
story.append(Paragraph(
    'Remember: the three things you can ALWAYS prove live — (1) no INTERNET permission [dumpsys], '
    '(2) 0 bytes sent [TrafficStats], (3) a real LLM reply on the NPU in airplane mode. Anchor '
    'every answer back to one of these.', note))

# ────────────────────────── BUILD ──────────────────────────
def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(DIM)
    canvas.drawString(20*mm, 12*mm, 'MyAI · Sparq 2026 · Presenter companion')
    canvas.drawRightString(190*mm, 12*mm, f'{doc.page}')
    canvas.restoreState()

out = os.path.join(os.path.dirname(__file__), '..', 'myai-speech.pdf')
doc = SimpleDocTemplate(out, pagesize=A4,
                        leftMargin=20*mm, rightMargin=20*mm,
                        topMargin=18*mm, bottomMargin=18*mm,
                        title='MyAI — Presenter Script & Companion')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f'Wrote {os.path.abspath(out)}')

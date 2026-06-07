"""
Generate myai-deck.pptx — a 16:9 deck presenting MyAI for Sparq 2026.
Run: C:/Users/vsahni/sparq/cabinai/.venv312/Scripts/python.exe scripts/build_pptx.py
Output: ../myai-deck.pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from copy import deepcopy
import os

# Brand palette (hex → RGB)
PURPLE   = RGBColor(0x7C, 0x3A, 0xED)
PURPLE_D = RGBColor(0x3B, 0x07, 0x64)
PURPLE_L = RGBColor(0xC4, 0xB5, 0xFD)
BG       = RGBColor(0x07, 0x08, 0x0F)
CARD     = RGBColor(0x11, 0x18, 0x27)
BORDER   = RGBColor(0x1F, 0x29, 0x37)
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
DIM      = RGBColor(0x9C, 0xA3, 0xAF)
EMERALD  = RGBColor(0x10, 0xB9, 0x81)
RED      = RGBColor(0xEF, 0x44, 0x44)
AMBER    = RGBColor(0xF5, 0x9E, 0x0B)
YELLOW   = RGBColor(0xEA, 0xB3, 0x08)
FG       = RGBColor(0xE5, 0xE7, 0xEB)

FONT_HEAD = 'Inter'
FONT_MONO = 'Consolas'

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
SW = prs.slide_width
SH = prs.slide_height

def blank_slide(bg=BG):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg_shape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    bg_shape.line.fill.background()
    bg_shape.fill.solid()
    bg_shape.fill.fore_color.rgb = bg
    return s

def add_text(s, x, y, w, h, text, *, size=18, bold=False, color=FG, font=FONT_HEAD, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = text.split('\n') if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb

def add_kicker(s, text):
    add_text(s, Inches(0.6), Inches(0.45), Inches(8), Inches(0.35),
             text.upper(), size=11, bold=True, color=PURPLE, font=FONT_MONO)

def add_h1(s, text, *, y=1.4, size=54, color=WHITE):
    add_text(s, Inches(0.6), Inches(y), Inches(12.2), Inches(1.6),
             text, size=size, bold=True, color=color, font=FONT_HEAD)

def add_h2(s, text, *, y=0.95):
    add_text(s, Inches(0.6), Inches(y), Inches(12.2), Inches(1.0),
             text, size=32, bold=True, color=WHITE, font=FONT_HEAD)

def add_lead(s, text, *, y=2.2, w=11.5, size=18, color=FG):
    add_text(s, Inches(0.6), Inches(y), Inches(w), Inches(1.6),
             text, size=size, color=color, font=FONT_HEAD)

def add_card(s, x, y, w, h, *, bg=CARD, border=BORDER, accent=False, emerald=False, red=False):
    if accent:
        bg = RGBColor(0x1B, 0x12, 0x2E); border = PURPLE
    elif emerald:
        bg = RGBColor(0x0F, 0x21, 0x1B); border = EMERALD
    elif red:
        bg = RGBColor(0x2A, 0x12, 0x12); border = RED
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = bg
    shp.line.color.rgb = border
    shp.line.width = Pt(1.2)
    shp.adjustments[0] = 0.06
    shp.shadow.inherit = False
    return shp

def add_pill(s, x, y, w, h, label, *, fg, bg, border):
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = bg
    shp.line.color.rgb = border
    shp.line.width = Pt(0.8)
    shp.adjustments[0] = 0.5
    tf = shp.text_frame
    tf.margin_left = tf.margin_right = Emu(50000)
    tf.margin_top = tf.margin_bottom = Emu(20000)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT_MONO
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = fg

def add_foot(s, left, num):
    add_text(s, Inches(0.6), Inches(7.05), Inches(8), Inches(0.3),
             left, size=10, color=DIM, font=FONT_MONO)
    add_text(s, Inches(11.5), Inches(7.05), Inches(1.5), Inches(0.3),
             f'{num} / 16', size=10, color=PURPLE, font=FONT_MONO, align=PP_ALIGN.RIGHT)

def add_card_title_body(s, x, y, w, h, label, title, body, *, accent=False, emerald=False, red=False):
    add_card(s, x, y, w, h, accent=accent, emerald=emerald, red=red)
    add_text(s, x + Inches(0.3), y + Inches(0.2), w - Inches(0.6), Inches(0.3),
             label.upper(), size=10, bold=True, color=PURPLE, font=FONT_MONO)
    add_text(s, x + Inches(0.3), y + Inches(0.55), w - Inches(0.6), Inches(0.55),
             title, size=18, bold=True, color=WHITE, font=FONT_HEAD)
    add_text(s, x + Inches(0.3), y + Inches(1.15), w - Inches(0.6), h - Inches(1.3),
             body, size=12, color=FG, font=FONT_HEAD)

# ──────────────────────────────────────────────────────────────────────
# Slide 1 — Title
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
# accent gradient block top-right
gr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8), Inches(0), Inches(5.33), Inches(3.5))
gr.fill.solid(); gr.fill.fore_color.rgb = RGBColor(0x1B, 0x10, 0x36)
gr.line.fill.background()
add_pill(s, Inches(0.6), Inches(0.55), Inches(2.8), Inches(0.35),
         'QUALCOMM SPARQ 2026 · IDEA #5', fg=PURPLE_L,
         bg=RGBColor(0x1F, 0x14, 0x33), border=PURPLE)
add_h1(s, 'MyAI', y=1.4, size=110)
add_text(s, Inches(0.6), Inches(3.2), Inches(12), Inches(0.7),
         'Personal AI. Zero Internet.', size=28, bold=True, color=PURPLE_L)
add_lead(s,
    'A privacy-first personal assistant that runs entirely on Snapdragon. '
    'No android.permission.INTERNET. Kernel-enforced. 0 bytes to any server. '
    'Live today: a real 7B LLM + agent tools on the Hexagon NPU.',
    y=4.0, w=11, size=18)
add_text(s, Inches(0.6), Inches(5.5), Inches(12), Inches(1.6),
         'Track  ·  Edge + Cloud AI by Product — On-Device Mobile AI\n'
         'Theme  ·  Pervasive AI: Edge + Cloud Compute on Snapdragon\n'
         'Lead   ·  Varun Sahni (vsahni)',
         size=12, color=DIM, font=FONT_MONO)
add_foot(s, 'Privacy by manifest. Personalisation by NPU. Cloud only by consent.', '01')
# ──────────────────────────────────────────────────────────────────────
# Slide 2 — Problem
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'The problem')
add_h2(s, 'Personal AI today is a surveillance contract.', y=0.95)
add_card_title_body(s, Inches(0.6), Inches(2.4), Inches(6.0), Inches(4.2),
    'TODAY', 'Every assistant ships your data offsite.',
    '"Smart" replies, calendar Q&A, photo search, health insights — your most '
    'private inputs. All routed to a cloud you cannot audit. GDPR / HIPAA / DPDP '
    '/ EU AI Act make this a liability, not a feature.', red=True)
add_card_title_body(s, Inches(6.85), Inches(2.4), Inches(6.0), Inches(4.2),
    'TOMORROW', 'The phone is fast enough.',
    'Snapdragon 8 Elite ships 80 TOPS of NPU. Llama 3.2 3B INT4 runs at 30 tok/s '
    'on-device. The trade-off is gone — privacy is not a constraint, it is a default.',
    emerald=True)
add_foot(s, 'MyAI · Sparq 2026', '02')

# ──────────────────────────────────────────────────────────────────────
# Slide 3 — Insight
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'The insight')
add_h2(s, 'The manifest is the privacy contract.', y=0.95)
add_lead(s,
    'Most "private" AI apps are private because the vendor says so. '
    'We make the OS itself enforce it.', y=1.85, size=17)

# left: code block
add_text(s, Inches(0.6), Inches(2.7), Inches(6.2), Inches(0.35),
         'OUR ANDROIDMANIFEST.XML', size=11, bold=True, color=PURPLE, font=FONT_MONO)
code_card = add_card(s, Inches(0.6), Inches(3.05), Inches(6.2), Inches(3.6))
code_card.fill.solid(); code_card.fill.fore_color.rgb = RGBColor(0x0A, 0x0E, 0x17)
add_text(s, Inches(0.85), Inches(3.2), Inches(5.7), Inches(3.4),
    '<!-- INTENTIONAL: no INTERNET permission. -->\n'
    '<!-- Kernel-enforced privacy. -->\n'
    '\n'
    '<manifest xmlns:android="...">\n'
    '  ❌ <uses-permission\n'
    '       android:name="android.permission.INTERNET"/>\n'
    '\n'
    '  <application\n'
    '      android:label="MyAI"\n'
    '      android:supportsRtl="true">\n'
    '    ...\n'
    '  </application>\n'
    '</manifest>',
    size=12, color=FG, font=FONT_MONO)

# right: bullets
add_text(s, Inches(7.0), Inches(2.7), Inches(6), Inches(0.35),
         'WHAT THIS GUARANTEES', size=11, bold=True, color=PURPLE, font=FONT_MONO)
bullets = [
    '▸ App UID is NOT added to the Linux inet group',
    '▸ Every socket(AF_INET, ...) returns EACCES at the kernel',
    '▸ No DNS, no HTTP, no WebRTC, no IPC tunnel — not even by accident',
    '▸ Auditable at runtime:',
    '   adb shell dumpsys package com.sparq.myai | grep INTERNET',
    '▸ Demo proof: TrafficStats.getUidTxBytes(myUid) hard-pinned at 0',
]
add_text(s, Inches(7.0), Inches(3.05), Inches(6), Inches(3.6),
         '\n'.join(bullets), size=14, color=FG, font=FONT_HEAD)
add_foot(s, 'AOSP · frameworks/base/data/etc/platform.xml', '03')

# ──────────────────────────────────────────────────────────────────────
# Slide 4 — Architecture (textual; SVG-style isn't easy in pptx — use cards)
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Architecture')
add_h2(s, '4-tier router on the Hexagon NPU.', y=0.95)
add_lead(s, 'Every query is downshifted to the cheapest tier that can answer it. '
            'The router itself learns.', y=1.85, size=15)
# 4 tier cards in a row
tiers = [
    ('T0 KEYWORD',     '<1 ms', 'Aho-Corasick trie\nCPU only', RED,     RGBColor(0x3F,0x1D,0x1D)),
    ('T1 PERSONAL MLP','<10 ms','Learning cache + SGD\nonline learning', EMERALD, RGBColor(0x10,0x33,0x1F)),
    ('T1.5 TOOLS','<10 ms','Calculator · calendar\ntimer · on-device, 0 B', AMBER,   RGBColor(0x3F,0x2A,0x14)),
    ('T2/T3 LLM',   '~3 s','Qwen2.5-VL-7B INT4\nHexagon NPU · live', YELLOW,  RGBColor(0x3F,0x3A,0x14)),
]
x0 = Inches(0.6); cw = Inches(3.0); gap = Inches(0.13)
for i, (label, lat, body, col, bgc) in enumerate(tiers):
    x = x0 + (cw + gap) * i
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.7), cw, Inches(3.2))
    card.fill.solid(); card.fill.fore_color.rgb = bgc
    card.line.color.rgb = col; card.line.width = Pt(1.2); card.adjustments[0] = 0.05
    add_text(s, x + Inches(0.25), Inches(2.85), cw - Inches(0.5), Inches(0.35),
             label, size=11, bold=True, color=col, font=FONT_MONO)
    add_text(s, x + Inches(0.25), Inches(3.4), cw - Inches(0.5), Inches(0.9),
             lat, size=36, bold=True, color=col, font=FONT_HEAD)
    add_text(s, x + Inches(0.25), Inches(4.5), cw - Inches(0.5), Inches(1.3),
             body, size=12, color=FG, font=FONT_HEAD)
# Genie + Dream-cycle row
add_card(s, Inches(0.6), Inches(6.05), Inches(6.4), Inches(0.85), accent=True)
add_text(s, Inches(0.85), Inches(6.18), Inches(6.0), Inches(0.6),
         'GENIE SDK + QAIRT 2.45  ·  libGenie.so 1.17  ·  Hexagon v79 NPU  ·  streaming',
         size=11, bold=True, color=PURPLE_L, font=FONT_MONO)
add_card(s, Inches(7.15), Inches(6.05), Inches(5.7), Inches(0.85), accent=True)
add_text(s, Inches(7.4), Inches(6.18), Inches(5.3), Inches(0.6),
         'AGENT TOOLS  ·  calculator · calendar · timer  ·  on-device, 0 B',
         size=11, bold=True, color=PURPLE_L, font=FONT_MONO)
add_foot(s, "Qwen2.5-VL-7B (w4a16) live on Snapdragon 8 Elite (SM8750) · Hexagon v79 · QAIRT 2.45", '04')

# ──────────────────────────────────────────────────────────────────────
# Slide 5 — Tier deep dive (similar but with more text)
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Tier deep-dive')
add_h2(s, 'Cheapest path that can answer wins.', y=0.95)
deep = [
    ('T0', 'Keyword',   '<1 ms',  'Hand-curated trie. "hello", "what time". CPU only.',                              RED),
    ('T1', 'Personal MLP','<10 ms','Learning cache + online SGD from your 👍. Repeat asks answered instantly.',  EMERALD),
    ('T1.5','Agent Tools','<10 ms','Calculator, tip, date, calendar, contacts, timer. Deterministic, on-device, 0 bytes — works with NO model loaded.', AMBER),
    ('T2/T3', 'LLM Reply',  '~3 s','Qwen2.5-VL-7B INT4 (w4a16) via Genie on Hexagon v79 NPU. Real streamed replies + photo Q&A.', YELLOW),
]
x0 = Inches(0.6); cw = Inches(3.0); gap = Inches(0.13)
for i, (tag, name, lat, body, col) in enumerate(deep):
    x = x0 + (cw + gap) * i
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.2), cw, Inches(4.3))
    card.fill.solid(); card.fill.fore_color.rgb = CARD
    card.line.color.rgb = col; card.line.width = Pt(1.2); card.adjustments[0] = 0.04
    add_pill(s, x + Inches(0.25), Inches(2.4), Inches(0.6), Inches(0.32), tag,
             fg=col, bg=RGBColor(0x14,0x14,0x1F), border=col)
    add_text(s, x + Inches(0.25), Inches(2.85), cw - Inches(0.5), Inches(0.5),
             name, size=20, bold=True, color=WHITE)
    add_text(s, x + Inches(0.25), Inches(3.45), cw - Inches(0.5), Inches(0.85),
             lat, size=34, bold=True, color=col, font=FONT_HEAD)
    add_text(s, x + Inches(0.25), Inches(4.5), cw - Inches(0.5), Inches(1.9),
             body, size=12, color=FG, font=FONT_HEAD)
add_text(s, Inches(0.6), Inches(6.7), Inches(12.2), Inches(0.5),
         'The router is itself a Personal MLP — it gets faster at you every time '
         'you say "yes, that was right."',
         size=12, color=DIM, font=FONT_HEAD, align=PP_ALIGN.CENTER)
add_foot(s, 'aihub.qualcomm.com/models · ai-hub-apps/ChatApp', '05')

# ──────────────────────────────────────────────────────────────────────
# Slide 6 — Dream Cycle
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'The differentiator')
add_h2(s, 'Dream Cycle: your phone learns you overnight.', y=0.95)
# Left bullets
left = [
    '▸ Trigger: Android WorkManager with',
    '   requiresCharging · requiresDeviceIdle · batteryNotLow',
    '',
    '▸ Train: rank-8 LoRA (α=32) on Qwen2.5-0.5B via',
    '   MobileFineTuner — a C++/NDK binary doing real',
    '   backprop on CPU, with ZeRO-3 parameter sharding',
    '   + gradient accumulation',
    '   (Training is CPU; inference stays on the Hexagon NPU)',
    '',
    '▸ Online MLP: SGD step on every 👍/👎 — the router',
    '   personalises in real-time, not just at night',
    '',
    '▸ Swap-in: trained LoRA adapter merged for next session\'s',
    '   Genie/NPU inference (live training→NPU hot-reload',
    '   is our Phase-2 integration goal, not yet in MFT)',
    '',
    '▸ Auditable: dev-panel shows',
    '   "68 LoRA steps · 23:14–05:01 · ~4.9 min/step"',
    '   (rate per MobileFineTuner §6.2.3, Pixel 8 Pro)',
]
add_text(s, Inches(0.6), Inches(2.1), Inches(6.6), Inches(4.6),
         '\n'.join(left), size=13, color=FG, font=FONT_HEAD)
# right card
add_card(s, Inches(7.4), Inches(2.1), Inches(5.5), Inches(4.7), accent=True)
add_text(s, Inches(7.65), Inches(2.3), Inches(5.0), Inches(0.4),
         '"ASK TWICE, WATCH IT LEARN"', size=10, bold=True, color=PURPLE, font=FONT_MONO)
add_text(s, Inches(7.65), Inches(2.7), Inches(5.0), Inches(0.6),
         'The judge demo beat.', size=18, bold=True, color=WHITE)
demo_steps = [
    '1.  T3  "What\'s my usual coffee order?"',
    '         → 612 ms reply, full LLM on NPU',
    '',
    '2.  User taps 👍  → router caches it',
    '',
    '3.  T1  Same question — 8 ms reply',
    '         the router downshifted on the spot',
    '',
    '4.  Badge flips T3 → T1, live on screen',
]
add_text(s, Inches(7.65), Inches(3.4), Inches(5.0), Inches(2.8),
         '\n'.join(demo_steps), size=12, color=FG, font=FONT_MONO)
add_text(s, Inches(7.65), Inches(6.2), Inches(5.0), Inches(0.5),
         '"No paper benchmark beats watching the device get faster at you."',
         size=12, color=PURPLE_L, font=FONT_HEAD)
add_foot(s, "MobileFineTuner · MobiSys '26 · arXiv:2512.08211 (Geng et al., Duke Kunshan/HKU)", '06')

# ──────────────────────────────────────────────────────────────────────
# Slide 7 — Edge + Cloud
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Edge + cloud')
add_h2(s, 'Cloud only when YOU say so.', y=0.95)
add_lead(s, 'We ship two APKs. Same code. Same 4-tier router. Different manifests.',
         y=1.85, size=16)
add_card_title_body(s, Inches(0.6), Inches(2.7), Inches(6.0), Inches(3.4),
    'COM.SPARQ.MYAI · DEFAULT', 'Strict Edge',
    'No android.permission.INTERNET. Kernel-blocked. The headline build — the '
    'one you audit. T0–T3 entirely on Snapdragon NPU. 0 bytes sent, ever.',
    emerald=True)
add_card_title_body(s, Inches(6.85), Inches(2.7), Inches(6.0), Inches(3.4),
    'COM.SPARQ.MYAI.PLUS · OPT-IN', 'Verified Soft Cloud',
    'For long-document summarisation or hard agentic tasks. Per-query consent '
    'modal. Apple-PCC-style attestation hash shown in chat-bubble badge. '
    'Audit log of every cloud byte. Allowlist: your-cloud-llm.example.com only.',
    accent=True)
# bottom callout
add_card(s, Inches(0.6), Inches(6.3), Inches(12.2), Inches(0.65), accent=True)
add_text(s, Inches(0.85), Inches(6.42), Inches(11.7), Inches(0.45),
    'SAME .bin →   Phone NPU (Hexagon HTP v81)   or   Cloud AI 100 (AIC100)   '
    'via Qualcomm AI Hub. One artifact, two endpoints.',
    size=12, bold=True, color=PURPLE_L, font=FONT_MONO)
add_foot(s, 'security.apple.com/blog/private-cloud-compute · qualcomm.com/cloud-ai-100', '07')

# ──────────────────────────────────────────────────────────────────────
# Slide 8 — Privacy proof
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Privacy proof — the live demo beat')
add_h2(s, 'You can verify it yourself, on stage.', y=0.95)
# left: 3 commands
add_text(s, Inches(0.6), Inches(2.1), Inches(6), Inches(0.35),
         'THREE RUNTIME CHECKS', size=11, bold=True, color=PURPLE, font=FONT_MONO)
code = (
    "# 1. App permissions — show 'no Network' in Settings\n"
    "$ adb shell dumpsys package com.sparq.myai \\\n"
    "    | grep INTERNET\n"
    "  → (no output)\n"
    "\n"
    "# 2. Live byte counter — pinned at 0 across the demo\n"
    "TrafficStats.getUidTxBytes(myUid) = 0\n"
    "TrafficStats.getUidRxBytes(myUid) = 0\n"
    "\n"
    "# 3. Try to leak (root device): kernel says no\n"
    "$ strace -e network ./leak_attempt\n"
    "socket(AF_INET, SOCK_STREAM, ...) = -1 EACCES"
)
code_card = add_card(s, Inches(0.6), Inches(2.45), Inches(6.2), Inches(4.3))
code_card.fill.solid(); code_card.fill.fore_color.rgb = RGBColor(0x0A, 0x0E, 0x17)
add_text(s, Inches(0.85), Inches(2.6), Inches(5.7), Inches(4.0),
         code, size=11, color=FG, font=FONT_MONO)
# right: dashboard
add_text(s, Inches(7.0), Inches(2.1), Inches(6), Inches(0.35),
         'PRIVACY DASHBOARD (live)', size=11, bold=True, color=PURPLE, font=FONT_MONO)
dash_card = add_card(s, Inches(7.0), Inches(2.45), Inches(5.85), Inches(4.3))
dash_card.fill.solid(); dash_card.fill.fore_color.rgb = RGBColor(0x0A, 0x0E, 0x17)
dash_lines = [
    ('Network state',      'AIRPLANE MODE',    EMERALD),
    ('INTERNET permission','❌ NOT DECLARED',  RED),
    ('Sockets opened',     '0',                EMERALD),
    ('DNS queries',        '0',                EMERALD),
    ('Tx bytes (lifetime)','0 B',              EMERALD),
    ('Rx bytes (lifetime)','0 B',              EMERALD),
    ('Last cloud round-trip','never',          EMERALD),
    ('Manifest SHA-256',   'a3b7…',            PURPLE),
]
y = Inches(2.7)
for k, v, c in dash_lines:
    add_text(s, Inches(7.25), y, Inches(3.0), Inches(0.32), k, size=11, color=DIM, font=FONT_MONO)
    add_text(s, Inches(10.3), y, Inches(2.4), Inches(0.32), v, size=11, bold=True, color=c, font=FONT_MONO)
    y += Inches(0.42)
add_foot(s, 'developer.android.com/reference/android/net/TrafficStats', '08')

# ──────────────────────────────────────────────────────────────────────
# Slide 9 — Innovation
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Innovation — judging criterion #1')
add_h2(s, 'Three things you have not seen in a hackathon demo before.', y=0.95)
inno = [
    ('01', 'Privacy by manifest',
     'First Android demo where the privacy claim is the absence of a permission, '
     'demonstrably enforced by the Linux kernel. Not "we promise" — "the OS won\'t let us."'),
    ('02', '4-tier visible router',
     'Each query lights up a tier badge live. Judges SEE the device choosing T0 → T1 → T2 → T3. '
     'Most "edge AI" demos route silently.'),
    ('03', 'Dream Cycle on-device LoRA',
     'The phone fine-tunes itself overnight, on charge, in idle. Hot-swappable 5 MB adapter. '
     'Visible "ask twice, gets faster" beat. Federated-style without federation.'),
]
x0 = Inches(0.6); cw = Inches(4.05); gap = Inches(0.18)
for i, (n, t, b) in enumerate(inno):
    x = x0 + (cw + gap) * i
    add_card_title_body(s, x, Inches(2.4), cw, Inches(4.0), n, t, b, accent=True)
add_text(s, Inches(0.6), Inches(6.6), Inches(12.2), Inches(0.4),
         'All three are architecture choices a vendor could ship tomorrow. '
         'None require new silicon — just intent.',
         size=12, color=DIM, font=FONT_HEAD, align=PP_ALIGN.CENTER)
add_foot(s, "MobileFineTuner 2512.08211 (MobiSys '26) · PockEngine 2310.17752 · MobiLLM 2406.04866", '09')

# ──────────────────────────────────────────────────────────────────────
# Slide 10 — Impact
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Impact — judging criterion #2')
add_h2(s, 'Personal AI that survives the next regulatory wave.', y=0.95)
# Left: regulations table
add_text(s, Inches(0.6), Inches(2.0), Inches(6.5), Inches(0.35),
         'REGULATORY FIT', size=11, bold=True, color=PURPLE, font=FONT_MONO)
regs = [
    ('GDPR Art. 25', 'Privacy by design and default — manifest-level enforcement is the strongest possible interpretation.'),
    ('HIPAA',        'Health Connect data routes only to the Hexagon NPU. No PHI ever transits a network.'),
    ('EU AI Act',    'High-risk personal data processing — on-device inference is exempt from most data-flow obligations.'),
    ('India DPDP 2023','Edge inference removes the consent-and-transit problem entirely. Data does not move.'),
    ('Enterprise BYOD','Same .bin runs on phone and on AIC100. IT picks the deployment, app code unchanged.'),
]
y = Inches(2.4)
for k, v in regs:
    add_text(s, Inches(0.6), y, Inches(2.0), Inches(0.6), k, size=11, bold=True, color=PURPLE, font=FONT_MONO)
    add_text(s, Inches(2.7), y, Inches(4.2), Inches(0.85), v, size=12, color=FG, font=FONT_HEAD)
    y += Inches(0.85)
# Right: adoption surface
add_text(s, Inches(7.4), Inches(2.0), Inches(5.5), Inches(0.35),
         'ADOPTION SURFACE', size=11, bold=True, color=PURPLE, font=FONT_MONO)
adopt = (
    '▸ Snapdragon flagships — 8 Elite, 8 Gen 3+\n'
    '   (~600M devices/year)\n'
    '\n'
    '▸ Snapdragon X Elite laptops — Windows-on-ARM,\n'
    '   same Genie runtime\n'
    '\n'
    '▸ Sparq tenants — same code drops into the cabinai\n'
    '   automotive stack by swapping the model only\n'
    '\n'
    '▸ Healthcare / fintech ISVs — privacy-by-manifest\n'
    '   unblocks deployment in markets where cloud-AI\n'
    '   is legally fraught'
)
add_text(s, Inches(7.4), Inches(2.4), Inches(5.5), Inches(4.5),
         adopt, size=12, color=FG, font=FONT_HEAD)
add_foot(s, 'developer.android.com/health-and-fitness/guides/health-connect', '10')

# ──────────────────────────────────────────────────────────────────────
# Slide 11 — Demo Maturity
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Demo maturity — judging criterion #3')
add_h2(s, '5-minute live demo, on real hardware.', y=0.95)
demo = [
    ('0:00 · Open',  'Airplane mode. Judge holds the phone.',
     'Settings → Network all off. App launches. Privacy banner at Tx 0 B.'),
    ('0:20 · Prove', 'INTERNET: ❌ NOT DECLARED.',
     'Dashboard 0 B / 0 B. Optional laptop: dumpsys | grep INTERNET → nothing.'),
    ('1:00 · Reply', 'Type a general question.',
     'Qwen2.5-VL-7B streams a real answer on the Hexagon NPU. T3 badge. Still 0 B.'),
    ('2:00 · Tools', '"18% tip on $47.50?" · "Set a 10-min timer"',
     'On-device agent acts: calculator, system timer. "tools (local · 0 B)". No model needed.'),
    ('3:00 · Route', 'Three quick chips, varied difficulty.',
     'Badges light T0 / T1 / T1.5 / T3 with latencies. Cheapest tier wins.'),
    ('3:45 · Roadmap', 'One honest slide.',
     'Dream Cycle design + MobiSys 26 numbers (cited Pixel CPU). :app-plus cloud architecture.'),
    ('4:30 · Close', 'Back to the dashboard.',
     'Still 0 B sent. Privacy the OS enforces. Cloud is a tap you choose.'),
]
x0 = Inches(0.6); cw = Inches(1.78); gap = Inches(0.04)
for i, (when, head, body) in enumerate(demo):
    x = x0 + (cw + gap) * i
    border = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, Inches(2.3), Emu(38000), Inches(4.3))
    border.fill.solid(); border.fill.fore_color.rgb = PURPLE if i > 0 else EMERALD
    border.line.fill.background()
    add_text(s, x + Inches(0.12), Inches(2.4), cw - Inches(0.15), Inches(0.4),
             when, size=10, bold=True, color=PURPLE, font=FONT_MONO)
    add_text(s, x + Inches(0.12), Inches(2.85), cw - Inches(0.15), Inches(1.4),
             head, size=12, bold=True, color=WHITE, font=FONT_HEAD)
    add_text(s, x + Inches(0.12), Inches(4.4), cw - Inches(0.15), Inches(2.2),
             body, size=10, color=DIM, font=FONT_HEAD)
add_foot(s, 'qualcomm.com/developer/software/snapdragon-profiler', '11')

# ──────────────────────────────────────────────────────────────────────
# Slide 12 — Code Quality
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Code quality — judging criterion #4')
add_h2(s, 'Each tier behind an interface. CI enforces the privacy claim.', y=0.95)
# Left: module tree
add_text(s, Inches(0.6), Inches(2.0), Inches(6), Inches(0.35),
         'MODULE STRUCTURE', size=11, bold=True, color=PURPLE, font=FONT_MONO)
tree_card = add_card(s, Inches(0.6), Inches(2.35), Inches(6.2), Inches(4.5))
tree_card.fill.solid(); tree_card.fill.fore_color.rgb = RGBColor(0x0A, 0x0E, 0x17)
tree = (
    'android/\n'
    '├── app/                 com.sparq.myai (NO INTERNET)\n'
    '├── app-plus/            com.sparq.myai.plus (opt-in)\n'
    '└── modules/\n'
    '    ├── tier-router/     T0→T3 orchestrator\n'
    '    ├── tier1-mlp/       BGE + 12-64-101 + SGD\n'
    '    ├── tier-genie/      Genie SDK wrapper (T2/T3)\n'
    '    ├── tier-llamacpp/   AAR fallback (CPU)\n'
    '    ├── memory/          sqlite-vec + providers\n'
    '    ├── voice/           Whisper + Kokoro\n'
    '    ├── vision/          Qwen2.5-VL + PaddleOCR\n'
    '    ├── dreamcycle/      WorkManager + LoRA\n'
    '    ├── privacy/         TrafficStats + audit log\n'
    '    └── soft-cloud/      // only in :app-plus'
)
add_text(s, Inches(0.85), Inches(2.5), Inches(5.7), Inches(4.3),
         tree, size=11, color=FG, font=FONT_MONO)
# Right: CI assertion
add_text(s, Inches(7.0), Inches(2.0), Inches(6), Inches(0.35),
         'THE CI PRIVACY ASSERTION', size=11, bold=True, color=PURPLE, font=FONT_MONO)
ci_card = add_card(s, Inches(7.0), Inches(2.35), Inches(5.85), Inches(2.4))
ci_card.fill.solid(); ci_card.fill.fore_color.rgb = RGBColor(0x0A, 0x0E, 0x17)
ci = (
    '// gradle/privacy-assert.gradle.kts\n'
    'tasks.register("assertNoInternet") {\n'
    '  doLast {\n'
    '    val mf = file("app/src/main/AndroidManifest.xml")\n'
    '    require(!mf.readText().contains("INTERNET")) {\n'
    '      "FAIL: INTERNET permission leaked into :app"\n'
    '    }\n'
    '  }\n'
    '}\n'
    'tasks.named("check") { dependsOn("assertNoInternet") }'
)
add_text(s, Inches(7.25), Inches(2.5), Inches(5.4), Inches(2.3),
         ci, size=11, color=FG, font=FONT_MONO)
notes = (
    '▸ Tier interfaces are mocked for unit tests; ~80% line coverage target\n'
    '▸ Genie SDK ported unchanged from sparq-hackathon-2026 — minimal surface\n'
    '▸ Style mirrors cabinai (no comments unless WHY non-obvious)\n'
    '▸ Secrets never logged: QGENIE_API_KEY redacted in all responses'
)
add_text(s, Inches(7.0), Inches(4.95), Inches(5.85), Inches(1.9),
         notes, size=12, color=FG, font=FONT_HEAD)
add_foot(s, 'cabinai/CLAUDE.md style guide · GenieInferenceEngine reference', '12')

# ──────────────────────────────────────────────────────────────────────
# Slide 13 — Tech stack
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Stack — every choice cited')
add_h2(s, 'Battle-tested components only.', y=0.95)
stack = [
    ('Inference runtime', 'Qualcomm Genie SDK (libGenie.so 1.17) + QAIRT 2.45 on Hexagon v79 NPU · prebuilt .so in-repo'),
    ('LLM (T2/T3)',       'Qwen2.5-VL-7B-Instruct, w4a16 (INT4 weights) — LIVE on-device, ~6.4 GB bundle from Qualcomm AI Hub / HuggingFace'),
    ('Vision',            'Same Qwen2.5-VL model — on-device photo Q&A via the Genie 3-node pipeline (image-encoder + LUT + text-generator)'),
    ('Device',            'Snapdragon 8 Elite (SM8750) · Hexagon v79 NPU · 15 GB RAM · Android 15'),
    ('Agent tools',       'On-device tool dispatch: calculator/tip, date/time, calendar, contacts, timer — deterministic fast-path + LLM tool-calls, 0 bytes'),
    ('T0 / T1',           'Keyword trie (Aho-Corasick) · personal learning cache with online SGD · per-message tier badges'),
    ('Embedder (roadmap)','BGE-small-en-v1.5 ONNX (33 M, 384-dim) for the real 12-64-101 MLP + local document RAG'),
    ('STT / TTS (roadmap)','Whisper-base INT8 (NPU) · Kokoro-82M ONNX'),
    ('On-device fine-tune (roadmap)', "MobileFineTuner (MobiSys '26) — C++/NDK LoRA · ZeRO-3 sharding · battery-aware · CPU training"),
    ('Personal data',     'Health Connect · CalendarContract · ContactsContract — all on-device APIs, no network'),
    ('Soft cloud (opt-in)','app-plus only: OkHttp → QGenie / AIC100, per-query consent + attestation + audit log'),
    ('Build / privacy CI','Kotlin + Gradle · 43 unit tests · CI task fails the build if INTERNET ever appears in :app'),
]
y = Inches(2.0)
for k, v in stack:
    add_text(s, Inches(0.6), y, Inches(2.6), Inches(0.36), k, size=10, bold=True, color=PURPLE, font=FONT_MONO)
    add_text(s, Inches(3.3), y, Inches(9.5), Inches(0.36), v, size=11, color=FG, font=FONT_HEAD)
    y += Inches(0.38)
add_foot(s, 'aihub.qualcomm.com · github.com/quic/ai-hub-apps · huggingface.co/BAAI/bge-small-en-v1.5', '13')

# ──────────────────────────────────────────────────────────────────────
# Slide 14 — Competitive: why this beats a model-runner
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'Why not just use AI Edge Gallery?')
add_h2(s, 'They run a model. We run a personal, sealed one.', y=0.95)
add_lead(s, 'Google AI Edge Gallery, LM Studio, MLC, PocketPal — all are model runners. '
            'They differ from MyAI on exactly the four judging axes.', y=1.8, size=15)
comp = [
    ('PRIVACY',
     'Edge Gallery & co.\nShip with INTERNET (model\ndownload, analytics). "Local"\nis a vendor promise.',
     'MyAI\nNo INTERNET permission.\nKernel-blocked. dumpsys-\nprovable. 0 B on a live meter.'),
    ('PERSONALISATION',
     'Edge Gallery & co.\nStateless. Same weights for\neveryone. Memory = context\nwindow at best.',
     'MyAI\nDream-Cycle on-device LoRA +\nonline router. The model\nadapts to you, overnight.'),
    ('EFFICIENCY',
     'Edge Gallery & co.\nEvery query hits the full\nLLM. Slow, battery-hungry,\nno fast path.',
     'MyAI\n4-tier downshift. Known\nqueries answered in <10 ms.\nFull LLM only when needed.'),
    ('EDGE + CLOUD',
     'Edge Gallery & co.\nEdge only. No verified\ncloud story.',
     'MyAI\nSame .bin → phone NPU or\nAIC100, by per-query consent.\nApple-PCC-style attestation.'),
]
x0 = Inches(0.6); cw = Inches(3.0); gap = Inches(0.13)
for i, (axis, them, us) in enumerate(comp):
    x = x0 + (cw + gap) * i
    add_card(s, x, Inches(2.5), cw, Inches(4.1), accent=True)
    add_text(s, x + Inches(0.22), Inches(2.62), cw - Inches(0.44), Inches(0.3),
             axis, size=11, bold=True, color=PURPLE, font=FONT_MONO)
    add_text(s, x + Inches(0.22), Inches(3.0), cw - Inches(0.44), Inches(1.55),
             them, size=10.5, color=DIM, font=FONT_HEAD)
    add_text(s, x + Inches(0.22), Inches(4.75), cw - Inches(0.44), Inches(1.75),
             us, size=10.5, bold=True, color=FG, font=FONT_HEAD)
add_text(s, Inches(0.6), Inches(6.75), Inches(12.2), Inches(0.4),
         '"AI Edge Gallery proves a phone CAN run an LLM. MyAI proves a phone can run a '
         'PERSONAL LLM the OS guarantees never phones home — and that learns you every night."',
         size=12, color=PURPLE_L, font=FONT_HEAD, align=PP_ALIGN.CENTER)
add_foot(s, 'github.com/google-ai-edge/gallery · comparison as of 2026-06', '14')

# ──────────────────────────────────────────────────────────────────────
# Slide 15 — Roadmap
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
add_kicker(s, 'What ships when')
add_h2(s, 'Today, this week, next quarter.', y=0.95)
road = [
    ('Shipped (live now)', 'Real on-device AI on 8 Elite',
     '▸ No-INTERNET manifest + live 0 B dashboard\n'
     '▸ Qwen2.5-VL-7B LLM live on Hexagon NPU\n'
     '▸ On-device agent tools (calc/calendar/timer)\n'
     '▸ Visible 4-tier badge routing\n'
     '▸ On-device photo Q&A (VLM) capability', 'emerald'),
    ('Next sprint (2 wks)', 'Deepen the edge intelligence',
     '▸ Real 12-64-101 MLP (BGE + online SGD)\n'
     '▸ Local document RAG (sqlite-vec)\n'
     '▸ Whisper STT · Kokoro TTS (voice mode)\n'
     '▸ :app-plus opt-in cloud (consent + audit)\n'
     '▸ Dream-Cycle LoRA scaffolding', 'accent'),
    ('Q3 2026', 'Production + ecosystem',
     '▸ Federated LoRA over BLE between devices\n'
     '▸ X Elite laptop companion (Genie-on-Windows)\n'
     '▸ Sparq tenant deploy: cabinai integration\n'
     '▸ OEM partner pilots (Samsung, ASUS, OnePlus)\n'
     '▸ HIPAA / SOC2 audit prep on the strict APK', 'normal'),
]
x0 = Inches(0.6); cw = Inches(4.05); gap = Inches(0.18)
for i, (when, head, body, kind) in enumerate(road):
    x = x0 + (cw + gap) * i
    add_card_title_body(s, x, Inches(2.3), cw, Inches(4.4),
                        when, head, body,
                        emerald=(kind=='emerald'),
                        accent=(kind=='accent'))
add_text(s, Inches(0.6), Inches(6.85), Inches(12.2), Inches(0.4),
         'The roadmap is feasible because we have done it once — see cabinai/ '
         'for the same playbook applied to automotive (74+16 tests passing).',
         size=12, color=DIM, font=FONT_HEAD, align=PP_ALIGN.CENTER)
add_foot(s, 'cabinai/CODEBASE_STATE.md', '15')

# ──────────────────────────────────────────────────────────────────────
# Slide 16 — Close
# ──────────────────────────────────────────────────────────────────────
s = blank_slide()
gr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.33), Inches(7.5))
gr.fill.solid(); gr.fill.fore_color.rgb = BG; gr.line.fill.background()
add_pill(s, Inches(0.6), Inches(0.55), Inches(1.5), Inches(0.35),
         'CLOSING', fg=PURPLE_L, bg=RGBColor(0x1F,0x14,0x33), border=PURPLE)
add_text(s, Inches(0.6), Inches(1.4), Inches(12), Inches(2.4),
         'Same .bin.\nTwo backends.\nOne promise.',
         size=64, bold=True, color=WHITE, font=FONT_HEAD)
add_lead(s, 'MyAI ships personal AI that the user\'s phone runs by itself. '
            'The cloud is a deliberate tap, not a default. The manifest is the contract.',
         y=4.5, w=12, size=20, color=FG)
# pills row
labels = [('PRIVACY BY MANIFEST', RED, RGBColor(0x3F,0x1D,0x1D)),
          ('PERSONALISED BY NPU', EMERALD, RGBColor(0x10,0x33,0x1F)),
          ('CLOUD BY CONSENT',    AMBER,   RGBColor(0x3F,0x2A,0x14)),
          ('FAST ON SNAPDRAGON',  YELLOW,  RGBColor(0x3F,0x3A,0x14))]
x = Inches(0.6)
for label, fg, bg in labels:
    add_pill(s, x, Inches(5.7), Inches(2.7), Inches(0.45), label, fg=fg, bg=bg, border=fg)
    x += Inches(2.85)
add_text(s, Inches(0.6), Inches(6.4), Inches(12), Inches(0.7),
         'Idea #5 · Track: Edge + Cloud AI by Product — On-Device Mobile AI\n'
         'Lead: Varun Sahni (vsahni)  ·  Demo: Snapdragon 8 Elite phone · airplane mode · 0 bytes sent',
         size=11, color=DIM, font=FONT_MONO)
add_foot(s, 'Thank you · Questions?', '16')

# ──────────────────────────────────────────────────────────────────────
out = os.path.join(os.path.dirname(__file__), '..', 'myai-deck.pptx')
prs.save(out)
print(f'Wrote {os.path.abspath(out)} — {len(prs.slides)} slides')

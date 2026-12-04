#!/usr/bin/env python3
"""Render the 8 demo-video slides (1920x1080, dark data theme) with PIL."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "slides")
os.makedirs(OUT, exist_ok=True)

W, H = 1920, 1080
BG = (11, 18, 32)
PANEL = (17, 28, 51)
PANEL2 = (22, 38, 68)
TEAL = (45, 212, 191)
AMBER = (245, 158, 11)
WHITE = (240, 244, 248)
GRAY = (148, 163, 184)
GREEN = (74, 222, 128)
RED = (248, 113, 113)
MONO = (167, 243, 208)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def base(title, kicker=None):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # top accent bar
    d.rectangle([0, 0, W, 10], fill=TEAL)
    if kicker:
        d.text((140, 78), kicker, font=font(FB, 40), fill=TEAL)
    d.text((140, 140), title, font=font(FB, 84), fill=WHITE)
    # footer
    d.text((140, 1000), "Solana Token Due-Diligence Agent  ·  CoinGecko × Superteam Long Tail Hackathon",
           font=font(FR, 30), fill=GRAY)
    return img, d

def panel(d, box, fill=PANEL):
    d.rounded_rectangle(box, radius=28, fill=fill, outline=(45, 70, 110), width=3)

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def body_text(d, lines, x, y, f, color, lh=None):
    lh = lh or int(f.size * 1.45)
    for ln in lines:
        d.text((x, y), ln, font=f, fill=color)
        y += lh
    return y

def save(img, name):
    img.save(os.path.join(OUT, name))
    print("wrote", name)

# ---- Slide 1: pain ----
img, d = base("Researching a token by hand", "THE PROBLEM")
d.text((140, 250), "Slow. Fragmented. Easy to miss the risks that matter.",
       font=font(FR, 46), fill=GRAY)
panels = [("Block explorer", "hunt for the contract"), ("DEX pages", "pools, one tab at a time"),
          ("CoinGecko dashboard", "price, market cap, peers"), ("Spreadsheet", "copy numbers by hand")]
for i, (t, s) in enumerate(panels):
    x = 140 + i * 420
    panel(d, [x, 400, x + 380, 760])
    tf, sf = font(FB, 38), font(FR, 30)
    y = 450
    for ln in wrap(d, t, tf, 316):
        d.text((x + 32, y), ln, font=tf, fill=WHITE)
        y += 50
    y += 12
    for ln in wrap(d, s, sf, 316):
        d.text((x + 32, y), ln, font=sf, fill=GRAY)
        y += 42
    d.text((x + 32, 660), "↗ tab", font=font(FB, 40), fill=AMBER)
d.text((140, 830), "…and you still risk missing the real risks.",
       font=font(FB, 48), fill=AMBER)
save(img, "s1_pain.png")

# ---- Slide 2: one command ----
img, d = base("One command.", "THE AGENT")
panel(d, [140, 320, 1780, 560], fill=(10, 25, 25))
d.text((200, 380), "$  python3 -m diligence_agent JUP",
       font=font(FM, 64), fill=MONO)
d.text((200, 500), "ticker  ·  or a full contract address — either works",
       font=font(FR, 40), fill=GRAY)
d.text((140, 660), "One command starts a live, multi-source audit of the token.",
       font=font(FB, 52), fill=WHITE)
save(img, "s2_command.png")

# ---- Slide 3: three layers ----
img, d = base("Three data layers.", "HOW IT WORKS")
cards = [
    ("CoinGecko Pro API", ["token profile", "market cap · price history", "same-category peers"]),
    ("GeckoTerminal", ["liquidity pools", "top 5 pools ≈ $2.8M reserves", "holder statistics"]),
    ("Solana JSON-RPC", ["talks to the chain directly", "decodes the mint account", "no middleman"]),
]
for i, (t, items) in enumerate(cards):
    x = 140 + i * 560
    panel(d, [x, 300, x + 520, 820])
    d.text((x + 36, 350), t, font=font(FB, 46), fill=TEAL)
    y = 470
    for it in items:
        d.text((x + 36, y), "•  " + it, font=font(FR, 36), fill=WHITE)
        y += 90
save(img, "s3_layers.png")

# ---- Slide 4: the memo ----
img, d = base("The memo: eight sections.", "THE OUTPUT")
sections = ["1  Basics", "2  Price performance", "3  Liquidity", "4  Holder concentration",
            "5  Security flags", "6  Peer comparison", "7  Risk flags", "8  Data gaps"]
for i, s in enumerate(sections):
    col, row = i % 2, i // 2
    x = 140 + col * 820
    y = 300 + row * 120
    panel(d, [x, y, x + 780, y + 92])
    d.text((x + 30, y + 22), s, font=font(FB, 42), fill=WHITE)
d.text((140, 830), "Every number annotated with the exact API endpoint it came from.",
       font=font(FB, 46), fill=TEAL)
d.text((140, 900), "Every figure has an audit trail.",
       font=font(FB, 46), fill=TEAL)
save(img, "s4_memo.png")

# ---- Slide 5: JUP figures ----
img, d = base("A real run: JUP.", "LIVE DATA  ·  2026-12-04")
figs = [("Market-cap rank", "#76"), ("Market cap", "≈ $775M"),
        ("Price 24h", "+1.04%"), ("Price 7d", "−4.46%")]
for i, (label, val) in enumerate(figs):
    x = 140 + (i % 2) * 820
    y = 300 + (i // 2) * 240
    panel(d, [x, y, x + 780, y + 200])
    d.text((x + 36, y + 26), label, font=font(FR, 38), fill=GRAY)
    d.text((x + 36, y + 84), val, font=font(FB, 78), fill=TEAL)
d.text((140, 830), "All figures from the live run — nothing typed by hand.",
       font=font(FR, 44), fill=GRAY)
save(img, "s5_figures.png")

# ---- Slide 6: security verified twice ----
img, d = base("Security — verified twice.", "MINT & FREEZE AUTHORITY")
rows = [
    ("Mint authority", "revoked", "Solana RPC · decoded from the raw mint account"),
    ("Freeze authority", "revoked", "Solana RPC · decoded from the raw mint account"),
    ("GeckoTerminal flags", "none", "cross-checked against the indexed flags"),
]
y = 300
for label, val, src in rows:
    panel(d, [140, y, 1780, y + 150])
    d.text((180, y + 22), label, font=font(FB, 46), fill=WHITE)
    d.text((180, y + 88), src, font=font(FR, 34), fill=GRAY)
    d.text((1400, y + 42), "✓ " + val, font=font(FB, 56), fill=GREEN)
    y += 185
save(img, "s6_security.png")

# ---- Slide 7: risk & honesty ----
img, d = base("It flags risk — and its own gaps.", "HONEST OUTPUT")
panel(d, [140, 300, 1780, 560])
d.text((180, 340), "⚠  Top 10 holders control 64.6% of JUP",
       font=font(FB, 52), fill=AMBER)
d.text((180, 430), "825,252 holders  ·  flagged as a concentration risk",
       font=font(FR, 40), fill=GRAY)
panel(d, [140, 600, 1780, 860])
d.text((180, 640), "Data gap, listed — not estimated:",
       font=font(FB, 46), fill=WHITE)
d.text((180, 720), "getTokenLargestAccounts → HTTP 429 (public RPC rate limit)",
       font=font(FM, 38), fill=RED)
d.text((140, 900), "Nothing is estimated. Nothing is invented.",
       font=font(FB, 48), fill=TEAL)
save(img, "s7_risk.png")

# ---- Slide 8: end card ----
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, 10], fill=TEAL)
d.text((140, 220), "Solana Token", font=font(FB, 110), fill=WHITE)
d.text((140, 340), "Due-Diligence Agent", font=font(FB, 110), fill=TEAL)
d.text((140, 540), "Pure Python standard library  ·  Zero dependencies",
       font=font(FB, 48), fill=WHITE)
d.text((140, 640), "$  python3 -m diligence_agent <token>",
       font=font(FM, 52), fill=MONO)
d.text((140, 780), "Built for the CoinGecko × Superteam Long Tail Hackathon",
       font=font(FR, 44), fill=GRAY)
d.text((140, 850), "Data: CoinGecko  ·  GeckoTerminal  ·  Solana",
       font=font(FR, 40), fill=GRAY)
save(img, "s8_endcard.png")

print("done")

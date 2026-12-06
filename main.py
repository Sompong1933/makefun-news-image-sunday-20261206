#!/usr/bin/env python3
"""Regenerate the Sunday Ledger front page for Sun 6 Dec 2026.

Self-contained: stdlib + Pillow only, no network. Deterministic — running it
twice produces a byte-identical PNG.

Usage:
    python3 main.py            # writes /output/entry.png
    python3 main.py OUTDIR     # writes OUTDIR/entry.png
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build():
    img = Image.new("RGB", (W, H), "#FDFCF8")
    d = ImageDraw.Draw(img)

    NAVY = "#14213D"
    GOLD = "#F4D03F"
    INK = "#1A1A1A"
    GREY = "#4A4A4A"
    LGREY = "#6B7280"

    # ---------- masthead ----------
    d.rectangle([0, 0, W, 148], fill=NAVY)
    d.text((W // 2, 14), "THE SUNDAY LEDGER", font=font(BOLD, 30), fill=GOLD, anchor="ma")
    d.text((W // 2, 52), "SUNDAY 6 DECEMBER 2026", font=font(BOLD, 46), fill="white", anchor="ma")
    d.rectangle([28, 138, W - 28, 141], fill=GOLD)

    # ---------- subhead ----------
    d.text((W // 2, 160),
           "Nine stories  —  Hormuz  ·  Pakistan  ·  Gambia  ·  Texas  ·  Markets  ·  Sydney  ·  Abu Dhabi  ·  Gaia  ·  Papua",
           font=font(REG, 15), fill=GREY, anchor="ma")

    # ---------- lead story ----------
    LX0, LY0, LX1, LY1 = 28, 192, 996, 428
    d.rectangle([LX0, LY0, LX1, LY1], fill="white", outline="#D5D8DC", width=1)
    d.text((48, 204), "LEAD  ·  STRAIT OF HORMUZ", font=font(BOLD, 17), fill="#922B21")
    head = wrap(d, "FIVE TANKERS ABLAZE IN THE STRAIT OF HORMUZ", font(BOLD, 29), 590)
    hy = 232
    for ln in head:
        d.text((48, hy), ln, font=font(BOLD, 29), fill=INK)
        hy += 34
    body = ("Iran reports five oil tankers on fire in the strait, the world's "
            "busiest oil chokepoint. "
            "BACKGROUND — Fri 4 Dec: a US F-16 went down nearby; the pilot was "
            "rescued and the Pentagon is probing friendly fire.")
    bl = wrap(d, body, font(REG, 18), 590)
    by = hy + 8
    for ln in bl:
        d.text((48, by), ln, font=font(REG, 18), fill=GREY)
        by += 22
    d.text((48, LY1 - 24), "Source: Horizon / Apprised daily digests, 6 Dec 2026",
           font=font(REG, 14), fill=LGREY)

    # lead illustration: tanker on a burning sea (right panel)
    PX0, PY0, PX1, PY1 = 668, 192, 996, 428
    d.rectangle([PX0, PY0, PX1, PY1], fill="#16324F")
    d.rectangle([PX0, PY0, PX1, PY0 + 118], fill="#1E4A6E")  # dusk sky
    d.ellipse([PX0 + 230, PY0 + 22, PX0 + 272, PY0 + 64], fill="#F9E79F")  # low sun
    # sea
    d.rectangle([PX0, PY0 + 118, PX1, PY1], fill="#0F2B46")
    for wx in range(PX0 + 6, PX1 - 10, 34):
        d.arc([wx, PY0 + 190, wx + 30, PY0 + 202], 0, 180, fill="#5D8FB5", width=2)
        d.arc([wx + 12, PY0 + 212, wx + 42, PY0 + 224], 0, 180, fill="#5D8FB5", width=2)
    # tanker hull and deck
    d.polygon([(PX0 + 18, PY0 + 150), (PX0 + 310, PY0 + 150), (PX0 + 296, PY0 + 182),
               (PX0 + 34, PY0 + 182)], fill="#7B241C")
    d.rectangle([PX0 + 30, PY0 + 122, PX0 + 96, PY0 + 150], fill="#922B21")   # bridge tower
    d.rectangle([PX0 + 110, PY0 + 132, PX0 + 170, PY0 + 150], fill="#B9770E")  # containers
    d.rectangle([PX0 + 178, PY0 + 132, PX0 + 238, PY0 + 150], fill="#1E8449")
    d.rectangle([PX0 + 246, PY0 + 132, PX0 + 296, PY0 + 150], fill="#B9770E")
    # flames on deck
    for fx, fh in ((PX0 + 120, 46), (PX0 + 150, 62), (PX0 + 185, 50), (PX0 + 215, 58),
                   (PX0 + 250, 44), (PX0 + 280, 52)):
        d.polygon([(fx - 14, PY0 + 132), (fx, PY0 + 132 - fh), (fx + 14, PY0 + 132)],
                  fill="#F39C12")
        d.polygon([(fx - 7, PY0 + 132), (fx, PY0 + 132 - fh + 18), (fx + 7, PY0 + 132)],
                  fill="#FDEDEC")
    # smoke
    for sx, sy, sr in ((PX0 + 140, PY0 + 52, 14), (PX0 + 168, PY0 + 38, 18),
                       (PX0 + 200, PY0 + 46, 15), (PX0 + 232, PY0 + 34, 17)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill="#5D6D7E")

    def card(x, y, w, h, color, tag, head, body, source, body_size=16, body_gap=19):
        d.rectangle([x, y, x + w, y + h], fill="white", outline="#D5D8DC", width=1)
        d.rectangle([x, y, x + w, y + 30], fill=color)
        d.text((x + 12, y + 6), tag, font=font(BOLD, 15), fill="white")
        hl = wrap(d, head, font(BOLD, 21), w - 24)
        hy = y + 40
        for ln in hl[:2]:
            d.text((x + 12, hy), ln, font=font(BOLD, 21), fill=INK)
            hy += 25
        sl = wrap(d, body, font(REG, body_size), w - 24)
        sy = hy + 4
        for ln in sl[:3]:
            d.text((x + 12, sy), ln, font=font(REG, body_size), fill=GREY)
            sy += body_gap
        d.text((x + 12, y + h - 20), source, font=font(REG, 13), fill=LGREY)

    # ---------- mid grid: 2 x 2 ----------
    card(28, 442, 476, 172, "#922B21", "PAKISTAN",
         "EIGHT KILLED IN ATTACK ON REKO DIQ MINE",
         "Baloch militants stormed a camp at the copper-gold project in Balochistan "
         "on Friday night. Eight hostages were killed, officials said.",
         "Jist Feed / Horizon, 6 Dec 2026")
    card(532, 442, 476, 172, "#1E8449", "GAMBIA",
         "BARROW LEADS EARLY COUNT AS MARBLES DECIDE",
         "With 18.87% counted by 03:00 GMT, Barrow leads on 49.04% in Gambia's "
         "marble-ballot vote. Darboe trails on 29.81%; the result is due today.",
         "Lone Star Post / Wikipedia, 6 Dec 2026")
    card(28, 628, 476, 172, "#2C3E50", "UNITED STATES",
         "FIRST MILITARY EXECUTION IN 65 YEARS",
         "Nidal Hasan, the 2009 Fort Hood gunman who killed 13, was executed by "
         "firing squad in Texas on Saturday — the first since 1961.",
         "Axios / Horizon, 6 Dec 2026")
    card(532, 628, 476, 172, "#7D6608", "MARKETS",
         "TECH ROUT: MICROSOFT'S WORST WEEK SINCE 2020",
         "S&P 500 -1.47%, Nasdaq -2.37%. Microsoft sank 9%; Nvidia delayed its "
         "quarterly filing. Bitcoin fell below $42,000, a three-year low.",
         "Daily Investor / Horizon, 6 Dec 2026")

    # ---------- bottom row: 3 small cards ----------
    card(28, 814, 312, 158, "#1F618D", "AUSTRALIA",
         "UNDER-16 SOCIAL BAN BITES",
         "The under-16 ban has hit 1.5 million accounts.",
         "Horizon, 6 Dec 2026", body_size=15, body_gap=18)
    card(356, 814, 312, 158, "#6C3483", "SPORT",
         "HADJAR ON POLE FOR FINALE",
         "Hadjar on pole for the Abu Dhabi GP; Antonelli already champion.",
         "RNT Motorsports, 6 Dec 2026", body_size=15, body_gap=18)
    card(684, 814, 312, 158, "#117A65", "SCIENCE",
         "GAIA MAPS TWO BILLION STARS",
         "Gaia released half its 11-year dataset, mapping two billion stars.",
         "IQMIA, 6 Dec 2026", body_size=15, body_gap=18)

    # ---------- footer ----------
    d.text((W // 2, 984),
           "ALSO TODAY:  Indonesia — Papua death toll rises to 62  ·  Barca beat Celta 4-1  ·  Ukraine: twelve dead in Russian attacks",
           font=font(REG, 15), fill=INK, anchor="ma")
    d.text((W // 2, 1006),
           "Every story above was reported on Sunday 6 December 2026; Friday events are labelled BACKGROUND.",
           font=font(REG, 14), fill=LGREY, anchor="ma")
    return img


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/output"
    os.makedirs(out_dir, exist_ok=True)  # guard: create the output dir if missing
    img = build()
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, "PNG", optimize=True)
    print("saved", out_path, os.path.getsize(out_path), "bytes")
    print("size", img.size)


if __name__ == "__main__":
    main()

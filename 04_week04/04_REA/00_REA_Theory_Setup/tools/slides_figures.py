#!/usr/bin/env python3
"""ภาพใหม่ของสไลด์บทที่ 0 (Week 04 · ทฤษฎี REA + ติดตั้งและลองใช้)

FIGS   = ภาพอธิบายแบบการ์ตูน 4:3 (บทนี้มี 1 ภาพ: แผนของบทที่ 0)
PHOTOS = ภาพถ่าย / 3D render 16:9 สำหรับหน้าปก หน้าตัวเลขใหญ่ และหน้าคั่น
"""
import os, sys

SETTING = "a modern Thai university computer lab and developer workstation"

FIGS = [
    {
        "img": "n01-chapter-map",
        "title": "แผนของบท: ทฤษฎี 10 หัวข้อ แล้วลงมือ LAB 1 ด้วย 3 พรอมต์",
        "banner": "แผนของบทที่ 0",
        "labels": [
            "1 ทฤษฎีพื้นฐาน",
            "T1 ถึง T5",
            "2 MCP และ REA",
            "T6 ถึง T10",
            "3 ลงมือทำ LAB 1",
            "ติดตั้ง แล้วทดสอบ",
            "ต่อไป: บทที่ 1 สืบ Google Flights",
        ],
        "scene": (
            "Three rounded panels arranged left to right, connected by two bold blue arrows pointing right. "
            "Panel 1 (left, light blue): a curious student holding a magnifying glass in front of a simple browser window, "
            "with a slice of cake on a small plate beside it; heading label '1 ทฤษฎีพื้นฐาน' and a small pill label 'T1 ถึง T5'. "
            "Panel 2 (middle, light green): the white-and-blue robot plugging one cable into an orange toolbox, next to a browser "
            "window with an open door; heading label '2 MCP และ REA' and a small pill label 'T6 ถึง T10'. "
            "Panel 3 (right, warm peach): the student and the robot together at one laptop, with a simple book icon on the laptop "
            "screen; heading label '3 ลงมือทำ LAB 1' and a small pill label 'ติดตั้ง แล้วทดสอบ'. "
            "At the bottom, one full-width rounded navy-blue ribbon with white text: 'ต่อไป: บทที่ 1 สืบ Google Flights'."
        ),
        "steps": [
            "**ทฤษฎีพื้นฐาน (T1–T5):** Reverse Engineering คืออะไร บนเว็บดูอะไรได้และไม่ได้ และดูได้กี่แบบ",
            "**MCP และ REA (T6–T10):** เครื่องมือเสียบเข้า AI agent อย่างไร ในกล่อง REA มีอะไร และ Chrome พอร์ต 9222",
            "**ลงมือทำ LAB 1:** พรอมต์ ① ติดตั้ง REA (ประมาณ 6 นาที) แล้วพรอมต์ ② และ ③ ให้ `yolo1` สืบเว็บฝึกหัดและ Google Flights (ประมาณเว็บละ 2–3 นาที)",
        ],
    },
]

PHOTOS = [
    {
        "img": "cover",
        "scene": (
            "A modern software developer workstation at night in a quiet studio; on the right half of the frame, "
            "a sleek open laptop whose screen shows only soft out-of-focus cyan and warm amber bokeh light, "
            "a clear glass magnifying lens resting on the dark desk in front of it, and thin glowing fiber-optic "
            "light trails running from the lens toward the screen. The laptop keyboard is in deep shadow with plain blank keys."
        ),
    },
    {
        "img": "h01-overview",
        "scene": (
            "Cinematic 3D render: on the right 55% of the frame, on a dark matte slate surface, one small brushed-metal "
            "connector hub with a single port on its front, from which ten thin glowing cables (five cyan, five warm orange) "
            "fan out smoothly to the right and end at a stack of three plain frosted-glass rectangular panes standing upright."
        ),
    },
    {
        "img": "s01-theory",
        "scene": (
            "An evening restaurant interior; on the right half of the frame, a single plated dish freshly served on a dark "
            "wooden table under a warm pendant lamp, sharply in focus, and behind it, softly out of focus, a closed plain "
            "kitchen door with a thin line of bright cyan-white light escaping underneath."
        ),
    },
    {
        "img": "s02-lab1",
        "scene": (
            "On the right half of the frame, seen from behind and in soft shadow, a fictional adult software engineer sitting "
            "in front of a wide glowing display showing only completely blurred abstract teal and orange horizontal light streaks; "
            "on the desk at the far right edge, a neat stack of translucent softly glowing cubes."
        ),
    },
    {
        "img": "s03-closing",
        "scene": (
            "On the right half of the frame, a minimalist dark workstation beside a tall window at early dawn; warm golden-orange "
            "sunrise light meets cool cyan interior light across a closed sleek laptop with a plain unmarked lid and a plain ceramic cup."
        ),
    },
]

CARTOON = """Generate ONE flat cartoon infographic illustration in landscape 4:3 (1448x1086) and save it as a PNG file at exactly this path:
{out}/{img}.png

First open and look at these reference images, then match their illustration style exactly (warm off-white cream background, crisp dark navy outlines, soft pastel rounded panels, bold rounded Thai lettering, numbered circular badges, friendly fictional cartoon student characters, and one small cute white-and-blue robot):
{refs}

Title banner text at the top (exact): {banner}

Scene: {scene}

Text labels to place in the picture, each next to the element it names (exact text, one label per line below):
{labels}

Strict rules:
- Write every label EXACTLY as given, character by character, with correct Thai vowels and tone marks.
- Do NOT add any other words, captions, numbers, logos, watermarks, charts, bars, or gauges.
- For labels starting with a number ("1 ...", "2 ...", "3 ..."), draw that number ONLY inside the circular badge and do not repeat it next to the badge.
- Do not run any git command.
"""

PHOTO = """Generate ONE photorealistic cinematic image in landscape 16:9 (1920x1080) and save it as a PNG file at exactly this path:
{out}/{img}.png

Scene: {scene}

Requirements:
- Cinematic dark moody lighting, high contrast, accent colors cyan, orange, and warm gold, shallow depth of field.
- Keep the left 45% of the frame very dark, calm, and empty so white slide text reads cleanly on the left; keep the subject on the right half.
- NO readable text, NO letters, NO numbers, NO keycap legends, NO logos, NO signs, NO watermarks, and NO charts, bars, or gauges.
- Do not run any git command.
"""

if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1]).replace("\\", "/")
    refs = [os.path.abspath(p).replace("\\", "/") for p in sys.argv[2:]]
    if not refs:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        refs = [os.path.join(root, "img", n).replace("\\", "/") for n in ("lab1-t01-problem.png", "lab1-t08b-rea-path.png")]
    os.makedirs(out, exist_ok=True)
    for f in FIGS:
        open(os.path.join(out, f["img"] + ".txt"), "w", encoding="utf-8").write(CARTOON.format(
            out=out, img=f["img"], refs="\n".join(refs), banner=f.get("banner", f["title"]),
            scene=f["scene"], labels="\n".join(f["labels"])))
    for f in PHOTOS:
        open(os.path.join(out, f["img"] + ".txt"), "w", encoding="utf-8").write(PHOTO.format(
            out=out, img=f["img"], scene=f["scene"]))
    print("%d พรอมต์ -> %s" % (len(FIGS) + len(PHOTOS), out))

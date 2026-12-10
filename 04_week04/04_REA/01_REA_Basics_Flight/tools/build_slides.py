#!/usr/bin/env python3
"""สร้างสไลด์ 01_REA_Basics_Flight_Slides.html ของ Week 04 · บทที่ 1 · ใช้ REA สืบ Google Flights แล้วสร้างแอปจองตั๋วของเราเอง

  cd 04_REA/01_REA_Basics_Flight && python3 tools/build_slides.py

ที่มาของเนื้อหา
- ตาราง ข้อสังเกต ตัวเลข โค้ด สมการ และพรอมต์: อ่านจาก README.md ตอนสร้าง (พรอมต์ตรงตัวอักษร)
- เครื่องมือเรนเดอร์: tools/slides_engine.py (สำเนาจากบทที่ 0 โดยไม่แก้ไข)
"""
import os, re, struct, sys

# ใช้แคช KaTeX ที่มีอยู่บนเครื่องหากโฟลเดอร์โฮมปัจจุบันยังไม่ได้ติดตั้ง
if not os.environ.get("README_SLIDES_KATEX"):
    _home_katex = os.path.join(os.path.expanduser("~"), ".cache", "readme-slides", "node_modules", "katex", "dist", "katex.min.js")
    _root_katex = "/root/.cache/readme-slides/node_modules/katex/dist/katex.min.js"
    if not os.path.exists(_home_katex) and os.path.exists(_root_katex):
        os.environ["README_SLIDES_KATEX"] = "/root/.cache/readme-slides"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slides_engine as E
from slides_engine import (md, plain, sec, walk, table, codes, para, eye, CTX, add, note, explain, tbl, code)

S = E.slide
SECS = E.load(
    "README.md",
    transform=lambda t: re.sub(r"<details>\s*\n\s*<summary>", "<details><summary>", t),
    latex=True,
)
OUT = "01_REA_Basics_Flight_Slides.html"
TITLE = SECS[0]["text"]


def ptext(b):
    """รวมข้อความทุกบรรทัดของย่อหน้าใน README"""
    return " ".join(b["lines"])


def strip_mark(s, mark):
    return s[len(mark):].strip() if s.startswith(mark) else s


def eye_items(prefix):
    """ดึงรายการ bullet ใต้หัวข้อ 👀 สังเกต ของหัวข้อ prefix"""
    eye(prefix)
    blocks = sec(prefix)
    for k, b in enumerate(blocks):
        if b["t"] == "p" and b["lines"][0].startswith("👀"):
            if k + 1 < len(blocks) and blocks[k + 1]["t"] == "ul":
                return blocks[k + 1]["items"]
    return []


def must_re(pat, text, group=1):
    m = re.search(pat, text)
    if not m:
        raise ValueError("ไม่พบรูปแบบ %r ใน %r" % (pat, text[:160]))
    return m.group(group)


def hi_tbl(title, t, hi_rows=(), pre="", post="", tag="ตารางหลัก"):
    """ตารางหลักจาก README พร้อมเน้นบางแถวด้วยพื้นสีส้มอ่อน"""
    h = E.table_html(t)
    h = re.sub(r"(?<![*\w])\*([^*<>]+?)\*(?![*\w])", lambda m: "<em>%s</em>" % m.group(1), h)
    if hi_rows:
        hi = set(hi_rows)
        head, body = h.split("<tbody>", 1)
        tbody, tail = body.split("</tbody>", 1)
        idx = [0]

        def mark_tr(m):
            i = idx[0]
            idx[0] += 1
            tr = m.group(0)
            if i in hi:
                tr = re.sub(r"<td\b", '<td style="background:var(--orange-soft)"', tr)
            return tr

        tbody = re.sub(r"<tr>.*?</tr>", mark_tr, tbody, flags=re.S)
        h = head + "<tbody>" + tbody + "</tbody>" + tail
    return S(title, pre + h + post, tag=tag)


def gif_size(src):
    """อ่านความกว้าง × ความสูงจริงจากหัวไฟล์ GIF (ไบต์ 6–10 แบบ little-endian)"""
    p = os.path.join(E.ROOT, src)
    with open(p, "rb") as f:
        d = f.read(10)
    if len(d) >= 10 and d[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", d[6:10])
    return E.img_size(src)


def explain_gif(title, src, steps, post=""):
    """เหมือน explain() แต่แก้ width/height ของแท็ก <img> ให้ตรงขนาดจริงของไฟล์ GIF (ไม่แตะ engine)"""
    sl = explain(title, src, steps, post=post)
    w, h = gif_size(src)
    sl["body"] = sl["body"].replace('width="1600" height="900"', 'width="%d" height="%d"' % (w, h), 1)
    return sl


def build():
    # ==================================================================
    # ดึงข้อมูล ตาราง โค้ด และตัวเลขจริงจาก README.md
    # ==================================================================
    # 5 ขั้น
    t_pipe = table("🧭 5 ขั้น", "ขั้น")
    dur_l2 = t_pipe["rows"][0][4]
    dur_l3 = t_pipe["rows"][1][4]
    dur_l4 = t_pipe["rows"][2][4]
    dur_l5 = t_pipe["rows"][3][4]
    dur_l6 = t_pipe["rows"][4][4]

    # LAB 2
    t_l2_terms = table("LAB 2", "ศัพท์")
    t_l2_res = table("LAB 2", "Target ID")
    p_l2_res = ptext(para("LAB 2", "✅"))
    chrome_ver = must_re(r"(HeadlessChrome \d+\s*\(CDP [\d.]+\))", p_l2_res)

    # LAB 3
    t_l3_files = table("LAB 3", "ไฟล์")
    t_l3_flights = table("LAB 3", "ข้อ")
    t_l3_tech = next(
        b for b in walk(sec("LAB 3"))
        if b["t"] == "table" and len(b["head"]) == 2 and plain(b["head"][1]) == "สถานะ"
    )
    n_flights = must_re(r"\*\*(\d+)\s*ใบ\*\*", t_l3_files["rows"][0][1])
    vp_size = must_re(r"(\d+×\d+)", t_l3_files["rows"][2][1])
    p_min = t_l3_flights["rows"][0][6]
    p_max = must_re(r"ถึง\s*([\d,]+)", t_l3_flights["rows"][3][6])
    p_zipair = t_l3_flights["rows"][2][6]

    # LAB 4
    t_l4_fw = table("LAB 4", "ข้อสรุป")
    t_l4_data = table("LAB 4", "เรื่อง")
    t_l4_fail = [b for b in walk(sec("LAB 4")) if b["t"] == "table" and plain(b["head"][0]) == "เรื่อง"][1]
    n_sc_ok = must_re(r"(\d+)\s*สคริปต์", t_l4_fail["rows"][3][1])
    n_sc_skip = must_re(r"อีก\s*(\d+)", t_l4_fail["rows"][3][1])
    n_sorts = must_re(r"(\d+)\s*โหมดเรียง", t_l4_data["rows"][2][0])
    dur_flight_min = must_re(r"`(\d+)`\s*นาที", t_l4_data["rows"][0][0])

    # พักอ่าน JSON
    t_json_over = table("📦 พักอ่าน", "ไฟล์")
    sz_snap = t_json_over["rows"][0][3]
    sz_ui = t_json_over["rows"][1][3]
    sz_code = t_json_over["rows"][2][3]
    t_ui_other = table("📄 ไฟล์ 2", "กลุ่ม")
    n_ui_lim = must_re(r"(\d+)\s*ข้อ", t_ui_other["rows"][5][2])

    # LAB 5
    p_l5_res = ptext(para("LAB 5", "✅"))
    code_l5_build = must_re(r"`(STM-[A-Z0-9]+)`", p_l5_res)
    p_l5_win = ptext(para("LAB 5", "บน Windows"))
    dur_win_build = must_re(r"\*\*([^*]+)\*\*", p_l5_win)
    t_l5_e2e = table("LAB 5", "เคส")
    code_l5_e2e = must_re(r"`(STM-[A-Z0-9]+)`", t_l5_e2e["rows"][3][2])

    # LAB 6
    t_l6_res = table("6.2", "เวอร์ชัน")
    v1_l6_acc = plain(t_l6_res["rows"][0][1])
    v1_l6_diff = plain(t_l6_res["rows"][0][2])
    v1_l6_str = plain(t_l6_res["rows"][0][3])
    v1_l6_vis = plain(t_l6_res["rows"][0][4])
    v1_l6_cnt = plain(t_l6_res["rows"][0][5])
    v1_ch3_vis = plain(t_l6_res["rows"][1][4])
    vis_delta_pts = must_re(r"ต่าง\s*([\d.]+)\s*จุด", t_l6_res["rows"][2][4])

    p_l6_pixels = ptext(para("ทำไมรอบนี้ต่างจากบทที่ 3", "ต่างกันแค่"))
    px_diff_runs = must_re(r"\*\*([\d,]+)\s*พิกเซล\*\*", p_l6_pixels)
    t_l6_why = table("6.2", "ไม้บรรทัด")
    px_v1_diff = must_re(r"([\d,]+)\s*จาก", t_l6_why["rows"][3][2])
    px_total = must_re(r"จาก\s*([\d,]+)", t_l6_why["rows"][3][2])

    # ไม้บรรทัด 5 อัน
    t_v1_v4 = table("📋 ตารางผลทดสอบ", "เวอร์ชัน")
    n_google_flights = must_re(r"(\d+)\s*ใบ", ptext(para("⑤ เที่ยวบิน", "นับเที่ยวบิน")))
    t_r2_all = table("② differential", "สถานการณ์")
    t_r2_part1 = {
        "head": t_r2_all["head"],
        "rows": [r for r in t_r2_all["rows"] if plain(r[0]).startswith(("S1", "S2", "S4"))],
    }
    t_r2_part2 = {
        "head": t_r2_all["head"],
        "rows": [r for r in t_r2_all["rows"] if not plain(r[0]).startswith(("S1", "S2", "S4"))],
    }
    t_r3_steps = table("③ โครงสร้างหน้า", "ขั้น")
    yaml_aria = codes("③ โครงสร้างหน้า", "yaml")[0]["text"]
    t_gap = table("สรุป: v1", "v1")
    pkill_cmd = codes("🔁 รันซ้ำ", "bash")[0]["text"]

    # ==================================================================
    # 1 · เริ่มต้น (หน้า 1–2)
    # ==================================================================
    CTX.update(kicker="", group="เริ่มต้น")
    # หน้า 1: ปก
    add(E.cover(
        TITLE,
        "อ่านอย่างเดียว 3 ขั้น แล้วสร้างแอปจองตั๋ว SkyThai Mini และวัดความเหมือนด้วยไม้บรรทัด 5 อัน",
        "images/slides/cover.jpg",
        small="Week 04 · บทที่ 1",
    ))

    # หน้า 2: 5 ขั้นโคลน Google Flights (+ คำถามหัวใจจากหน้าเดิม 2)
    CTX["kicker"] = "ภาพรวมของบท · 5 ขั้นโคลน Google Flights"
    add(explain(
        "5 ขั้นโคลน Google Flights: อ่านอย่างเดียว 3 ขั้น แล้วสร้างและวัดผล",
        "img/lab1-pipeline.png",
        [
            "**คำถามของบท:** ไม่มีโค้ดต้นฉบับของ Google Flights แล้วจะสืบและสร้างแอปจองตั๋วของเราเองได้อย่างไร",
            "**ขั้น 1–3 อ่านอย่างเดียว (ไม่คลิก ไม่ล็อกอิน):** LAB 2 เชื่อมต่อ (%s) · LAB 3 สำรวจหน้าจอ (%s) · LAB 4 วิเคราะห์ JavaScript (%s)" % (dur_l2, dur_l3, dur_l4),
            "**ขั้น 4 สร้างโคลน (LAB 5 · %s):** นำหลักฐาน 3 ไฟล์มาสร้าง SkyThai Mini (Next.js + PostgreSQL) เปิดที่พอร์ต 5081" % dur_l5,
            "**ขั้น 5 วัดความเหมือน (LAB 6 · %s):** เทียบกับต้นฉบับด้วยไม้บรรทัด 5 อันชุดเดียวกับบทที่ 3–4" % dur_l6,
            "**ส่งต่อเป็นไฟล์:** ทุกขั้นเก็บผลใน `/workspace/rea-flight` จึงไม่ต้องกลับไปเปิด Google ซ้ำ",
        ],
    ))

    # ==================================================================
    # 2 · LAB 2 · ขั้น 1 เชื่อมต่อ (หน้า 3–5)
    # ==================================================================
    CTX.update(kicker="LAB 2 · ขั้น 1 เชื่อมต่อ", group="LAB 2 · ขั้น 1 เชื่อมต่อ")
    # หน้า 3: แนวคิด CDP 9222 (ภาพ T10 จากบทที่ 0)
    add(explain(
        "LAB 2 เปิด Chrome แบบ headless ผ่าน CDP พอร์ต 9222 เพื่อทดสอบเชื่อมต่อ",
        "images/slides/lab1-04-cdp-9222.png",
        [
            "**ก่อนเริ่ม:** ทำบทที่ 0 (ติดตั้ง REA) ให้เสร็จก่อน · บทนี้ **อ่านอย่างเดียว** ไม่คลิก ไม่ล็อกอิน เจอ CAPTCHA ให้หยุด",
            "**`%s`:** %s" % (plain(t_l2_terms["rows"][0][0]), t_l2_terms["rows"][0][1]),
            "**`%s`:** %s" % (plain(t_l2_terms["rows"][1][0]), t_l2_terms["rows"][1][1]),
            "**`%s`:** %s" % (plain(t_l2_terms["rows"][2][0]), t_l2_terms["rows"][2][1]),
        ],
    ))

    # หน้า 4: พรอมต์ LAB 2
    add(E.prompt_slides(
        E.prompt_code("LAB 2", k=0, how="วางใน Claude Code Desktop แล้วรอผล"),
        CTX["kicker"],
        "LAB 2 เชื่อมต่อ Chrome พอร์ต 9222 หาแท็บ Google Flights",
    ))

    # หน้า 5: ผลจริง LAB 2 (ตารางหลัก)
    add(tbl(
        "ผลจริง LAB 2: yolo1 เชื่อมต่อได้ใน %s โดยไม่แตะเนื้อหา" % dur_l2,
        t_l2_res,
        post=note("เบราว์เซอร์ **%s** · CDP เห็น target แบบ `page` 1 แท็บ และอื่น ๆ 3 ตัว · `yolo1` ตอบค่า `attached` ว่า **ไม่ทราบ** แทนการเดา" % chrome_ver),
        tag="รันจริง · %s" % dur_l2,
    ))

    # ==================================================================
    # 3 · LAB 3 · ขั้น 2 สำรวจหน้าจอ (หน้า 6–10)
    # ==================================================================
    CTX.update(kicker="LAB 3 · ขั้น 2 สำรวจหน้าจอ", group="LAB 3 · ขั้น 2 สำรวจหน้าจอ")
    # หน้า 6: เส้นทางคำสั่ง LAB 3 (ภาพ T8 จากบทที่ 0)
    add(explain(
        "LAB 3 สำรวจหน้าจอแบบอ่านอย่างเดียว แล้วเก็บผลเป็นหลักฐาน 4 ไฟล์",
        "images/slides/lab1-t08b-rea-path.png",
        [
            "**เครื่องมือ 3 ตัวที่ `yolo1` เลือกเอง:** `list_browser_targets` → `inspect_web_page` → `capture_web_screenshot`",
            "**ไฟล์หลักฐานข้อมูล:** `flights-snapshot.json` (เที่ยวบิน %s ใบ) และ `evidence/ui-evidence.json` (โครงสร้างหน้า + sha256)" % n_flights,
            "**ภาพและชุดหลักฐานดิบ:** `evidence/viewport.png` (ขนาด %s) และ `evidence/rea-evidence-bundle.json`" % vp_size,
            "**กติกาอ่านอย่างเดียว:** ไม่คลิก ไม่พิมพ์ ไม่เลื่อนหน้า และไม่รัน JavaScript บนหน้าเว็บ",
        ],
    ))

    # หน้า 7: พรอมต์ LAB 3
    add(E.prompt_slides(
        E.prompt_code("LAB 3", k=0, how="วางใน Claude Code Desktop แล้วรอผล"),
        CTX["kicker"],
        "LAB 3 สำรวจโครงสร้างหน้าจอและเก็บเที่ยวบิน (อ่านอย่างเดียว)",
    ))

    # หน้า 8: ผลจริง LAB 3 ภาพหน้าจอ
    add(explain(
        "ผลจริง LAB 3: เก็บโครงสร้างหน้าและเที่ยวบิน %s ใบใน %s" % (n_flights, dur_l3),
        "_solution/run/evidence/viewport.png",
        [
            "**ตัวเลือกทริปและช่องค้นหา:** เที่ยวเดียว 1 คน ชั้นประหยัด · กรุงเทพมหานคร → โตเกียว วันที่อาทิตย์ 15 พ.ย. พร้อมปุ่มสลับ ⇄",
            "**ตัวกรองและแถบเรียง:** ตัวกรอง 9 ปุ่ม · แท็บ \"ดีที่สุด\" ถูกเลือก · \"ถูกที่สุด\" เริ่มต้น **฿%s** · ป๊อปอัป 13 พ.ย. ฿5,255" % p_min,
            "**ไม่เลือกเชื่อข้างเดียว:** สวิตช์ติดตามราคา accessibility tree บอก `checked` แต่ภาพดูเหมือนปิด จึงลงสถานะ **ไม่สรุป (ข้อมูลขัดกัน)**",
            "**ขอบเขตการเก็บ:** เที่ยวบินหลังปุ่ม \"ดูเที่ยวบินเพิ่มเติม\" **ไม่รวม** เพราะห้ามคลิก (coverage ไม่ครบไม่ได้แปลว่าไม่มี)",
        ],
    ))

    # หน้า 9: เที่ยวบิน 22 ใบ (ตารางหลัก)
    add(tbl(
        "เที่ยวบิน %s ใบราคา %s–%s บาท โดย 3 ใบแรกอ่านรหัสจากภาพ" % (n_flights, p_min, p_max),
        t_l3_flights,
        post=note("รหัส IATA ไม่มีใน accessibility tree · 3 ใบแรกอ่านจากภาพ ที่เหลือแปลงจากชื่อสนามบินเป็น **การอนุมาน** (`iata_basis`) · **หน้า Google เปลี่ยนได้ทุกวัน** ผลของผู้เรียนจะไม่ตรงกับตารางนี้ ให้เทียบ **โครงสร้าง** ไม่ใช่ตัวเลข"),
        tag="flights-snapshot.json · %s ใบ" % n_flights,
    ))

    # หน้า 10: เทคโนโลยี ยืนยันแล้วกับเดา (hi_tbl)
    add(hi_tbl(
        "หลักฐานหน้าจอยืนยันชื่อส่วนหน้าเว็บได้ แต่ Wiz ยังเป็นแค่การเดา",
        t_l3_tech,
        hi_rows=(2, 3, 4),
        post=note("ไม่มีข้อมูล network เพราะเริ่มสังเกตหลังหน้าโหลดเสร็จ และ **script จากโดเมนอื่น 22 ตัวถูกกรองออก** ตามนโยบายความปลอดภัยของ REA"),
        tag="ui-evidence.json · ยืนยันแล้ว vs เดา",
    ))

    # ==================================================================
    # 4 · LAB 4 · ขั้น 3 วิเคราะห์ JavaScript (หน้า 11–14)
    # ==================================================================
    CTX.update(kicker="LAB 4 · ขั้น 3 วิเคราะห์ JavaScript", group="LAB 4 · ขั้น 3 วิเคราะห์ JavaScript")
    # หน้า 11: วงถามต่อ LAB 4 (ภาพ T9 จากบทที่ 0)
    add(explain(
        "LAB 4 อ่าน JavaScript โดยไม่รัน และวนถามต่อเมื่อข้อมูลรอบแรกไม่พอ",
        "images/slides/lab1-05-investigation-loop.png",
        [
            "**อ่านเป็นข้อความ ไม่รันโค้ด:** ตอบ 4 คำถาม (framework · โมดูล · ข้อมูล 1 ใบและการเรียง · แนวทางสร้างแอป)",
            "**รอบแรกข้อมูลไม่พอ:** `analyze_web_bundle` ได้แค่ 26 inline scripts และระบุ framework ไม่ได้",
            "**วงถามต่อ (T9) เกิดขึ้นจริง:** `yolo1` เปลี่ยนไปใช้ `export-web-scripts` แล้วเขียน Python ค้นเองจนเจอข้อมูลใน `ds:1`",
            "**แยกป้าย 3 สถานะ:** ยืนยันแล้ว / อนุมาน / **ออกแบบเอง** เพื่อไม่สับสนระหว่างของ Google กับไอเดียของเรา",
        ],
    ))

    # หน้า 12: พรอมต์ LAB 4
    add(E.prompt_slides(
        E.prompt_code("LAB 4", k=0, how="วางใน Claude Code Desktop แล้วรอผล"),
        CTX["kicker"],
        "LAB 4 วิเคราะห์ JavaScript เพื่อตอบ 4 คำถาม (อ่านอย่างเดียว)",
    ))

    # หน้า 13: ผลจริง LAB 4 สร้างด้วยอะไร (hi_tbl)
    add(hi_tbl(
        "ผลจริง LAB 4 ใช้ %s ยืนยัน Wiz และข้อมูล %s ใบใน ds:1" % (dur_l4, n_flights),
        t_l4_fw,
        hi_rows=(1, 3),
        post=note("**\"Wiz\" ขยับจาก เดา (LAB 3) → ยืนยันแล้ว (LAB 4)** เพราะมีหลักฐานจาก JS เพิ่ม · โมดูลที่ยืนยันแล้วคือ แถบเรียง `U5T3Ef` และต้นทาง/ปลายทาง `ZGTFnd`"),
        tag="code-analysis.json · %s" % dur_l4,
    ))

    # หน้า 14: ข้อมูล 1 ใบและการเรียง (hi_tbl)
    add(hi_tbl(
        "พบข้อมูลเที่ยวบินและ %s โหมดเรียง แต่สูตรถ่วงน้ำหนัก 'ดีที่สุด' ไม่ทราบ" % n_sorts,
        t_l4_data,
        hi_rows=(3, 5),
        post=note("**รายงานความล้มเหลวตรง ๆ ดีกว่าแอบเดา** เพราะเรารู้ว่าข้อสรุปไหนยังไม่ครบ · ระยะเวลาเก็บเป็น `%s` นาที ส่วนสูตร \"ดีที่สุด\" ต้อง **ออกแบบเอง**" % dur_flight_min),
        tag="code-analysis.json · ข้อมูลและการเรียง",
    ))

    # ==================================================================
    # 5 · พักอ่าน · ไฟล์หลักฐาน .json (หน้า 15–18)
    # ==================================================================
    CTX.update(kicker="พักอ่าน · ไฟล์หลักฐาน .json จาก LAB 3–4", group="พักอ่าน · ไฟล์หลักฐาน .json")
    # หน้า 15: ภาพรวม 3 ไฟล์ JSON (+ วิธีอ่าน JSON 30 วินาที)
    add(explain(
        "หลักฐาน JSON 3 ไฟล์คือสมุดจดที่ LAB 5 ใช้สร้างแอปโดยไม่เปิด Google ซ้ำ",
        "img/lab1-11-json-files.png",
        [
            "**อ่าน JSON ใน 30 วินาที:** `{ ... }` คือกล่องชื่อ:ค่า · `[ ... ]` คือรายการ · กล่องซ้อนกล่องได้ เช่น `departure.iata`",
            "**3 ไฟล์ตอบ 3 คำถาม:** `flights-snapshot.json` (%s) · `ui-evidence.json` (%s) · `code-analysis.json` (%s)" % (sz_snap, sz_ui, sz_code),
            "**โยงข้ามไฟล์ได้ 4 ทาง:** `evidence_id` · ลายนิ้วมือไฟล์ (sha256) · รหัสแท็บเดียวกัน · จำนวนเที่ยวบิน %s ใบตรงกัน" % n_flights,
            "**หลักที่ต้องจำ:** ทุกข้อสรุปมีป้ายสถานะ ที่มา และข้อจำกัด (**หาไม่เจอไม่ได้แปลว่าไม่มี**)",
        ],
    ))

    # หน้า 16: ไฟล์ 1 flights-snapshot.json
    add(explain(
        "flights-snapshot.json แยกหัวไฟล์กับเที่ยวบิน %s ใบ และแยก duration" % n_flights,
        "img/lab1-12-json-flights-snapshot.png",
        [
            "**ส่วนหัวไฟล์:** เก็บ `captured_at` (31 ต.ค. 2569 22:52 น.), `query`, `sort`, `count: %s` และ `notes` 3 ข้อเตือนไว้เอง" % n_flights,
            "**รายการ %s ใบ:** ยอดนิยม 3 · อื่น ๆ 19 · บินตรง 18 · แวะ 4 · ถึงวันถัดไป 10 · ราคา ฿%s–฿%s" % (n_flights, p_min, p_max),
            "**เก็บ `duration` แยกจากเวลาออก–ถึง:** เพราะเวลาประเทศไทยกับญี่ปุ่นต่างกัน 2 ชั่วโมง ลบตรง ๆ ไม่ได้",
            "**ตรวจย้อนได้:** ทุกใบมี `source.evidence_id` · LAB 5 คัดลอกไฟล์นี้ไปใส่ตาราง `flights` ใน PostgreSQL",
        ],
    ))

    # หน้า 17: ไฟล์ 2 ui-evidence.json
    add(explain(
        "ui-evidence.json แบ่งหน้าเว็บ 8 ส่วน พร้อมลายนิ้วมือและข้อจำกัด %s ข้อ" % n_ui_lim,
        "img/lab1-13-json-ui-evidence.png",
        [
            "**`ui_structure` 8 ส่วน:** `header`, `search_form` (6 ช่อง), `filters` (9 ปุ่ม), `sort`, `results`, `price_insights`, `popup`, `footer`",
            "**ใบเสร็จและลายนิ้วมือ:** มี `evidence_records` 3 ใบ และ sha256 ของ `viewport.png` กับ `flights-snapshot.json`",
            "**ร่องรอยเทคโนโลยี:** `jsname` 3,169 · `jsaction` 1,501 · `jscontroller` 943 · `C-WIZ` 5 · DOM 14,126 โหนด",
            "**`limitations` %s ข้อ:** บอกตรง ๆ ว่าไม่เห็น network ก่อนเชื่อม ภาพเห็นแค่ส่วนบน %s และเห็นรหัส IATA จากภาพแค่ 3 ใบแรก" % (n_ui_lim, vp_size),
        ],
    ))

    # หน้า 18: ไฟล์ 3 code-analysis.json (+ เนื้อหาที่ย้ายมาจากหน้าเดิม 16)
    add(explain(
        "code-analysis.json เรียงหลักฐาน 4 ชั้น และบันทึกความล้มเหลวตามจริง",
        "img/lab1-14-json-code-analysis.png",
        [
            "**`method` 8 ขั้น (ล้มเหลว 2 ครั้ง):** CLI `--allowed-origins` ส่งค่าผิดรูป และ `ugrep` ล้มกับไฟล์ที่บีบไว้ จึงเปลี่ยนไปใช้ Python",
            "**`coverage` ตรวจได้ %s สคริปต์:** จาก `gstatic` 22 และ inline 6 · อีก **%s สคริปต์** ไม่มี URL จึงไม่ได้ตรวจ และไม่มีโค้ดหน้าจอง" % (n_sc_ok, n_sc_skip),
            "**`findings` 4 ข้อ:** framework 7 ข้อ · โมดูล 8 ข้อ · โครงสร้างเที่ยวบินใน `ds:1` · บทเรียนสร้างแอป 9 ข้อ (`q4_build_your_own`)",
            "**`artifacts` และ `safety`:** อ้างไฟล์ดิบ 5 ไฟล์พร้อมลายนิ้วมือ และไม่พบข้อความสั่ง AI แอบแฝง (prompt injection)",
        ],
    ))

    # ==================================================================
    # 6 · LAB 5 · ขั้น 4 สร้างโคลน SkyThai Mini (หน้า 19–23)
    # ==================================================================
    CTX.update(kicker="LAB 5 · ขั้น 4 สร้างโคลน SkyThai Mini", group="LAB 5 · ขั้น 4 สร้างโคลน")
    # หน้า 19: ภาพรวมการสร้าง LAB 5 (ภาพใหม่ n01-lab5-build.png)
    add(explain(
        "LAB 5 ใช้หลักฐาน 3 ไฟล์สร้าง SkyThai Mini รันด้วย docker compose",
        "images/slides/n01-lab5-build.png",
        [
            "**เทคโนโลยี:** `yolo1` อ่านหลักฐาน 3 ไฟล์สร้างแอปด้วย Next.js (TypeScript) + PostgreSQL 16 เปิดที่พอร์ต 5081",
            "**สร้างภาพเอง ไม่ลอกแบรนด์:** `cyolo1` สร้าง `public/logo.png` และ `public/hero.png` ใหม่เอง ห้ามคัดลอกชื่อหรือโค้ด Google",
            "**2 service ใน `docker-compose.yml`:** `web` (Next.js พอร์ต 5081) และ `db` (`postgres:16-alpine` ใส่ข้อมูล %s ใบตอนเริ่ม)" % n_flights,
            "**บรรทัดสุดท้ายของพรอมต์:** เป็นงานของ Claude Code Desktop (`docker cp` แล้วรัน `docker compose` บน Windows) ไม่ใช่ของ `yolo1`",
        ],
    ))

    # หน้า 20: พรอมต์ LAB 5
    add(E.prompt_slides(
        E.prompt_code("LAB 5", k=0, how="วางใน Claude Code Desktop แล้วรอผล"),
        CTX["kicker"],
        "LAB 5 สร้างเว็บแอป SkyThai Mini และเปิดดูที่พอร์ต 5081",
    ))

    # หน้า 21: ผลจริง LAB 5 หน้าแรกจริง
    add(explain(
        "ผลจริง LAB 5: สร้าง SkyThai Mini ใน %s เปิดได้ที่พอร์ต 5081" % dur_l5,
        "img/real-skythai-mini-home.png",
        [
            "**build และจองจริงผ่าน:** บน Windows Docker Desktop build ใช้ **%s** · รอบสร้างแอปจองสำเร็จได้รหัส `%s`" % (dur_win_build, code_l5_build),
            "**ค่าเริ่มต้นต่างจาก Google โดยตั้งใจ:** แอปเราเรียงราคาถูกไปแพง ทำให้ ZIPAIR ฿%s ที่อยู่ 3 ใบบนของ Google มาอยู่ **อันดับ 7**" % p_zipair,
            "**ไม่แต่งข้อมูลเมื่อวันเปลี่ยน:** ถ่ายภาพวันที่ 1 พ.ย. (\"เดือนหน้า\" = 15 ธ.ค.) แต่ราคาเป็นของ 15 พ.ย. แอปจึงแจ้งความต่างในป้ายข้อมูลจำลองตรง ๆ",
            "**งานออกแบบของเราเอง:** โลโก้และแบนเนอร์ภูเขาไฟฟูจิสร้างโดย `cyolo1` ไม่มีชื่อหรือโลโก้ของ Google",
        ],
        post=note("ถ้าพอร์ต 5081 ชน ให้ดูว่าใครใช้พอร์ตด้วย `ss -ltnp` ก่อน · รอบจริงมี `http.server` ค้างอยู่ `yolo1` ใช้ 15081 ชั่วคราวโดยไม่ปิด process ที่ตัวเองไม่ได้เปิด"),
    ))

    # หน้า 22: การจองลงฐานข้อมูลจริง (C4.gif · ใช้รหัส STM-F5NP9B เท่านั้น)
    add(explain_gif(
        "การจองบันทึกลง PostgreSQL จริง รีโหลดหน้าใบจองแล้วข้อมูลยังอยู่",
        "_solution/e2e/media/C4.gif",
        [
            "**เลือกเที่ยวบิน:** เลือกเที่ยวบินราคา ฿%s จากรายการที่ดึงจากตาราง `flights` ใน PostgreSQL" % p_min,
            "**กรอกข้อมูลและตรวจสอบ:** กรอกชื่อ-นามสกุลและอีเมลใน `/book/[id]` (ฟอร์มว่างหรืออีเมลผิดจะแจ้งเตือน)",
            "**บันทึกลงฐานข้อมูลจริง:** ยืนยันแล้วบันทึกลงตาราง `bookings` ได้รหัสจอง `%s` (รอบทดสอบ Playwright)" % code_l5_e2e,
            "**รีโหลดแล้วข้อมูลยังอยู่:** เปิดหน้าสรุปใบจองซ้ำ ข้อมูลยังคงอยู่เพราะอ่านจากฐานข้อมูลจริง ไม่ใช่หน่วยความจำชั่วคราว",
        ],
    ))

    # หน้า 23: ผล Playwright playlist C1–C5 (ตารางหลัก)
    add(tbl(
        "SkyThai Mini ผ่านการทดสอบด้วย Playwright ครบ 5 จาก 5 กรณี",
        t_l5_e2e,
        post=note("`yolo1` ยืมแนวคิด 3 อย่างจาก Google: ระยะเวลาเป็นนาที · ตัวเลือกการเรียง · ตัวกรองบินตรง และใส่ `data-testid` ไว้ให้บทถัดไปเขียนเทสต์อัตโนมัติ"),
        tag="_solution/e2e/results.json · 5/5",
    ))

    # ==================================================================
    # 7 · LAB 6 · ขั้น 5 วัดความเหมือนด้วยไม้บรรทัด 5 อัน (หน้า 24–31)
    # ==================================================================
    CTX.update(kicker="LAB 6 · ขั้น 5 ไม้บรรทัด 5 อันก่อนวัดผล", group="LAB 6 · ไม้บรรทัด 5 อันและผลจริง")
    # หน้า 24: ภาพรวมไม้บรรทัด 5 อัน (+ เหตุผลเที่ยวบิน 22/300 ที่ย้ายจากหน้าเดิม 44)
    add(explain(
        "ผ่าน 5/5 แปลว่าแอปทำงานได้ แต่ LAB 6 ใช้ไม้บรรทัด 5 อันวัดความเหมือน",
        "img/lab6-01-five-rulers.png",
        [
            "**① `acceptance` 82 ข้อ:** ข้อสอบที่กรรมการอิสระ `cyolo1` ออกจากการสำรวจ Google Flights",
            "**② `differential` 8 สถานการณ์:** ทำโจทย์เดียวกันเทียบกับ \"Google แช่แข็ง\" ทีละใบ",
            "**③ โครงสร้างหน้า (`ariaSnapshot`) และ ④ `visual diff`:** วัดชิ้นส่วนหน้าเว็บและพิกเซลที่ต่าง (ต่ำคือเหมือน)",
            "**⑤ เที่ยวบิน:** v1 แสดงได้ %s จาก %s ใบ เพราะ `ds:1` มีแค่ %s ใบ อีก 278 ใบอยู่หลังปุ่มดูเพิ่มเติมที่บทนี้ห้ามคลิก" % (v1_l6_cnt, n_google_flights, v1_l6_cnt),
            "**กติกา LAB 6:** ห้ามต่ออินเทอร์เน็ตไป Google (ใช้เฉลยที่บันทึกไว้) ห้ามแก้เกณฑ์ของ test และห้ามแก้แอป",
        ],
    ))

    # หน้า 25: ไม้บรรทัดที่ 1 acceptance (B02.gif)
    add(explain_gif(
        "ไม้บรรทัดที่ 1 (acceptance 82 ข้อ): v1 ได้ %s เพราะไม่มีฟอร์มค้นหา" % v1_l6_acc,
        "_solution/measure/results/accept/gif/B02.gif",
        [
            "**ที่มาของข้อสอบ 82 ข้อ:** บทที่ 2 สำรวจได้ฟีเจอร์ 35 ข้อ + กฎ 31 ข้อ · บทที่ 3 เพิ่มจากข้อมูลเครือข่ายอีก 16 ข้อ",
            "**กรรมการอิสระ `cyolo1`:** อ่านเฉพาะ `EXPLORATION.md` ไม่อ่านโค้ดแอป และไม่ใช้ `data-testid` ใช้เฉพาะข้อความและปุ่มที่คนเห็น",
            "**เริ่มเหมือนผู้ใช้จริง:** ทุกข้อเปิดแอปแล้วกรอกค้นหาผ่านฟอร์มและปุ่มผู้โดยสารก่อนตรวจฟีเจอร์",
            "**ทำไม v1 ได้ %s:** ไม่มีฟอร์มค้นหา ทุกข้อจึงหมดเวลา `3500ms` ขณะรอปุ่มผู้โดยสาร (ขาดประตูหน้าบ้าน)" % v1_l6_acc,
        ],
    ))

    # หน้า 26: ไม้บรรทัดที่ 2 differential หน้า ก (S1, S2, S4)
    add(hi_tbl(
        "ไม้บรรทัดที่ 2 (1/2 · differential): S1, S2, S4 ทำได้แต่ผลไม่ตรงต้นฉบับ",
        t_r2_part1,
        hi_rows=(0,),
        post=note("**Google แช่แข็ง** = บทที่ 3 อัดคำขอลงไฟล์ **HAR** แล้วบทที่ 4 เล่นซ้ำแบบไม่ต่อเน็ตและหยุดนาฬิกา (ทดสอบ 3 รอบตรงกันทั้ง 3) · ต้องตรงจำนวน ราคา สายการบิน และเวลาออกทีละตำแหน่ง"),
        tag="differential · ทำได้แต่ไม่ตรง (3/8)",
    ))

    # หน้า 27: ไม้บรรทัดที่ 2 differential หน้า ข (S3, S5–S8)
    add(tbl(
        "ไม้บรรทัดที่ 2 (2/2 · differential): อีก 5 สถานการณ์ v1 ไม่มีฟีเจอร์",
        t_r2_part2,
        post=note("รวม 8 สถานการณ์ v1 ได้ **%s** (3 ข้อผลไม่ตรง + 5 ข้อไม่มีฟีเจอร์ เช่น ปุ่มดูเพิ่มเติม ตัวกรองสายการบิน/ราคา/เวลา และปุ่มรายละเอียด)" % v1_l6_diff),
        tag="differential · ไม่มีฟีเจอร์ (5/8)",
    ))

    # หน้า 28: ไม้บรรทัดที่ 3 โครงสร้างหน้า ariaSnapshot
    # ถ้ามีภาพ n02-structure-ruler.png ให้ใช้ explain() · ถ้าไม่มีให้ใช้การจัดวาง 2 คอลัมน์ (โค้ด YAML + 5 ขั้นตอนจาก README)
    if os.path.exists(os.path.join(E.ROOT, "images/slides/n02-structure-ruler.png")):
        add(explain(
            "ไม้บรรทัดที่ 3 (โครงสร้างหน้า ariaSnapshot): v1 ได้ %s มี 1 จาก 38 ชิ้น" % v1_l6_str,
            "images/slides/n02-structure-ruler.png",
            [
                "**เปรียบเหมือนเทียบรายการชิ้นส่วนเฟอร์นิเจอร์:** ไม่สนสี สนแค่มีลิ้นชัก มือจับ และขาครบไหม",
                "**`ariaSnapshot`:** อ่านหน้าเว็บเป็นรายการบทบาทและชื่อ (เช่นปุ่มสลับต้นทาง แท็บถูกที่สุด) แล้วตัดส่วนแบรนด์ออก",
                "**2 คะแนนเฉลี่ยกัน:** Jaccard (ชิ้นที่เหมือนกันหารทั้งหมด) เฉลี่ยกับเช็กลิสต์ชิ้นสำคัญ 38 อย่าง",
                "**ทำไม v1 ได้ %s:** Jaccard 5.0%% และมีชิ้นสำคัญแค่ **1 จาก 38** (มีแค่รายการเที่ยวบิน ขาดฟอร์มค้นหา ตัวกรอง 9 ปุ่ม และแท็บ)" % v1_l6_str,
            ],
        ))
    else:
        r3_steps_html = "".join(
            '<div class="stp"><span class="n">%d</span><span><b>%s:</b> %s</span></div>'
            % (k + 1, md(re.sub(r"^\d+\.\s*", "", r[0])), md(r[1]))
            for k, r in enumerate(t_r3_steps["rows"])
        )
        r3_left = (
            '<div class="col">'
            '<h3 class="lead">ตัวอย่าง <code>ariaSnapshot</code><span> จาก Playwright (บทบาท + ชื่อ)</span></h3>'
            + E.pre_html(yaml_aria, "yaml")
            + note("เปรียบเหมือนเทียบ **รายการชิ้นส่วนของเฟอร์นิเจอร์ 2 ตัว** ไม่สนสี สนแค่มีลิ้นชัก มือจับ และขาครบไหม", kind="info")
            + note("v1 ได้ **%s** = เฉลี่ย Jaccard **5.0%%** กับชิ้นสำคัญ **1 จาก 38** (มีแค่รายการเที่ยวบิน ขาดฟอร์มค้นหา ตัวกรอง 9 ปุ่ม แท็บ และปุ่มดูเพิ่มเติม)" % v1_l6_str, kind="eye", label="ผลของ v1")
            + "</div>"
        )
        r3_right = (
            '<div class="col">'
            '<h3 class="lead">ขั้นตอนการวัด 5 ขั้น</h3>'
            '<div class="side">%s</div>'
            "</div>" % r3_steps_html
        )
        add(S(
            "ไม้บรรทัดที่ 3 (โครงสร้างหน้า ariaSnapshot): v1 ได้ %s มี 1 จาก 38 ชิ้น" % v1_l6_str,
            '<div class="cols">%s%s</div>' % (r3_left, r3_right),
            tag="ariaSnapshot · Jaccard + 38 ชิ้น",
            maxfs=1.25,
        ))

    # หน้า 29: ไม้บรรทัดที่ 4 เกมจับผิดภาพ 4 ขั้น
    add(explain(
        "ไม้บรรทัดที่ 4 (visual diff): เกมจับผิดภาพ 4 ขั้น ให้คอมพิวเตอร์นับพิกเซล",
        "img/lab6-02-vdiff-game.png",
        [
            "**ถ่าย 2 ภาพขนาดเท่ากัน:** หน้าผลค้นหาของ Google และแอปเรา ขนาด $1366 \\times 900 = 1{,}229{,}400$ พิกเซล",
            "**เทียบทีละพิกเซล:** ใช้ `pixelmatch` (threshold $t = 0.1$) ดูว่าสีที่ตำแหน่งเดียวกันต่างกันเกินเกณฑ์ไหม",
            "**ระบายสีจุดที่ต่าง:** ได้ภาพไฮไลต์จุดต่างเป็นสีแดง โดยไม่นับขอบเบลอของตัวอักษร (`includeAA: false`)",
            "**นับแล้วคิดเป็น %:** จุดสีแดงหารด้วยพิกเซลทั้งหมด ยิ่งตัวเลขต่ำยิ่งหน้าตาเหมือนต้นฉบับ",
        ],
    ))

    # หน้า 30: พรอมต์ LAB 6
    CTX["kicker"] = "LAB 6 · พรอมต์และผลจริง"
    add(E.prompt_slides(
        E.prompt_code("6.1", k=0, how="วางใน Claude Code Desktop แล้วรอผล"),
        CTX["kicker"],
        "LAB 6 วัดความเหมือนของ SkyThai Mini ด้วยไม้บรรทัด 5 อัน",
    ))

    # หน้า 31: ผลจริง LAB 6 (hi_tbl + สาเหตุ 0.27 จุดจากหน้าเดิม 39)
    add(hi_tbl(
        "ผลจริง LAB 6 ใช้ %s ตรงกับรอบบทที่ 3–4 ถึง 4 จาก 5 ค่า" % dur_l6,
        t_l6_res,
        hi_rows=(2,),
        post=note("ส่วนต่าง **%s จุด** (%s พิกเซล) เกิดจากวัดวันที่ 1 พ.ย. แอปเพิ่มหมายเหตุวันที่ 1 บรรทัดทำให้หน้าเลื่อนลง ~0.25 จุด · ชุดทดสอบวัดซ้ำได้ด้วยคำสั่งเดียว `measure/run-all.sh`" % (vis_delta_pts, px_diff_runs)),
        tag="รันจริง · %s" % dur_l6,
    ))

    # ==================================================================
    # 8 · LAB 6.3 · คำนวณ visual diff 27.61% (หน้า 32–42)
    # ==================================================================
    CTX.update(kicker="LAB 6.3 · กลไกคำนวณ visual diff (YIQ และ δ)", group="LAB 6.3 · คำนวณ visual diff")
    # หน้า 32: RGB กับ YIQ
    add(explain(
        "pixelmatch แปลง RGB เป็น YIQ เพื่อแยกความสว่างออกจากสีสันตามตาคน",
        "img/lab6-05-rgb-to-yiq.png",
        [
            "**RGB คือสูตรผสมแสงของจอ:** ปริมาณแสง แดง เขียว น้ำเงิน (0–255) ที่หน้าจอต้องเปิด",
            "**YIQ คือสิ่งที่ตาคนรับรู้:** แยก $Y$ (ความสว่าง) ออกจากสีสัน $I$ (ฟ้า ↔ ส้ม) และ $Q$ (เขียว ↔ ม่วง)",
            "**น้ำหนักตามตาคน:** $Y$ ให้น้ำหนักสีเขียวสูงสุด ($0.587$) รองลงมาคือแดง ($0.299$) และน้ำเงิน ($0.114$)",
            "**ที่มา:** คิดขึ้นสำหรับโทรทัศน์สีระบบ NTSC ให้ทีวีขาวดำรุ่นเก่ารับเฉพาะ $Y$ ไปแสดงภาพได้",
        ],
    ))

    # หน้า 33: เมทริกซ์ 3×3
    add(explain(
        "แปลง RGB เป็น YIQ ด้วยเมทริกซ์ 3×3 ทำให้สีเทาทุกเฉดมีค่าสีสันเป็น 0",
        "img/lab6-07-yiq-matrix.png",
        [
            "**แถว $Y$ รวมได้ 1:** $Y = 0.299R + 0.587G + 0.114B$ เป็นค่าเฉลี่ยถ่วงน้ำหนักของความสว่าง",
            "**แถว $I$ และ $Q$ รวมได้ 0:** $I$ บวกไปทางส้ม ลบไปทางฟ้า · $Q$ บวกไปทางม่วง ลบไปทางเขียว",
            "**ตัวอย่างสีส้ม $(255, 128, 0)$:** ได้ $Y \\approx 151.38,\\ I \\approx 116.91,\\ Q \\approx -13.14$ (ส้มชัด)",
            "**ทำไมสีเทาได้ $I = Q = 0$:** สีเทามี $R = G = B = k$ ผลรวมสัมประสิทธิ์เป็น 0 จึงเหลือเฉพาะ $Y = k$",
        ],
    ))

    # หน้า 34: แปลงสีจริง 6 สี
    add(explain(
        "เมื่อแปลงสีจริง 6 สีเป็น YIQ สีเขียวสว่างกว่าสีน้ำเงินถึง 5 เท่า",
        "img/lab6-08-yiq-examples.png",
        [
            "**ขาวและเทาไม่มีสีสัน:** ขาว $(255,255,255)$ ได้ $Y = 255$ และเทา $(128,128,128)$ ได้ $Y = 128$ โดย $I = Q = 0$",
            "**ทิศทางของสีบนแกน $I$ และ $Q$:** ส้ม $I = +116.88$ · ปุ่มฟ้า $I = -90.69$ · ม่วง $Q = +106.41$ · เขียว $Q = -133.27$",
            "**ตรงกับตาคนเห็น:** เขียวล้วน ($Y = 149.59$) สว่างกว่าน้ำเงินล้วน ($Y = 29.19$) ถึง **5 เท่า** ทั้งที่ RGB เต็ม 255 เท่ากัน",
        ],
    ))

    # หน้า 35: แยกหน้าจอ SkyThai Mini เป็น Y, I, Q
    add(explain(
        "แยกหน้าจอ SkyThai Mini เป็น Y, I, Q พบ 33.6% ของพิกเซลแทบไม่มีสี",
        "img/lab6-09-real-yiq-channels.png",
        [
            "**ช่อง $Y$ (ความสว่าง):** ภาพขาวดำของหน้าเว็บจริงแบบที่ทีวีขาวดำแสดง",
            "**ช่อง $I$ (ส้ม–ฟ้า):** ปุ่มแดงและท้องฟ้ายามเย็นเป็นสีส้ม ($I > 0$) · ภูเขาและปุ่มราคาถูกสุดเป็นสีฟ้า ($I < 0$)",
            "**ช่อง $Q$ (ม่วง–เขียว):** ปุ่มแดงเป็นสีม่วง ($Q > 0$) · ท้องฟ้าเหลืองทองเป็นสีเขียว ($Q < 0$) เพราะเหลืองมีเขียวผสมมาก",
            "**พื้นขาวและอักษรจางหาย:** พิกเซลกว่า **33.6%** ของหน้าจอแทบไม่มีสีเลย ($|I|, |Q| < 0.5$)",
        ],
    ))

    # หน้า 36: เปลี่ยนสี 40 ระดับใน RGB
    add(explain(
        "เปลี่ยนสีเท่ากัน 40 ระดับใน RGB แต่ YIQ นับว่าต่างเฉพาะสีเขียว",
        "img/lab6-06-same-rgb-diff.png",
        [
            "**เปลี่ยนสีเขียว $(0, 40, 0)$:** ได้ $Y = 23.46$ และ $\\delta = 399.70 > 352.15$ → **นับว่าต่าง**",
            "**เปลี่ยนสีแดง $(40, 0, 0)$:** ได้ $\\delta = 256.15$ → ต่ำกว่าเกณฑ์ ไม่นับ",
            "**เปลี่ยนสีน้ำเงิน $(0, 0, 40)$:** ได้ $\\delta = 90.45$ → ต่ำกว่าเกณฑ์ ไม่นับ",
            "**เคล็ดลับเส้นตรงของ `pixelmatch`:** แปลงผลต่าง $(\\Delta R, \\Delta G, \\Delta B)$ เป็น $Y, I, Q$ ได้เลย ไม่ต้องแปลงทีละภาพ",
        ],
    ))

    # หน้า 37: สูตรระยะห่างสี δ
    add(explain(
        "รวม Y, I, Q เป็นระยะห่างสี δ โดยยกกำลังสองและให้น้ำหนักความสว่างสูงสุด",
        "img/lab6-10-delta-idea.png",
        [
            "**สูตรระยะห่างสี:** $\\delta = 0.5053\\,Y^2 + 0.299\\,I^2 + 0.1957\\,Q^2$ รวม 3 ช่องเป็นตัวเลขเดียว",
            "**ยกกำลังสองทุกช่อง:** ทำให้ค่าลบเป็นบวก และต่าง 2 เท่าจะทำให้ $\\delta$ โตขึ้น 4 เท่า",
            "**น้ำหนัก $0.5053 > 0.299 > 0.1957$:** ตาไวต่อความสว่าง $Y$ สูงสุด รองลงมาคือ $I$ และ $Q$",
            "**4 ขั้นย่อยต่อ 1 พิกเซล:** หา $Y, I, Q$ จากผลต่าง → ยกกำลังสอง → คูณน้ำหนัก → บวกรวม",
        ],
    ))

    # หน้า 38: กรณี A ขาวเทียบฟ้า
    add(explain(
        "กรณี A ขาวเทียบฟ้า ได้ δ = 14,380.48 เกินเกณฑ์ราว 41 เท่า จึงนับว่าต่าง",
        "img/lab6-11-delta-case-a.png",
        [
            "**หาผลต่างแล้วแปลง:** $(255,255,255) - (26,115,232) = (229, 140, 23) \\Rightarrow Y = 153.21,\\ I = 90.69,\\ Q = -17.58$",
            "**ยกกำลังสองและคูณน้ำหนัก:** $0.5053\\,Y^2 = 11{,}860.64$ · $0.299\\,I^2 = 2{,}459.33$ · $0.1957\\,Q^2 = 60.51$",
            "**ความสว่างเป็นส่วนใหญ่:** พจน์ $Y$ คิดเป็น **82.5%** ของ $\\delta$ ส่วน $I$ คิดเป็น 17.1% และ $Q$ เพียง 0.4%",
            "**เทียบเส้นเกณฑ์:** $\\delta = 14{,}380.48 > 352.15$ (เกินราว 41 เท่า) จึง **นับว่าต่าง** ($d = 1$)",
        ],
    ))

    # หน้า 39: กรณี B ขาวเทียบเทาอ่อน
    add(explain(
        "กรณี B ขาวเทียบเทาอ่อน ได้ δ = 50.53 ต่ำกว่าเกณฑ์ราว 7 เท่า จึงไม่นับ",
        "img/lab6-12-delta-case-b.png",
        [
            "**ผลต่างเท่ากันทุกช่อง:** ขาว $(255,255,255)$ เทียบเทาอ่อน $(245,245,245)$ ได้ $\\Delta R = \\Delta G = \\Delta B = 10$",
            "**ไม่มีสีสัน ($I = Q = 0$):** ได้ $Y = 10$ ทำให้ $\\delta = 0.5053 \\times 10^2 = 50.53$ มาจากความสว่างอย่างเดียว",
            "**เทียบกรณี A กับกรณี B:** กรณี A เกินเกณฑ์ราว **41 เท่า** (นับ) ส่วนกรณี B ต่ำกว่าเกณฑ์ราว **7 เท่า** (ไม่นับ)",
        ],
    ))

    # หน้า 40: เส้นเกณฑ์ 352.15
    add(explain(
        "เส้นเกณฑ์ 352.15 กันสีเพี้ยนเล็กน้อย เทาต้องเข้มจากขาวอย่างน้อย 27 ระดับ",
        "img/lab6-04-threshold.png",
        [
            "**สูตรเส้นเกณฑ์:** $\\delta_{\\max} = 35215\\,t^2$ ที่ $t = 0.1$ จะได้ **$352.15$** ($35215$ คือค่า $\\delta$ สูงสุดในโค้ด `pixelmatch`)",
            "**เงื่อนไขนับว่าต่าง ($d = 1$):** ต้องมี $\\delta > 352.15$ **และ** ไม่ใช่ขอบเบลอของตัวอักษร (`includeAA: false`)",
            "**เทียบ 4 เฉดเทา:** เทา 245 ($50.53$), 236 ($182.41$), 230 ($315.81$) ไม่นับ · เทา 228 ($368.36$) นับว่าต่าง",
            "**จุดตัด 27 ระดับ:** สีเทาต้องเข้มจากขาวอย่างน้อย **27 ระดับ** เพราะ $0.5053 \\times 27^2 = 368.36 > 352.15$",
        ],
    ))

    # หน้า 41: นับทั้งภาพได้ 27.61% (หัวข้อเหลือเรื่องเดียว)
    add(explain(
        "นับทั้งภาพได้ %s จาก %s พิกเซล จึงได้ visual diff %s" % (px_v1_diff, px_total, v1_l6_vis),
        "_solution/measure/results/visual/v1-diff.png",
        [
            "**ทำขั้น 1–4 ครบทุกจุด:** ตรวจทั้งภาพขนาด $1366 \\times 900 = 1{,}229{,}400$ พิกเซลของรอบ LAB 6",
            "**สมการรวม:** $\\text{visual diff} = \\frac{339{,}448}{1{,}229{,}400} \\times 100\\% = 27.61\\%$",
            "**อ่านภาพไฮไลต์:** จุดสีแดง %s พิกเซลคือจุดที่ได้ $d = 1$ ส่วนที่เหลือ $72.39\\%%$ นับว่าเหมือน" % px_v1_diff,
            "**ทำไมต่างมากที่สุด:** v1 มีแบนเนอร์ภาพใหญ่ด้านบน และไม่มีฟอร์มค้นหาแบบ Google",
        ],
    ))

    # หน้า 42: 3 ภาพ visual diff เคียงกัน (ใช้ตัวเลข LAB 6 = 27.61% / เหมือน 72% เท่านั้น)
    three_imgs = [
        ("_solution/measure/visual/reference.png", "**Google Flights** (ภาพอ้างอิง 1366×900)"),
        ("_solution/measure/results/visual/v1.png", "**SkyThai Mini v1** (รอบ LAB 6)"),
        ("_solution/measure/results/visual/v1-diff.png", "**จุดที่ต่าง %s** (แดง %s พิกเซล)" % (v1_l6_vis, px_v1_diff)),
    ]
    fig_cols = "".join(
        '<div style="flex:1;min-width:0;height:100%%;display:flex;flex-direction:column;gap:.35em">'
        '<div class="fig" style="min-height:0;flex:1 1 0">%s</div>'
        '<p class="cap" style="font-size:.82em;margin:0">%s</p></div>'
        % (E.img_tag({"t": "img", "src": src, "alt": plain(cap)}), md(cap))
        for src, cap in three_imgs
    )
    add(S(
        "v1 ไม่มีฟอร์มค้นหาแต่ยังเหมือน 72% ต้องอ่าน visual diff คู่โครงสร้าง 3.8%",
        '<div class="figrow">%s</div>' % fig_cols
        + note("**visual diff หลอกได้:** พื้นหลังสีขาวเหมือนกันทำให้เหมือนถึง 72%% และไวต่อการเลื่อนแม้บรรทัดเดียว จึงต้องดูคู่กับโครงสร้างหน้า **%s** เสมอ" % v1_l6_str, kind="eye", label="คำเตือน"),
        tag="LAB 6 · visual diff %s" % v1_l6_vis,
        maxfs=1.15,
    ))

    # ==================================================================
    # 9 · สรุปและจบบท (หน้า 43–47)
    # ==================================================================
    CTX.update(kicker="สรุปผลทดสอบทั้ง 4 เวอร์ชันและการปิดงาน", group="สรุปและจบบท")
    # หน้า 43: ตารางผลทดสอบรวม v1–v4 (hi_tbl)
    add(hi_tbl(
        "ตารางผลทดสอบชุดเดียวกันทั้ง 4 เวอร์ชัน แสดงผลของเครื่องมือแต่ละบท",
        t_v1_v4,
        hi_rows=(0,),
        post=note("แถว v1 ใช้ค่ารอบบทที่ 3–4 (%s) เพื่อให้เทียบรอบเดียวกับ v2–v4 (LAB 6 ได้ %s ค่าอื่นตรงกันหมด) · เที่ยวบิน v1 ได้ %s จาก %s ใบ เพราะอีก 278 ใบอยู่หลังปุ่มดูเพิ่มเติมที่บทนี้ห้ามคลิก" % (v1_ch3_vis, v1_l6_vis, v1_l6_cnt, n_google_flights)),
        tag="เมทริกซ์เดียวกันทุกเวอร์ชัน",
    ))

    # หน้า 44: สรุป v1 ขาดอะไร บทไหนเติม (ตารางหลัก)
    add(tbl(
        "สรุปสิ่งที่ v1 ยังขาด และบทที่ 2 ถึง 4 ที่จะเข้ามาเติมให้ครบ",
        t_gap,
        post=note("v1 ไม่ได้พัง แอปทำงานได้ครบตามโจทย์แบบ REA อย่างเดียว + ห้ามคลิก บทถัดไปค่อย ๆ เติมเครื่องมือจนตัวเลขดีขึ้น"),
        tag="แผนที่พัฒนา v1 → v4",
    ))

    # หน้า 45: ปิด Chrome พอร์ต 9222 (code)
    add(code(
        "จบงานทุกครั้งต้องปิด Chrome ที่เปิดพอร์ต 9222 เพื่อความปลอดภัย",
        pkill_cmd,
        lang="bash",
        pre="<p>พอร์ต 9222 เปิดช่องให้โปรแกรมในเครื่องควบคุมเบราว์เซอร์ได้ จึงต้องปิดทุกครั้งหลังจบงาน (อยู่ในเช็กลิสต์ก่อนส่งงาน)</p>",
        post=note("วงเล็บ `[r]` ช่วยไม่ให้ `pkill` ไปจับคำสั่งของตัวเอง · ถ้าอยากรันซ้ำไม่ต้องติดตั้ง REA ใหม่ แค่ปิด Chrome แล้ววางพรอมต์ LAB 2 ใหม่"),
        maxfs=1.25,
    ))

    # หน้า 46: พรอมต์ ถ้าเจอปัญหา
    CTX["kicker"] = "ภาคผนวก · แก้ปัญหา"
    add(E.prompt_slides(
        E.prompt_code("ถ้าเจอปัญหา", k=0, how="วางใน Claude Code Desktop เพื่อตรวจสภาพแวดล้อมแบบอ่านอย่างเดียวก่อนแก้"),
        CTX["kicker"],
        "ถ้าเจอปัญหา (ตรวจสภาพแวดล้อมก่อนแก้)",
    ))

    # หน้า 47: จบเนื้อหา
    CTX.update(kicker="", group="สรุปและจบบท")
    add(E.divider(
        "จบเนื้อหา",
        "บทถัดไป · 02 · REA + Playwright Exploration",
        "",
        "images/slides/s03-closing.jpg",
    ))

    return E.SL


# หน้า "ภาพ + ขั้นตอน": ซ่อนคำอธิบายไว้ก่อนให้ภาพเต็มหน้า กดปุ่ม "คำอธิบาย" (หรือคีย์ N) จึงแสดง
NOTES_CSS = """
<style id="hidden-notes">
.slide.notes-off .ex .side{display:none}
.slide.notes-off .ex .fig{flex:1 1 0}
.notesbtn{position:absolute;left:72px;bottom:26px;z-index:5;font:600 15px/1 inherit;font-family:inherit;
  padding:9px 16px;border-radius:8px;border:1px solid #c9d3e3;background:#fff;color:#12305e;cursor:pointer}
.notesbtn:hover{background:#eef3fb}
.slide.notes-on .notesbtn{background:#12305e;color:#fff;border-color:#12305e}
</style>
"""
NOTES_JS = """
<script id="hidden-notes-js">
(function(){
  function refit(s){
    var body=s.querySelector('.body'); if(!body) return;
    body.classList.remove('scroll');
    var fs=parseFloat(s.dataset.max||'1.25');
    var boxes=[body].concat([].slice.call(body.querySelectorAll('.fitbox')));
    var over=function(){ return boxes.some(function(b){ return b.scrollHeight>b.clientHeight+3||b.scrollWidth>b.clientWidth+1; }); };
    s.style.setProperty('--fs',fs);
    while(over()&&fs>0.62){ fs=Math.round((fs-0.03)*100)/100; s.style.setProperty('--fs',fs); }
    s.dataset.fs=fs; s.dataset.over=over()?'1':'0';
    if(over()) body.classList.add('scroll');
  }
  function setup(){
    document.querySelectorAll('section.slide').forEach(function(s){
      if(!s.querySelector('.ex .side') || !s.querySelector('.ex .fig')) return;
      s.classList.add('notes-off');
      var b=document.createElement('button'); b.className='notesbtn'; b.type='button';
      b.textContent='คำอธิบาย (N)';
      b.addEventListener('click',function(e){
        e.stopPropagation();
        s.classList.toggle('notes-off');
        s.classList.toggle('notes-on');
        if(s.classList.contains('notes-on')) refit(s);
      });
      s.appendChild(b);
    });
  }
  function wait(){ if(document.documentElement.dataset.fitted==='1') setup(); else setTimeout(wait,50); }
  wait();
  document.addEventListener('keydown',function(e){
    if((e.key==='n'||e.key==='N') && !e.ctrlKey && !e.metaKey){
      var s=document.querySelector('section.slide.active'); var b=s&&s.querySelector('.notesbtn'); if(b) b.click();
    }
  });
})();
</script>
"""


def add_hidden_notes(path):
    """ฉีด CSS/JS ซ่อนคำอธิบายลงไฟล์สไลด์ที่สร้างแล้ว (ไม่แก้ slides_engine.py)"""
    h = open(path, encoding="utf-8").read()
    assert "</head>" in h and "</body>" in h
    h = h.replace("</head>", NOTES_CSS + "</head>", 1).replace("</body>", NOTES_JS + "</body>", 1)
    open(path, "w", encoding="utf-8").write(h)


def protect_words(html_str, words):
    """ใส่ word joiner เฉพาะข้อความนอกแท็ก HTML เพื่อไม่แตะ attribute หรือ path ของไฟล์"""
    parts = re.split(r"(<[^>]+>)", html_str)
    for i in range(0, len(parts), 2):
        t = parts[i]
        for w in words:
            t = t.replace(w, "\u2060".join(w))
        t = re.sub(r"(\d) (นาที|วินาที|ชั่วโมง)", lambda m: m.group(1) + "\u00a0" + m.group(2), t)
        parts[i] = t
    return "".join(parts)


if __name__ == "__main__":
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    slides = build()
    KEEP = ["เครื่องมือ", "ที่สุด", "ชั่วโมง", "นาที", "วินาที"]
    for x in slides:
        if x.get("cls") == "pslide":
            x["maxfs"] = 0.95
            continue
        if "body" in x:
            x["body"] = protect_words(x["body"], KEEP)
    E.write(slides, out=OUT, title=TITLE)
    add_hidden_notes(OUT)

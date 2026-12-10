#!/usr/bin/env python3
"""สร้างสไลด์ 00_REA_Theory_Setup_Slides.html ของ Week 04 · บทที่ 0 · ทฤษฎี REA + ติดตั้งและลองใช้

  cd chapter && python3 tools/build_slides.py

ที่มาของเนื้อหา
- ตาราง ข้อสังเกต ตัวเลข และพรอมต์: อ่านจาก README.md ตอนสร้าง (พรอมต์ตรงตัวอักษร)
- ภาพอธิบายใหม่และขั้นตอน: tools/slides_figures.py · เครื่องมือเรนเดอร์: tools/slides_engine.py
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slides_engine as E
from slides_engine import (md, sec, walk, table, codes, para, eye, CTX, add, note, fig, explain, tiles,
                           versus, bars, tbl, code)
from slides_figures import FIGS

S = E.slide
SECS = E.load("README.md")
FIG = {f["img"]: f for f in FIGS}
OUT = "00_REA_Theory_Setup_Slides.html"
TITLE = SECS[0]["text"]


def ptext(b):
    """รวมข้อความทุกบรรทัดของย่อหน้าใน README"""
    return " ".join(b["lines"])


def strip_mark(s, mark):
    return s[len(mark):].strip() if s.startswith(mark) else s


def eye_items(prefix):
    """ดึงรายการ bullet ใต้หัวข้อ 👀 สังเกต ของหัวข้อ prefix (ตรวจว่ามี eye(prefix) อยู่จริง)"""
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
        raise ValueError("ไม่พบรูปแบบ %r ใน %r" % (pat, text[:120]))
    return m.group(group)


def hi_tbl(title, t, hi_rows=(), pre="", post="", tag="ตารางหลัก"):
    """ตารางหลักจาก README พร้อมเน้นบางแถวด้วยพื้นสีส้มอ่อน"""
    h = E.table_html(t)
    h = re.sub(r"(?<![*\w])\*([^*<>]+?)\*(?![*\w])", lambda m: "<em>%s</em>" % m.group(1), h)  # ตัวเอียงแบบ *ข้อความ* ในเซลล์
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


def nfig(key, post=""):
    """สไลด์ ภาพ + ขั้นตอน ของภาพการ์ตูนใหม่ใน slides_figures.py"""
    f = FIG[key]
    return explain(f["title"], "images/slides/%s.jpg" % key, f["steps"], post=post)


def build():
    # ----- ดึงข้อมูลและตัวเลขจริงจาก README.md -----
    t_lab_over = table("🛠️ LAB 1", "พรอมต์")
    t_p1_min = must_re(r"(\d+)\s*นาที", t_lab_over["rows"][0][2])
    t_p2_min = must_re(r"(\d+)\s*นาที", t_lab_over["rows"][1][2])

    p_r1 = ptext(para("① ติดตั้ง", "✅"))
    ver_rea = must_re(r"rea-agents`\s*\*\*([\d.]+)\*\*", p_r1)
    t_r1 = table("① ติดตั้ง", "ข้อ")
    sec_setup = must_re(r"(\d+)\s*วินาที", t_r1["rows"][1][1])
    n_tools = must_re(r"\*\*(\d+)\s*tools\*\*", t_r1["rows"][2][1])
    t_wait_before = must_re(r"(\d+)\s*วินาที", t_r1["rows"][2][1])
    t_wait_after = must_re(r"เป็น\s*(\d+)\s*วินาที", t_r1["rows"][2][1])
    p_p1_goal = strip_mark(ptext(para("① ติดตั้ง", "💡")), "💡")

    obs_p1 = eye_items("① ติดตั้ง")
    vers = re.findall(r"(\d+\.\d+\.\d+)\s*มี\s*(\d+)", obs_p1[0])
    # [(6.7.0, 207), (6.8.0, 229), (7.1.0, 285)]
    ver_67, n_67 = vers[0]
    ver_68, n_68 = vers[1]
    ver_71, n_71 = vers[2]

    p_r2 = ptext(para("② ทดสอบ", "✅"))
    dur_p2 = must_re(r"ใช้เวลา\s*([^)]+)\)", p_r2)
    t_r2 = table("② ทดสอบ", "#")
    p_labels = ptext(para("② ทดสอบ", "ป้าย:"))
    p_tools2 = ptext(para("② ทดสอบ", "เครื่องมือที่"))
    obs_p2 = eye_items("② ทดสอบ")
    tools_seq2 = must_re(r"เลือกเอง:\s*([^·]+)", p_tools2).strip()

    # ดึงตัวเลขจากภาคทฤษฎีของ README
    t_t2_steps = table("ภาพ 1 · เดินย้อนกลับ", "ขั้น")
    n_flights = must_re(r"(\d+)\s*ใบ", t_t2_steps["rows"][0][3])
    t_t3 = table("T3)", "")
    price_cheap = must_re(r"(฿[\d,]+)", t_t3["rows"][1][1])
    min_fn = must_re(r"`([^`]+)`", ptext(para("T3)", "⚠️")))
    p_t4_cmp = ptext(para("T4)", "🧪"))
    p_t5_pair = ptext(para("ภาพ 1 · Static", "💡"))
    dur_mins = must_re(r"`(\d+)`\s*นาที", p_t5_pair)
    price_num = must_re(r"`(\d{4})`", p_t5_pair)
    dur_lab4 = must_re(r"\*\*([^*]+)\*\*", ptext(para("T6)", "ใน LAB 4")))
    p_t8_intro = ptext(para("T8)", "**REA"))
    p_t9_diff = ptext(para("T9)", "AI ต่างจาก"))
    tab_t10 = must_re(r'"([^"]+)"', ptext(para("T10)", "🧪")))
    warn_t10 = strip_mark(ptext(para("T10)", "⚠️")), "⚠️")
    p_t1_sum = strip_mark(ptext(para("T1)", "**สรุป:**")), "**สรุป:**")
    p_t2_sum = strip_mark(ptext(para("ภาพ 2 · ใช้กับอะไรได้", "**สรุป:**")), "**สรุป:**")

    # ==================================================================
    # 1 · เปิดบท (หน้า 1–3)
    # ==================================================================
    CTX.update(kicker="", group="เริ่มต้น")
    # หน้า 1: ปก
    add(E.cover(
        "ทฤษฎี REA + " + "⁠".join("ติดตั้งและทดลองใช้"),   # word joiner: ไม่ให้ตัดบรรทัดกลางวลี
        "ทฤษฎี Reverse Engineering 10 หัวข้อ แล้วติดตั้ง REA (Reverse Engineer Anything) และลองสืบเว็บจริง 2 เว็บ",
        "images/slides/cover.jpg",
        small="",
    ))

    # หน้า 2: ทั้งเรื่องในภาพเดียว
    CTX["kicker"] = "ภาพรวมของบท"
    add(E.hero(
        CTX["kicker"],
        "ติดตั้ง REA ครั้งเดียว ทั้ง 10 บัญชีให้ AI สืบหน้าเว็บพร้อมรหัสหลักฐานได้",
        "images/slides/h01-overview.jpg",
        [
            ("เครื่องมือของ REA", n_tools, "`rea-agents` รุ่น %s ที่ติดตั้งจริง" % ver_rea, ""),
            ("บัญชีที่ใช้ได้", "10", "`yolo1`–`yolo5` และ `cyolo1`–`cyolo5` ติดตั้งที่ส่วนกลางครั้งเดียว", ""),
            ("เวลาสืบ 1 หน้า", dur_p2, "`yolo1` สืบหน้าแรกของ `books.toscrape.com` ทุกข้อมีรหัส `ev_…`", ""),
        ],
        post=note("ผลจากการรันจริงวันที่ 10 ธันวาคม 2569 ภาพในภาคทฤษฎีเขียน %s เพราะอ้างรุ่น %s" % (n_68, ver_68)),
    ))

    # หน้า 3: แผนของบท
    add(nfig(
        "n01-chapter-map",
        post=note("LAB 2–5 ที่ภาคทฤษฎียกเป็นตัวอย่างอยู่ในบทที่ 1"),
    ))

    # ==================================================================
    # 2 · ภาคทฤษฎี T1–T10 (หน้า 4–21)
    # ==================================================================
    CTX.update(kicker="", group="ภาคทฤษฎี")
    # หน้า 4: หน้าคั่นภาคทฤษฎี
    add(E.divider(
        "ภาคทฤษฎี",
        "T1–T10 · พื้นฐาน Reverse Engineering และ REA",
        "<p>สิบหัวข้อสั้นก่อนลงมือทำ LAB 1 ใช้ร้านอาหารและ Google Flights เป็นตัวอย่างตลอดภาค</p>",
        "images/slides/s01-theory.jpg",
        small="ภาคที่ 1 จาก 2",
    ))

    # ----- T1–T5 -----
    CTX.update(kicker="ภาคทฤษฎี · พื้นฐาน (T1–T5)", group="ภาคทฤษฎี · T1–T5")
    # หน้า 5: T1
    add(explain(
        "T1 · ไม่มีโค้ดของเขาไม่ได้แปลว่าไม่มีข้อมูล บนหน้าเว็บยังมีเบาะแส",
        "img/lab1-t01-problem.png",
        [
            "**เจอฟีเจอร์ที่ชอบ:** Google Flights มีแท็บ \"ดีที่สุด\" กับ \"ถูกที่สุด\"",
            "**โค้ดเป็นของเขา:** เราไม่มีโค้ดต้นฉบับ",
            "**ยังเห็นเบาะแส:** HTML, CSS และ JavaScript เห็นได้ ส่วนเซิร์ฟเวอร์ ฐานข้อมูล และสูตรลับเห็นไม่ได้",
            "**สิ่งที่ได้คือความเข้าใจ:** นำไปทำแอปจองตั๋วของเราเองโดยไม่ลอกโค้ดของ Google",
        ],
    ))

    # หน้า 6: T2 ภาพ 1
    add(explain(
        "T2 · Reverse Engineering คือการเดินย้อนกลับ จากของที่มีอยู่สู่ของที่เราสร้างเอง",
        "img/lab1-t02a-forward-reverse.png",
        [
            "**งานปกติเดินไปข้างหน้า:** สูตร → อบ → เค้ก ส่วน Reverse Engineering ชิมเค้กร้านอื่น → เดาส่วนผสม → อบสูตรของเราเอง",
            "**สังเกต:** ดูของจริงให้ละเอียด · LAB 3 ของบทที่ 1 ดูหน้า Google Flights เก็บเที่ยวบิน %s ใบ" % n_flights,
            "**วิเคราะห์:** หาว่าแต่ละส่วนทำงานอย่างไร · LAB 4 หาว่าข้อมูลเที่ยวบิน 1 ใบมีอะไรและเรียงอย่างไร",
            "**สร้างของเราเอง:** นำความเข้าใจไปทำใหม่ · LAB 5 สร้างแอป SkyThai Mini",
        ],
    ))

    # หน้า 7: T2 ภาพ 2
    add(explain(
        "T2 · ใช้ได้กับซอฟต์แวร์ทุกแบบ เรายืมแนวคิด โดยไม่ลอก ไม่เจาะ ไม่แก้ของเขา",
        "img/lab1-t02b-is-and-isnt.png",
        [
            "**ใช้ได้กับซอฟต์แวร์ทุกแบบ:** เว็บ แอปมือถือ โปรแกรมบนคอม และไฟล์โปรแกรม `.exe` · บทนี้ใช้กับเว็บ",
            "**Reverse Engineering คือ:** ดู → เข้าใจ → เขียนของเราใหม่เอง เช่น ยืมแนวคิดว่าข้อมูลเที่ยวบิน 1 ใบควรมีช่องอะไร",
            "**Reverse Engineering ไม่ใช่:** การลอกโค้ด โลโก้ หรือชื่อแบรนด์ · การเจาะระบบ หลบ CAPTCHA หรือล็อกอินแทนคนอื่น · การแก้ไขระบบของเขา",
        ],
    ))

    # หน้า 8: T3
    add(explain(
        "T3 · บนเว็บเราเห็นเฉพาะของที่ส่งมาถึงเบราว์เซอร์ ตรรกะในเซิร์ฟเวอร์เห็นแค่ผลลัพธ์",
        "img/lab1-t03-see-vs-not.png",
        [
            "**ดูได้ = จานที่เสิร์ฟ:** HTML, CSS, JavaScript และข้อมูลที่ฝังมากับหน้า เช่น ป้าย \"ถูกที่สุด %s\" และการ์ดเที่ยวบิน %s ใบ" % (price_cheap, n_flights),
            "**ดูไม่ได้ = ในครัว:** สูตรจัดอันดับ \"ดีที่สุด\" ฐานข้อมูล และ API ภายใน",
            "**เห็นได้แต่อ่านยาก:** JavaScript ของ Google ถูกบีบ (minify) ชื่อฟังก์ชันเหลือตัวอักษรสั้น ๆ เช่น `%s`" % min_fn,
            "**ข้อความบนจอไม่ใช่สูตรจริง:** หน้าเว็บบอกว่า \"ดีที่สุด\" ดูทั้งราคาและความสะดวก แต่สัดส่วนไม่มีในโค้ดฝั่งเบราว์เซอร์ REA จึงตอบว่า \"ไม่ทราบ\" (LAB 4 ของบทที่ 1)",
        ],
    ))

    # หน้า 9: T4
    add(explain(
        "T4 · แม้มีแค่ไฟล์ .exe ก็ยังใช้ Ghidra แปลงกลับมาให้พออ่านได้",
        "img/lab1-t04-exe-ghidra.png",
        [
            "**นักพัฒนาเขียนโค้ด:** ไฟล์ `main.cpp`",
            "**compile เป็น `myapp.exe`:** ชื่อตัวแปรและคอมเมนต์หายไปเกือบหมด",
            "**เรามีแค่ `myapp.exe`:** ใส่ Ghidra เพื่อแปลงไฟล์",
            "**ได้ผล 2 แบบ:** Assembly อ่านยาก (`push ebp`) และ Decompiled อ่านง่ายกว่า เห็น `if` และการเรียกฟังก์ชัน แต่ชื่ออย่าง `processInput` เป็นชื่อที่เครื่องมือตั้งให้",
        ],
        post=note(re.sub(r"^🧪\s*\*\*เทียบกับของเรา:\*\*\s*", "", p_t4_cmp).replace(" (บทที่ 1 ใช้วิธีนี้จริง)", "")),
    ))

    # หน้า 10: T5 ภาพ 1 (fig)
    add(fig(
        "T5 · ดูตอนไหน: Static อ่านโค้ดโดยไม่รัน ส่วน Dynamic ดูตอนกำลังทำงาน",
        "img/lab1-t05a-static-dynamic.png",
        "**Static** อ่านไฟล์โดยไม่รัน บอกได้ว่ามีคำนี้ในโค้ด (LAB 4 ของบทที่ 1) · **Dynamic** ดูหน้าที่เปิดอยู่ บอกได้ว่าเกิดขึ้นจริงตอนนี้ (LAB 3 ของบทที่ 1)",
    ))

    # หน้า 11: T5 ใช้คู่กันดีที่สุด (tiles)
    add(S(
        "T5 · ใช้ Static คู่กับ Dynamic เมื่อสองทางให้ค่าตรงกันจึงเชื่อได้",
        tiles([
            ("บนจอ (Dynamic)", "SL", "ในข้อมูลที่อ่านจากไฟล์เจอ `SL`", "ok"),
            ("ราคาบนจอ", price_cheap, "ในไฟล์เจอ `%s`" % price_num, "ok"),
            ("เวลาบินบนจอ", "8 ชั่วโมง 5 นาที", "ในไฟล์เจอ `%s` นาที" % dur_mins, "ok"),
        ]) + note("อ่านโค้ดเจอ (Static) และเห็นตอนทำงานจริง (Dynamic) สองทางตรงกัน จึงเชื่อได้"),
        cls="mid",
    ))

    # หน้า 12: T5 ภาพ 2 (Black / Grey / White box)
    add(explain(
        "T5 · ดูลึกแค่ไหน: REA ทำงานแบบ Grey box เห็นทุกอย่างที่ส่งมาถึงเบราว์เซอร์",
        "img/lab1-t05b-three-boxes.png",
        [
            "**Black box (กล่องดำ):** ใช้เว็บเหมือนลูกค้า เห็นแค่หน้าจอ เช่น เห็นราคา %s" % price_cheap,
            "**Grey box (กล่องเทา):** ส่อง HTML, JavaScript และข้อมูลที่ฝังมากับหน้า แต่ไม่ได้เข้าครัว · REA ทำแบบนี้ เจอเที่ยวบิน %s ใบใน `ds:1`" % n_flights,
            "**White box (กล่องขาว):** มีโค้ดต้นฉบับทั้งหมดรวมฝั่งเซิร์ฟเวอร์ ทำได้กับ SkyThai Mini ของเรา ทำกับ Google ไม่ได้",
        ],
    ))

    # ----- T6–T10 -----
    CTX.update(kicker="ภาคทฤษฎี · MCP และ REA (T6–T10)", group="ภาคทฤษฎี · T6–T10")
    # หน้า 13: T6
    add(explain(
        "T6 · เครื่องมือมีครบแล้ว ที่ช้าคือคนต้องต่อข้อมูลจากหลายเครื่องมือเอง",
        "img/lab1-t06-many-tools.png",
        [
            "**เครื่องมือคนละชิ้น:** ดูโครงสร้าง วิเคราะห์โค้ด และ debugger ให้ข้อมูลคนละส่วน",
            "**คนต่อเอง:** กด F12 ดูโครงหน้า ไล่อ่านไฟล์ JavaScript ที่ถูกบีบ หาข้อมูลเที่ยวบินใน array ซ้อนหลายชั้น แล้วเทียบกับหน้าจอทีละช่อง",
            "**ได้ภาพรวม แต่ช้า:** และคนต้องรู้ทุกเครื่องมือ",
            "**REA ให้ AI ต่อแทน:** LAB 4 ของบทที่ 1 `yolo1` กับ REA ทำงานแบบนี้เสร็จใน **%s**" % dur_lab4,
        ],
    ))

    # หน้า 14: T7 ภาพ 1
    add(explain(
        "T7 · MCP คือช่องเสียบมาตรฐานที่ทำให้ AI agent หยิบเครื่องมือภายนอกมาใช้ได้",
        "img/lab1-t07a-mcp-why.png",
        [
            "**AI agent ลำพังตัวเอง:** คิดและเขียนได้ แต่เปิดเว็บ อ่านไฟล์ JavaScript หรือถ่ายภาพหน้าจอไม่ได้",
            "**ก่อนมี MCP:** ต้องเขียนตัวเชื่อมเฉพาะให้เครื่องมือแต่ละตัวกับ AI แต่ละยี่ห้อ",
            "**มี MCP:** เครื่องมือที่ทำตัวเป็น MCP server เสียบเข้า AI ตัวไหนก็ได้ที่รองรับ เหมือนสาย USB-C",
            "**คำที่ใช้ในบทนี้:** MCP server คือเครื่องมือที่เสียบ (`rea`, `playwright`) และ tool คือความสามารถ 1 อย่าง เช่น `inspect_web_page`",
        ],
    ))

    # หน้า 15: T7 ภาพ 2
    add(explain(
        "T7 · agent คุยกับ MCP server 4 ขั้น แล้วเลือกเครื่องมือเอง เราไม่ต้องบอกชื่อ",
        "img/lab1-t07b-mcp-talk.png",
        [
            "**อ่านรายชื่อ:** agent อ่านว่ามี MCP server อะไรบ้าง เช่น `rea` และ `playwright`",
            "**เปิด server:** agent รันคำสั่งเปิดเองตอนเริ่มทำงาน",
            "**ถามว่ามีอะไรบ้าง:** server ตอบรายชื่อ tool พร้อมวิธีใช้",
            "**เรียกใช้:** LAB 3 ของบทที่ 1 `yolo1` เลือกเอง `list_browser_targets` → `inspect_web_page` → `capture_web_screenshot`",
        ],
        post=note("%s ในภาพเป็นจำนวนของรุ่น %s ที่ใช้ในภาคทฤษฎี รุ่น %s ที่ติดตั้งจริงใน LAB 1 มี %s" % (n_68, ver_68, ver_71, n_71)),
    ))

    # หน้า 16: T8 ภาพ 1
    add(explain(
        "T8 · ในกล่อง REA มี 4 ช่อง: เครื่องมือ คู่มือ สวิตช์ และใบเสร็จหลักฐาน",
        "img/lab1-t08a-rea-kit.png",
        [
            "**MCP server (เครื่องมือนักสืบ):** tool ให้ agent เรียก เช่น ส่องหน้าเว็บ ถ่ายภาพหน้าจอ ดึงไฟล์ JavaScript",
            "**skill (คู่มือนักสืบ):** บอกว่าใช้เครื่องมือไหน ลำดับไหน และต้องแยก \"เห็นจริง\" กับ \"เดา\"",
            "**CLI `rea-agents` (สวิตช์):** ติดตั้งและเปิดเครื่อง AI ใช้เองเบื้องหลัง เราไม่ต้องจำ",
            "**หลักฐาน (ใบเสร็จ):** ผลตรวจทุกครั้งมีรหัส `ev_…` ตรวจย้อนได้",
        ],
        post=note(p_t8_intro),
    ))

    # หน้า 17: T8 ภาพ 2 (fig)
    add(fig(
        "T8 · คำสั่ง 1 ครั้งเดิน 6 สถานี แล้วผลเดินกลับมาเป็นไฟล์หลักฐาน",
        "img/lab1-t08b-rea-path.png",
        "ตัวอย่างจาก LAB 3 ของบทที่ 1 · สถานี 2–6 อยู่ใน container `multi-account-devtool` และหน้า Google Flights ถูก **อ่านอย่างเดียว ไม่มีการคลิก**",
    ))

    # หน้า 18: T9 วงจร 4 ขั้น
    add(explain(
        "T9 · AI สืบเป็นวงจร 4 ขั้น ถ้าผลยังไม่พอก็วนกลับไปตรวจใหม่",
        "img/lab1-05-investigation-loop.png",
        [
            "**ถาม:** เราวางพรอมต์ แล้ว Claude Code ส่งต่อให้ `yolo1 -p`",
            "**ตรวจและตามรอย:** agent เรียก tool ของ REA เช่น `inspect_web_page` และ `analyze_web_bundle`",
            "**อ่านหลักฐาน:** อ่านผลที่ REA ส่งกลับ เช่น `ui-evidence.json` และ `code-analysis.json`",
            "**นำไปใช้:** สร้าง อธิบาย หรือทดสอบ เช่น สร้าง SkyThai Mini · เส้นประ \"ถามต่อ\" ในภาพคือผลไม่พอแล้วลองเครื่องมือใหม่",
        ],
    ))

    # หน้า 19: T9 วงถามต่อจริงใน LAB 4 (versus)
    add(S(
        "T9 · ผลรอบแรกไม่พอ `yolo1` เปลี่ยนเครื่องมือและเขียน Python ค้นเองจนได้คำตอบ",
        versus(
            "วงถามต่อที่เกิดขึ้นจริงใน LAB 4 ของบทที่ 1",
            ("รอบแรก", "analyze_web_bundle", "ข้อมูลน้อย", "ไม่รู้ว่าเว็บใช้ framework อะไร"),
            ("วนถามต่อ", "export_web_scripts → เขียน Python ค้นเอง", "ได้คำตอบ",
             "ดึงสคริปต์ออกมาเป็นไฟล์ เครื่องมือค้นหาตัวหนึ่งล้มเหลว `yolo1` จึงเขียน Python ค้นเอง จนเจอข้อมูลเที่ยวบินและรายการโหมดเรียง"),
        ) + note(p_t9_diff),
        cls="mid",
    ))

    # หน้า 20: T10 Chrome พอร์ต 9222
    add(explain(
        "T10 · REA ส่องหน้าเว็บได้เมื่อ Chrome เปิดประตูพอร์ต 9222 ไว้ให้",
        "img/lab1-04-cdp-9222.png",
        [
            "**Chrome ปกติประตูปิด:** REA มองไม่เห็นอะไร",
            "**Chrome ที่เปิดพอร์ต 9222:** REA เห็นว่ามีแท็บอะไรเปิดอยู่แล้วส่องแท็บนั้นได้ ผ่านช่องทาง Chrome DevTools Protocol (CDP) ช่องเดียวกับหน้าต่าง DevTools ที่กด F12",
            "**เราแค่บอกในพรอมต์:** AI เปิดให้เองแบบไม่มีหน้าต่าง ใช้โปรไฟล์เปล่า · ลองครั้งแรกในพรอมต์ ② ของ LAB 1",
            "**ตัวอย่างจริง (LAB 2 ของบทที่ 1):** `yolo1` เชื่อมต่อได้ เจอแท็บ 1 แท็บชื่อ \"%s\"" % tab_t10,
        ],
    ))

    # หน้า 21: T10 ต้องเปิดพอร์ต 9222 ทุกครั้งไหม (versus)
    add(S(
        "T10 · ต้องเปิดพอร์ต 9222 เฉพาะเมื่อใช้ REA และต้องปิด Chrome เมื่อจบงาน",
        versus(
            "ต้องเปิดประตู 9222 ทุกครั้งไหม ขึ้นกับเครื่องมือที่ใช้",
            ("REA", "ดู Chrome ที่เปิดค้างไว้ผ่านประตู 9222", "ต้องเปิด", "REA ไม่เปิดเว็บเอง"),
            ("Playwright", "เปิดเบราว์เซอร์ของตัวเองแล้วคุมเอง", "ไม่ต้องเปิด", "บทที่ 2–3 ใช้กดสำรวจ"),
        ) + note(warn_t10),
        cls="mid",
    ))

    # ==================================================================
    # 3 · ภาคปฏิบัติ LAB 1 (หน้า 22–34)
    # ==================================================================
    CTX.update(kicker="", group="LAB 1")
    # หน้า 22: หน้าคั่น LAB 1
    add(E.divider(
        "LAB 1",
        "ติดตั้ง REA แล้วลองใช้",
        "<p>พรอมต์ ① ติดตั้ง ประมาณ %s นาที · พรอมต์ ② ทดสอบ ประมาณ %s นาที · ต้องมี container <code>multi-account-devtool</code> เปิดอยู่ และ <code>yolo1</code> ล็อกอินแล้ว</p>"
        % (t_p1_min, t_p2_min),
        "images/slides/s02-lab1.jpg",
        small="ภาคที่ 2 จาก 2",
    ))

    # ----- พรอมต์ ① ติดตั้ง -----
    CTX.update(kicker="LAB 1 · แนวคิดก่อนพรอมต์ ①", group="LAB 1 · พรอมต์ ① ติดตั้ง")
    # หน้า 23: แนวคิดติดตั้งส่วนกลาง
    add(explain(
        "ติดตั้งที่ส่วนกลางครั้งเดียว ครบทั้ง 2 ฝั่ง ทั้ง 10 บัญชีจึงเห็น REA",
        "img/lab1-t14b-shared-install.png",
        [
            "**ถ้าติดตั้งแยกทีละบัญชี:** ต้องติดตั้ง 10 รอบ",
            "**ติดตั้งที่ส่วนกลาง:** ทุกบัญชีอ่านเครื่องมือและคู่มือร่วมกัน มี 2 ที่ คือฝั่ง Claude Code (`yolo1`–`yolo5`) และฝั่ง Codex (`cyolo1`–`cyolo5`)",
            "**ต้องวางให้ครบทั้ง 2 ที่:** ถ้าวางแค่ฝั่ง Claude Code บัญชี `cyolo1` จะเห็น REA 0 เครื่องมือ",
            "**พรอมต์ ① บอกเพียงเป้าหมาย 3 ข้อ:** เตรียม → ติดตั้ง → ทดสอบ AI อ่านคู่มือทางการแล้วหาวิธีเอง",
        ],
    ))

    # หน้า 24: พรอมต์ ① (ดึงตรงตัวอักษรจาก README)
    CTX["kicker"] = "LAB 1 · พรอมต์ ①"
    add(E.prompt_slides(
        E.prompt_code("① ติดตั้ง", how="วางใน Claude Code Desktop แล้วรอผล"),
        CTX["kicker"],
        "① ติดตั้ง REA (ครั้งเดียว ใช้ได้ทั้ง 10 บัญชี)",
    ))

    # หน้า 25: ผลจริงพรอมต์ ① (ตารางหลักจาก README)
    CTX["kicker"] = "LAB 1 · ผลจริงของพรอมต์ ①"
    add(hi_tbl(
        "setup ใช้ %s วินาที `yolo1` เห็น %s เครื่องมือ ส่วน `cyolo1` ต้องแก้ 1 รอบจึงเห็นครบ" % (sec_setup, n_tools),
        t_r1,
        hi_rows=(2,),
        post=note(p_p1_goal),
        tag="รัน 10 ธ.ค. 2569 · rea-agents %s" % ver_rea,
    ))

    # หน้า 26: cyolo1 0 -> 285 (versus)
    add(S(
        "`cyolo1` เห็น 0 เครื่องมือเพราะ Codex รอแค่ %s วินาที ขยายเป็น %s วินาทีแล้วเห็น %s" % (t_wait_before, t_wait_after, n_tools),
        versus(
            "cyolo1 ถูกถามว่าเห็นเครื่องมือ REA กี่ตัว",
            ("รอบแรก", "Codex รอให้ REA เปิดเครื่อง %s วินาที" % t_wait_before, "0 เครื่องมือ",
             "ครั้งแรกที่เปิด REA ต้องดาวน์โหลดก่อน จึงไม่ทัน"),
            ("หลัง AI หาสาเหตุและแก้", "ขยายเวลารอเป็น %s วินาที แล้วถามใหม่" % t_wait_after, "%s เครื่องมือ" % n_tools,
             "เท่ากับ `yolo1` และทั้ง 2 บัญชีเห็นคู่มือ `reverse-engineer-anything`"),
        ) + note("0 เครื่องมือมีได้อีกสาเหตุ คือวางแค่ฝั่ง Claude Code พรอมต์จึงย้ำ \"ครบทั้ง 2 ฝั่ง\" และข้อ 3 สั่งให้ AI หาสาเหตุและแก้จนเห็น"),
        cls="mid",
    ))

    # หน้า 27: จำนวนเครื่องมือตามเวอร์ชัน (bars)
    den = int(n_71)
    add(S(
        "จำนวนเครื่องมือขึ้นกับเวอร์ชัน ให้ดูว่า 2 ฝั่งเห็นเท่ากันก็พอ",
        bars([
            ("รุ่น %s" % ver_67, "", int(n_67), den, n_67),
            ("รุ่น %s" % ver_68, "ตัวเลขในทฤษฎี T7–T8", int(n_68), den, n_68),
            ("รุ่น %s" % ver_71, "ที่ติดตั้งจริง", int(n_71), den, n_71),
        ]) + note("ถ้าได้เวอร์ชันใหม่กว่า ตัวเลขจะต่างไป ไม่ผิดปกติ"),
        cls="mid",
    ))

    # ----- พรอมต์ ② ทดสอบ -----
    CTX.update(kicker="LAB 1 · แนวคิดก่อนพรอมต์ ②", group="LAB 1 · พรอมต์ ② ทดสอบ")
    # หน้า 28: ป้าย 3 แบบ
    lbl_ok = must_re(r"ยืนยันแล้ว\s*=\s*([^·]+)", p_labels).strip()
    lbl_inf = must_re(r"อนุมาน\s*=\s*([^·]+)", p_labels).strip()
    lbl_unk = must_re(r"ไม่ทราบ\s*=\s*(.+)$", p_labels).strip()
    add(explain(
        "ทุกคำตอบของพรอมต์ ② ต้องติดป้าย 1 ใน 3 แบบ พร้อมรหัสหลักฐานของ REA",
        "img/lab1-t11a-three-labels.png",
        [
            "**ยืนยันแล้ว:** %s" % lbl_ok,
            "**อนุมาน:** %s" % lbl_inf,
            "**ไม่ทราบ:** %s" % lbl_unk,
        ],
        post=note("ตัวอย่างในภาพมาจาก Google Flights ของบทที่ 1 · พรอมต์ ② ให้ `yolo1` สืบ `books.toscrape.com` ร้านหนังสือจำลองที่ทำไว้ให้ฝึกดึงข้อมูล ไม่มีล็อกอิน ไม่มีข้อมูลของคนจริง"),
    ))

    # หน้า 29: พรอมต์ ② (ดึงตรงตัวอักษรจาก README)
    CTX["kicker"] = "LAB 1 · พรอมต์ ②"
    add(E.prompt_slides(
        E.prompt_code("② ทดสอบ", how="วางใน Claude Code Desktop แล้วรอผล"),
        CTX["kicker"],
        "② ทดสอบเว็บที่ 1: ให้ AI ลองสืบเว็บฝึกหัด",
    ))

    # หน้า 30: ภาพหน้าเว็บจริง lab1-books-check.png
    CTX["kicker"] = "LAB 1 · ผลจริงของพรอมต์ ②"
    add(fig(
        "เทียบคำตอบของ `yolo1` กับหน้าเว็บจริง: กรอบเขียวตอบถูก กรอบเทาตอบว่าไม่ทราบ",
        "img/lab1-books-check.png",
        "ภาพหน้าเว็บจริง ถ่าย 10 ธันวาคม 2569 · **กรอบเขียว** = REA ตอบถูก · **กรอบเทา** = REA บอกว่า \"ไม่ทราบ\" · แถบล่างสุดคือท้ายหน้าที่ตัดมาต่อให้เห็นตัวแบ่งหน้า",
        tag="รัน 10 ธ.ค. 2569 · REA %s · %s" % (ver_rea, dur_p2),
    ))

    # หน้า 31: ผลจริงพรอมต์ ② (1/2) โครงของหน้าแรก (กรอบ 1, 2, 3, 9)
    CTX["kicker"] = "LAB 1 · ผลจริงของพรอมต์ ② (1/2)"
    t_r2_part1 = {"head": t_r2["head"], "rows": [r for r in t_r2["rows"] if r[0].strip() in ("1", "2", "3", "9")]}
    add(tbl(
        "โครงของหน้าแรก: `yolo1` ตอบตรงกับหน้าจริงทั้ง 4 กรอบ",
        t_r2_part1,
        post=note("เครื่องมือที่ `yolo1` เลือกเอง %s เราไม่ได้บอกชื่อเครื่องมือเลย" % tools_seq2),
    ))

    # หน้า 32: ผลจริงพรอมต์ ② (2/2) หนังสือเล่มแรก (กรอบ 4–8 และ ข้อ 3 ของพรอมต์)
    CTX["kicker"] = "LAB 1 · ผลจริงของพรอมต์ ② (2/2)"
    t_r2_part2 = {"head": t_r2["head"], "rows": [r for r in t_r2["rows"] if r[0].strip() not in ("1", "2", "3", "9")]}
    add(hi_tbl(
        "หนังสือเล่มแรก: ตอบตรง 4 ช่อง จำนวนดาวตอบว่าไม่ทราบ และข้อ 3 เป็นการอนุมาน",
        t_r2_part2,
        hi_rows=(0, len(t_r2_part2["rows"]) - 1),
        post=note("ป้ายในตาราง วงกลมเขียว = ยืนยันแล้ว · วงกลมเหลือง = อนุมาน · วงกลมขาว = ไม่ทราบ · ทุกข้อมีรหัส `ev_…` และ AI ปิด Chrome พร้อมลบโปรไฟล์ชั่วคราวแล้ว"),
    ))

    # หน้า 33: ข้อสังเกตของพรอมต์ ② (ภาพตัด c01-books-card.png)
    CTX["kicker"] = "LAB 1 · ข้อสังเกตของพรอมต์ ②"
    add(explain(
        "ส่วนที่ REA ไม่ได้เก็บข้อมูลมา AI ตอบว่าไม่ทราบพร้อมเหตุผล และไม่เดาเติม",
        "images/slides/c01-books-card.png",
        [
            "**กรอบ 4 ได้ป้ายไม่ทราบ:** คนมองภาพก็เห็นดาว แต่ REA ไม่ได้เก็บข้อมูลส่วนนั้น AI จึงไม่เดาเติม และบอกเหตุผลว่าทำไมหาไม่ได้",
            "**ข้อ 3 ได้ป้ายอนุมาน:** REA เริ่มดูหลังหน้าโหลดเสร็จแล้ว (Dynamic) จึงบอกได้แค่ว่าตอนนี้มีข้อมูล บอกไม่ได้ว่ามาถึงตอนไหน",
            "**รหัส `ev_…` คือใบเสร็จ:** บอกว่าคำตอบมาจาก REA จริง ถ้าไม่มีรหัสนี้แปลว่า AI ใช้วิธีอื่นตอบ",
        ],
        post=note("ส่วนหนึ่งของภาพหน้าเว็บจริงในหน้า 30", label="ที่มา"),
    ))

    # พรอมต์ ③: ทดสอบเว็บที่ 2 Google Flights (เพิ่มเมื่อ 2026-12-10 · ลำดับเดียวกับพรอมต์ ②)
    p_r3 = ptext(para("③ ทดสอบ", "✅"))
    dur_p3 = must_re(r"ใช้เวลา\s*([^)·]+)", p_r3).strip()
    t_r3 = table("③ ทดสอบ", "#")
    tools_seq3 = must_re(r"เลือกเอง:\s*([^·]+)", ptext(para("③ ทดสอบ", "เครื่องมือที่"))).strip()
    CTX["kicker"] = "LAB 1 · พรอมต์ ③"
    add(E.prompt_slides(
        E.prompt_code("③ ทดสอบ", how="วางใน Claude Code Desktop แล้วรอผล"),
        CTX["kicker"],
        "③ ทดสอบเว็บที่ 2: ให้ AI ลองสืบ Google Flights",
    ))
    CTX["kicker"] = "LAB 1 · ผลจริงของพรอมต์ ③"
    add(fig(
        "เทียบคำตอบของ `yolo1` กับ Google Flights จริง: 9 กรอบตอบถูก ปุ่มดูเที่ยวบินเพิ่มเติมตอบว่าไม่ทราบ",
        "img/lab1-gflights-check.png",
        "ภาพหน้าเว็บจริง ถ่าย 10 ธันวาคม 2569 · **กรอบเขียว** = REA ตอบถูก · **กรอบเทา** = REA บอกว่า \"ไม่ทราบ\" · ราคาเปลี่ยนตามวันที่ค้น",
        tag="รัน 10 ธ.ค. 2569 · REA %s · %s" % (ver_rea, dur_p3),
    ))
    head3 = ("1", "2", "3", "4")
    add(tbl(
        "โครงของหน้าผลค้นหา: `yolo1` ตอบตรงกับหน้าจริงทั้ง 4 กรอบ",
        {"head": t_r3["head"], "rows": [r for r in t_r3["rows"] if r[0].strip() in head3]},
        post=note("เครื่องมือที่ `yolo1` เลือกเอง %s" % tools_seq3),
    ))
    rows3b = [r for r in t_r3["rows"] if r[0].strip() not in head3]
    add(hi_tbl(
        "เที่ยวบินใบแรก: ตอบตรง 5 ช่อง ปุ่มดูเที่ยวบินเพิ่มเติมตอบว่าไม่ทราบ",
        {"head": t_r3["head"], "rows": rows3b},
        hi_rows=(len(rows3b) - 2, len(rows3b) - 1),
        post=note("คำถามชุดเดียวกับพรอมต์ ② แต่หน้าเว็บซับซ้อนกว่ามาก `yolo1` จึงใช้เครื่องมือมากกว่า และส่วนที่ไม่ได้กดดู REA บอกไม่ได้"),
    ))

    # หน้า 34: เว็บฝึกหัด vs Google Flights (versus)
    add(S(
        "คำถามชุดเดียวกัน Google Flights ซับซ้อนกว่าเว็บฝึกหัด แต่ REA ตอบได้ทั้งคู่",
        versus(
            "ข้อมูลอยู่ตรงไหนของหน้าเว็บ",
            ("พรอมต์ ③ · Google Flights", "ฝังข้อมูลไว้ในชุด ds:1 ใน <script> ของหน้า", "ซับซ้อน", "เครื่องมือ REA 5 ตัว"),
            ("พรอมต์ ② · books.toscrape.com", "ข้อมูลอยู่ในหน้าเว็บตรง ๆ", "อ่านง่าย", "เครื่องมือ REA 3 ตัว"),
        ) + note("บทที่ 1 ใช้ REA ชุดเดียวกันนี้สืบ Google Flights ต่อจนสร้างแอปของเราเอง"),
        cls="mid",
    ))

    # ==================================================================
    # 4 · สรุปและจบบท (หน้า 35–36)
    # ==================================================================
    CTX.update(kicker="สรุปบทที่ 0", group="จบบท")
    # หน้า 35: สรุปหัวใจของบท
    add(S(
        "จบบทที่ 0 มีครบ 3 อย่าง: เข้าใจทฤษฎี มี REA ใน container และลองสืบเว็บจริง 2 เว็บแล้ว",
        '<div style="margin:auto 0">' + '<p class="bigq">ไม่มีโค้ด ไม่ได้แปลว่าไม่มีข้อมูล<br>สิ่งที่ได้คือ<em>ความเข้าใจ</em> ไม่ใช่สำเนาโค้ด</p>'
        + note("Reverse Engineering = สังเกต → วิเคราะห์ → สร้างของเราเอง ยืมแนวคิด ไม่ลอก ไม่เจาะ ไม่แก้") + "</div>",
        cls="",
    ))

    # หน้า 36: จบบทที่ 0
    CTX.update(kicker="", group="จบบท")
    add(E.divider(
        "จบบทที่ 0",
        "พร้อมแล้ว → บทที่ 1 · ใช้ REA สืบ Google Flights แล้วสร้างแอป",
        '<p>อ่านเพิ่มเติม: <a href="README.md" target="_blank" rel="noopener">README.md ของบทนี้</a>'
        ' · ถัดไป: <a href="../01_REA_Basics_Flight/README.md" target="_blank" rel="noopener">บทที่ 1 · ใช้ REA สืบ Google Flights แล้วสร้างแอป</a></p>'
        '<p>แหล่งที่มาทฤษฎี: Code With Aarohi · REA MCP Explained + Live Demo · REA: <code>github.com/morluto/rea</code> (npm <code>rea-agents</code>)</p>',
        "images/slides/s03-closing.jpg",
    ))

    return E.SL


# หน้า "ภาพ + ขั้นตอน": ซ่อนคำอธิบายไว้ก่อนให้ภาพเต็มหน้า กดปุ่ม "คำอธิบาย" (หรือคีย์ N) จึงแสดง
# (ผู้สอนสั่งเมื่อ 2026-12-10: ภาพอธิบายได้เองอยู่แล้ว ข้อความเยอะทำให้ดูยาก)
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
  function setup(){
    document.querySelectorAll('section.slide').forEach(function(s){
      if(!s.querySelector('.ex .side') || !s.querySelector('.ex .fig')) return;
      s.classList.add('notes-off');
      var b=document.createElement('button'); b.className='notesbtn'; b.type='button';
      b.textContent='คำอธิบาย (N)';
      b.addEventListener('click',function(e){ e.stopPropagation(); s.classList.toggle('notes-off'); s.classList.toggle('notes-on'); });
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


if __name__ == "__main__":
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    slides = build()
    # หน้าที่ผู้สอนสั่งตัด (เลขหน้าของเด็ค 36 หน้าฉบับแรก · สั่งเมื่อ 2026-12-10)
    # 9 = T4 (.exe / Ghidra ไม่ใช่เว็บ) · 13 = T6 · หน้า 34 เป็นต้นไปเลื่อนไป 4 หน้าเพราะเพิ่มพรอมต์ ③
    DROP_PAGES = {2, 4, 9, 11, 13, 19, 21, 22, 23, 25, 26, 27, 28}
    assert len(slides) == 40, "จำนวนหน้าก่อนตัดเปลี่ยนไป (%d) ตรวจ DROP_PAGES ใหม่" % len(slides)
    slides = [x for i, x in enumerate(slides, 1) if i not in DROP_PAGES]
    # คำที่เบราว์เซอร์ชอบตัดกลางคำ: ใส่ word joiner (U+2060) ให้อยู่บรรทัดเดียวกัน (ไม่แตะหน้าพรอมต์)
    KEEP = ["เครื่องมือ", "ที่สุด", "ชั่วโมง", "นาที", "วินาที"]
    for x in slides:
        if x.get("cls") == "pslide":       # พรอมต์: ตัวอักษรเล็กลง อ่านง่ายขึ้น
            x["maxfs"] = 0.95
            continue
        if "body" in x:
            for w in KEEP:
                x["body"] = x["body"].replace(w, "⁠".join(w))
            x["body"] = re.sub(r"(\d) (นาที|วินาที|ชั่วโมง)", lambda m: m.group(1) + " " + m.group(2), x["body"])
    E.write(slides, out=OUT, title="ทฤษฎี REA + ติดตั้งและทดลองใช้")
    add_hidden_notes(OUT)


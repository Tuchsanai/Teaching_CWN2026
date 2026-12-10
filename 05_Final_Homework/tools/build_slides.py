#!/usr/bin/env python3
"""สร้างสไลด์ 05_Final_Homework_Slides.html (อธิบายโจทย์การบ้านปลายภาค)

  python tools/build_slides.py            (รันจากโฟลเดอร์ 05_Final_Homework หรือที่ใดก็ได้)

ที่มาของเนื้อหา
- ตาราง โค้ด ค่าเป้าหมาย SLO กติกา และตัวอย่างคำนวณ: อ่านจาก README.md และ problems/*.md ตอนสร้าง (ไม่พิมพ์ตัวเลขซ้ำ)
- ภาพอธิบายและขั้นตอนข้างภาพ: tools/slides_figures.py (ภาพอยู่ที่ image/slides/)
- ภาพปกของโจทย์ ภาพตัวอย่างข้อมูลจริง และแผนภาพระบบ: ภาพเดิมของการบ้าน (image/ และ problems/image/)
"""
import html, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slides_engine as E
from slides_engine import (md, sec, walk, table, codes, para, CTX, add, note, fig, explain, tiles, tbl, code, bars, plain)
from slides_figures import FIGS

S = E.slide
FIG = {f["img"]: f for f in FIGS}
OUT, TITLE = "05_Final_Homework_Slides.html", "แบบทดสอบจบการศึกษา Teaching CWN · Slides"
IMG = "image/slides/%s.jpg"

PROBLEMS = ["01_roadcount", "02_voice_of_customer", "03_invoiceflow", "04_shopsnap", "05_supporttriage",
            "06_stormeye", "07_sitegate", "08_receiptrush", "09_bloodcount", "10_coolercheck"]


def nfig(key, post=""):
    f = FIG[key]
    return explain(f["title"], IMG % key, f["steps"], post)


def photo(key):
    return IMG % key


def sub_table(t, keep, cols=None, exact=False):
    """ตารางย่อยจากตารางของ README: เลือกแถวที่คอลัมน์แรกตรงกับ (exact) หรือขึ้นต้นด้วยค่าใน keep และเลือกคอลัมน์"""
    hit = (lambda c, k: plain(c).strip() == k) if exact else (lambda c, k: plain(c).startswith(k))
    rows = [r for r in t["rows"] if any(hit(r[0], k) for k in keep)]
    cols = cols or list(range(len(t["head"])))
    return {"t": "table", "head": [t["head"][c] for c in cols], "rows": [[r[c] for c in cols] for r in rows]}


def bold_num(cell):
    m = re.search(r"\*\*([^*]+)\*\*", cell)
    return m.group(1) if m else cell


# ------------------------------------------------------------------ อ่านข้อมูลของโจทย์ 10 ข้อ
def read_problem(name):
    E.load("problems/%s.md" % name)
    h1 = E.SECS[0]["text"]                                     # "โจทย์ 1 · RoadCount — นับรถจากภาพถนน"
    m = re.match(r"โจทย์ (\d+) · (\S+) — (.+)$", h1)
    p = {"file": name, "n": int(m.group(1)), "name": m.group(2), "what": m.group(3)}
    story = next(b for b in sec("1.") if b["t"] == "p")["lines"]
    p["story"] = story[0]
    ds = table("2.", "เรื่อง")
    p["data"] = [(r[0], r[1]) for r in ds["rows"] if plain(r[0]) in ("ชุดเทรน", "Validation", "ข้อห้าม", "ชุดวัดผลลับ")]
    model = {plain(r[0]): r[1] for r in table("3.", "เรื่อง")["rows"]}
    p["track"] = model["แทร็ก"]
    p["base_model"] = model["โมเดลตั้งต้น"]
    p["baseline"] = model["Baseline"]
    samp = sec("ตัวอย่างข้อมูลจริง")
    img = next((b for b in samp if b["t"] == "img"), None)
    p["sample_img"] = "problems/" + img["src"] if img else None
    st = next((b for b in samp if b["t"] == "table"), None)
    p["sample_tbl"] = st
    p["answer"] = next(b for b in walk(sec("4.")) if b["t"] == "code")["text"].split("\n")
    p["defs"] = [" ".join(b["lines"]) for b in sec("4.") + sec("5.") if b["t"] == "p"
                 and (b["lines"][0].startswith("กำหนด") or b["lines"][0].startswith("**ความน่าจะเป็น"))]
    p["defs"] += [x for b in sec("4.") + sec("5.") if b["t"] == "ul" for x in b["items"] if " = " in x]
    p["rules"] = table("5.", "รหัส")
    p["red"] = next(b for b in sec("5.") if b["t"] == "p" and "เกณฑ์สีแดง" in b["lines"][0])["lines"][0]
    s6 = sec("6.")
    mt = next(b for b in s6 if b["t"] == "table" and plain(b["head"][0]) == "ตัวชี้วัด")
    main = next(r for r in mt["rows"] if "ตัวชี้วัดหลัก" in r[0])
    p["metric"] = re.search(r"`([^`]+)`", main[0]).group(1)
    p["metric_row"] = main
    tabs = [b for b in s6 if b["t"] == "table" and b is not mt]
    p["ex_title"] = next(b for b in s6 if b["t"] == "p" and "ตัวอย่างคำนวณ" in b["lines"][0])["lines"][0]
    p["ex_tbl"] = tabs[-1] if tabs else None
    p["ex_defs"] = [b["lines"][0] for b in s6 if b["t"] == "p" and b["lines"][0].startswith("กำหนด")]
    p["ex_res"] = next(b for b in s6 if b["t"] == "ul")["items"]
    q = table("7.", "เรื่อง")["rows"]
    p["target"] = bold_num(q[0][1])
    p["diff"] = bold_num(q[1][1])
    p["slo"] = [(plain(r[0]), r[1]) for r in table("8.", "SLO")["rows"]]
    return p


def problem_slides(p):
    n, a = p["n"], p["track"] == "A"
    CTX.update(kicker="โจทย์ข้อ %d · %s · แทร็ก %s" % (n, p["name"], p["track"]), group="โจทย์ข้อ %d · %s" % (n, p["name"]))
    cover = "problems/image/%02d-cover.jpg" % n
    slo = p["slo"]
    if a:
        slo_item = ("SLO p95 ของ `latency_ms`", bold_num(slo[0][1]), "และ error rate < 1%", "")
    else:
        slo_item = ("SLO p95 ของ `ttft_ms`", bold_num(slo[0][1]), "p5 ของ `speed_tps` " + plain(slo[1][1]) + " · error rate < 1%", "")
    add(E.hero(CTX["kicker"], "ข้อ %d · %s — %s" % (n, p["name"], p["what"]), cover, [
        ("ตัวชี้วัดหลัก `%s` บนชุดวัดผลลับ" % p["metric"], "≥ " + p["target"], "ค่าเป้าหมาย (C2c)", ""),
        ("เทรนแล้วดีกว่า Baseline", "+" + p["diff"], "ส่วนต่างขั้นต่ำ (C2b)", ""),
        slo_item], post=note(p["story"], label="เรื่องราว")))

    # ข้อมูลจริง + สิ่งที่ระบบตอบ
    steps = ["**%s** %s" % (plain(k), v) for k, v in p["data"]]
    steps.append("**โมเดลตั้งต้น** %s · **Baseline** %s" % (p["base_model"], p["baseline"].split(" · ")[0]))
    side = "".join('<div class="stp"><span class="n">%d</span><span>%s</span></div>' % (k + 1, md(x)) for k, x in enumerate(steps))
    if n == 8:   # ภาพเต็มมี 6 ใบ ตัวอักษร JSON เล็กเกินไปบนจอฉาย: ตัดเฉพาะ 2 ใบแรก (ไม่แก้พิกเซล)
        p["sample_img"] = "image/slides/s08-samples-crop.jpg"
    if p["sample_img"]:
        left = E.img_tag({"t": "img", "src": p["sample_img"], "alt": "ตัวอย่างข้อมูลจริงของโจทย์ข้อ %d" % n})
    else:
        t = p["sample_tbl"]
        left = E.table_html({"t": "table", "head": t["head"], "rows": t["rows"][:5]})
    add(S("ข้อ %d · Dataset ที่ใช้เทรนและวัดผล" % n,
          '<div class="ex"><div class="fig">%s</div><div class="side fitbox">%s</div></div>' % (left, side), maxfs=1.2))

    # คำตอบ JSON + กติกา R1–R4
    if a:
        lead = "เว็บนับกรอบที่ `conf` ≥ `conf_threshold` เป็น `answer` เช่น"
    else:
        lead = "คำตอบของโมเดลถูกแปลงเป็น `answer` เช่น"
    pre = '<p>%s <code>%s</code>%s</p>' % (md(lead), E.esc(p["answer"][0]),
                                          "" if a else md(" · `conf_pct` คิดจาก logprobs ห้ามให้โมเดลพิมพ์เอง"))
    pre += "".join("<p>%s</p>" % md(x) for x in p["defs"])
    add(tbl("ข้อ %d · เว็บแปลงคำตอบเป็นสถานะด้วยกติกา R1–R4" % n, p["rules"], pre=pre,
            post=note("หลายกติกาชนกันใช้ G7: `INVALID` > `ALERT` > `WARN` > `OK` · " + p["red"].replace("**", ""), label="ลำดับสถานะ"),
            tag="problems/%s.md · หัวข้อ 5" % p["file"]))

    # ตัวชี้วัดหลัก + ตัวอย่างคำนวณด้วยมือ
    formula = p["metric_row"][1].replace("ทั้ง 3 ช่องข้างบน", "ทั้ง 3 ช่อง (`invoice_no` · `invoice_date` · `gross_c`)")
    pre = "<p>%s</p>" % md("**`%s`** = %s · ปัด%s" % (p["metric"], formula, p["metric_row"][2]))
    pre += "".join("<p>%s</p>" % md(x) for x in p["ex_defs"])
    pre += "<p>%s</p>" % md(p["ex_title"])
    post = "<ul>%s</ul>" % "".join("<li>%s</li>" % md(x) for x in p["ex_res"])
    if p["ex_tbl"] is None:
        add(S("ข้อ %d · วัดด้วย `%s` คำนวณมือได้ทุกตัว" % (n, p["metric"]), pre + post, cls="mid",
              tag="problems/%s.md · หัวข้อ 6" % p["file"]))
        return
    add(tbl("ข้อ %d · วัดด้วย `%s` คำนวณมือได้ทุกตัว" % (n, p["metric"]), p["ex_tbl"], pre=pre, post=post,
            tag="problems/%s.md · หัวข้อ 6" % p["file"]))


def build():
    probs = [read_problem(x) for x in PROBLEMS]
    E.load("README.md")

    # ===== เปิด
    CTX.update(kicker="", group="เริ่มต้น")
    add(E.cover("แบบทดสอบจบการศึกษา Teaching CWN", "เทรนโมเดล เปิดบริการบน 2 GPU และพิสูจน์ด้วยหลักฐาน", "image/cover.jpg",
                small="CWN · งานรายบุคคล · แทร็ก A 1 ข้อ + แทร็ก B 1 ข้อ"))
    CTX["kicker"] = "ภาพรวมของการบ้าน"
    add(E.hero(CTX["kicker"], "งานรายบุคคล ตรวจจากหลักฐานใน GitHub เท่านั้น", photo("p07-grading"), [
        ("ข้อที่ต้องส่งต่อ 1 คน", "2", "แทร็ก A 1 ข้อ + แทร็ก B 1 ข้อ ผู้สอนสุ่มให้", ""),
        ("คะแนนเต็ม", "100", "เฉลี่ยของ 2 ข้อ · แต่ละข้อตรวจ 7 หมวด: A · B · M · C · D · V · E", ""),
        ],
        post=note("หลักฐานไม่ครบ = ไม่ได้คะแนนหัวข้อนั้น ไม่มีการให้คะแนนจากคำอธิบายแทนหลักฐาน", label="กติกาข้อแรก")))
    add(nfig("n27-assign"))
    rm = codes("README.md ของ repository ที่ส่ง")
    cols = "".join('<div class="col"><p><code>cwn-id3-track-%s/README.md</code> · แทร็ก %s</p>%s</div>'
                   % (k.lower(), k, E.pre_html(c["text"], "text")) for k, c in zip("AB", rm))
    add(E.slide("README.md ของทั้ง 2 repository: ชื่อ-นามสกุลของพนักงาน และข้อที่ทำทั้ง 2 แทร็ก",
                '<p>ตัวอย่าง: พนักงานเลขผู้สอบ 3 ได้ข้อ 7 SiteGate (แทร็ก A) และข้อ 4 ShopSnap (แทร็ก B)</p>'
                '<div class="cols">%s</div>' % cols +
                note("ข้อความเหมือนกันทั้ง 2 repository ต่างกันแค่บรรทัด \"repository นี้\" · ชื่อ-นามสกุลและรหัสพนักงานตรงกับทะเบียนพนักงาน · "
                     "ข้อของแทร็ก A และแทร็ก B ตรงกับผลสุ่มที่ประกาศในวัน T0", label="กติกา")))
    # โจทย์ 10 ข้อ (แทร็ก A 4 · แทร็ก B 6) ต่อจากหน้าวิธีส่ง README.md ทันที
    # ภาพและคำอธิบายของแต่ละข้ออ่านจากตารางภาพของ README (ช่อง <td> ละ 1 ข้อ)
    readme = open("README.md", encoding="utf-8").read()
    cells = {}
    for c in re.findall(r"<td[^>]*>(.*?)</td>", readme, re.S):
        img = re.search(r'<img src="([^"]+)"', c)
        num = re.search(r"<h3>.*?ข้อ (\d+) · ", c)
        model = re.search(r"<b>แทร็ก ([AB])</b> · ([^<]+)<br>", c)
        if img and num and model:
            cells[int(num.group(1))] = {"img": img.group(1), "track": model.group(1), "model": model.group(2).strip()}

    def problem_grid(track, ncols):
        items = []
        for p in probs:
            c = cells[p["n"]]
            if c["track"] != track:
                continue
            items.append(
                '<div><img src="%s" alt="ภาพจำลองของโจทย์ข้อ %d %s" style="width:100%%;height:%dpx;object-fit:cover;border-radius:8px">'
                '<p style="margin:.35em 0 0"><b>ข้อ %d · %s</b></p>'
                '<p style="margin:.1em 0 0;font-size:.82em;line-height:1.35">%s</p>'
                '<p style="margin:.2em 0 0;font-size:.78em;color:var(--muted)">%s<br><code>%s</code> ≥ %s</p></div>'
                % (c["img"], p["n"], p["name"], 250 if ncols == 4 else 150, p["n"], p["name"], html.escape(p["what"]),
                   html.escape(c["model"]), p["metric"], p["target"]))
        return ('<div style="display:grid;grid-template-columns:repeat(%d,minmax(0,1fr));gap:22px 26px">%s</div>'
                % (ncols, "".join(items)), len(items))

    grid_a, na = problem_grid("A", 4)
    grid_b, nb = problem_grid("B", 3)
    add(E.slide("โจทย์ 10 ข้อ · แทร็ก A %d ข้อ: ตรวจจับและนับวัตถุในภาพด้วย YOLO11s" % na,
                "<p>แต่ละคนได้แทร็ก A 1 ข้อจากนี้ · กดที่ชื่อข้อใน README เพื่อเปิดไฟล์โจทย์เต็ม</p>" + grid_a,
                tag="README.md · โจทย์ 10 ข้อ"))
    add(E.slide("โจทย์ 10 ข้อ · แทร็ก B %d ข้อ: อ่านภาพหรือข้อความด้วย Qwen3 + LoRA" % nb,
                "<p>แต่ละคนได้แทร็ก B 1 ข้อจากนี้</p>" + grid_b, tag="README.md · โจทย์ 10 ข้อ"))
    GH = "https://github.com/Tuchsanai/Teaching_CWN2026/tree/main/03_week03/02_VastAi_Application/"
    # ภาพ 2 แทร็ก + ลิงก์บทเรียนใต้ภาพ (ซ้าย = แทร็ก A → LAB 6 · ขวา = แทร็ก B → LAB 7)
    f = FIG["n03-tracks"]
    side = "".join('<div class="stp"><span class="n">%d</span><span>%s</span></div>' % (k + 1, E.md(x)) for k, x in enumerate(f["steps"]))
    links = ('<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:10px;font-size:.8em;text-align:center">'
             '<div>แทร็ก A อ่านต่อ: <a href="%slab6_microbatch_lb" target="_blank" rel="noopener"><b>LAB 6</b> · Micro-batching</a></div>'
             '<div>แทร็ก B อ่านต่อ: <a href="%slab7_llm_serving_lb" target="_blank" rel="noopener"><b>LAB 7</b> · LLM Serving</a></div>'
             '</div>') % (GH, GH)
    img = E.img_tag({"t": "img", "src": IMG % "n03-tracks", "alt": E.plain(f["title"])})
    add(E.slide(f["title"], '<div class="ex"><div class="fig" style="flex-direction:column">%s%s</div><div class="side fitbox">%s</div></div>'
                % (img, links, side), maxfs=1.25))
    add(nfig("n01-goals"))
    add(explain("พิสูจน์ว่าทำจริง: Playwright จับหน้า Vast.ai + log การเทรนทุก 20 วินาที",
                "image/live-dashboard.jpg", [
        "**เช่า GPU จริง**: Playwright จับหน้า **Instances** ของ Vast.ai ที่เห็นป้ายเครื่องของข้อนั้นและ 2 GPU (ช่องซ้ายบน) · หลังลบเครื่องอัดหน้า Billing เป็น `vast_backcheck.mp4`",
        "**เทรนจริง**: ภาพเดียวกันต้องเห็น `nvidia-smi` และกราฟ loss กับตัวชี้วัดของโจทย์จาก log การเทรน",
        "Playwright จับภาพ **ทุก 20 วินาที** ตลอดการเทรน แล้วรวมเป็นวิดีโอ `train.mp4` · **เทรนได้ไม่เกิน 1 ชั่วโมงต่อข้อ** (≤ 180 ภาพ)",
        "**เว็บใช้งานได้จริง**: Playwright อัดการใช้งานเว็บเป็น GIF ทุกฉาก (`gpu-e2e.gif` · `gpu-load.gif` · `gpu-failover.gif` · GIF ของทุก Test Case)"],
        post=note("ทำครบทั้งข้อแทร็ก A และข้อแทร็ก B · หลักฐานไม่ครบ = ไม่ได้คะแนนหัวข้อนั้น", label="สำคัญ")))
    add(nfig("n02-flow"))
    add(fig("ส่งงานด้วย repository แบบ Public 2 อัน และ tag `hw-final`", "image/submit-steps.jpg",
            "ทำกับ repository ของทั้ง 2 ข้อ · ผู้ตรวจดู 3 อย่างของแต่ละ repository ณ เวลากำหนดส่ง: commit ของ tag `hw-final` · branch `evidence-live` · asset ของ Release `hw-final`"))

    # ===== โจทย์ 10 ข้อ
    CTX.update(kicker="", group="โจทย์ 10 ข้อ")
    add(E.divider("ภาค 1", "โจทย์ 10 ข้อ ต่างกันที่ข้อมูล โมเดล และกติกา",
                  "<p>ทุกข้อมีโครงเดียวกัน · กดที่ชื่อข้อใน README เพื่อเปิดไฟล์โจทย์เต็ม</p>", photo("p01-problems")))
    CTX["kicker"] = "ภาค 1 · โจทย์ 10 ข้อ"
    for p in probs:
        problem_slides(p)

    # ===== ระบบที่ต้องสร้าง
    CTX.update(kicker="", group="ระบบที่ต้องสร้าง")
    add(E.divider("ภาค 2", "ระบบ 2 ฝั่งคุยกันด้วย HTTP โดยตรง ไม่มีโบรกเกอร์ข้อความ",
                  "<p>เครื่องเรา (เว็บ · PostgreSQL · Dispatcher) · เครื่องที่เช่า 1 โหนด × 2 GPU (NGINX · โมเดล)</p>", photo("p02-system")))
    CTX["kicker"] = "ภาค 2 · ระบบที่ต้องสร้าง"
    add(fig("เครื่องเรากับเครื่องที่เช่า 1 โหนด × 2 GPU", "image/system-architecture.jpg",
            "NGINX พอร์ต **8080** เป็นพอร์ตเดียวที่เปิดออกอินเทอร์เน็ต · ตรวจ API key · `least_conn` · Passive Failover"))
    add(nfig("n04-path"))
    add(nfig("n05-mustknow"))
    add(tbl("โหมดจำลองใช้ทดสอบฟรี โหมด GPU ใช้ในระยะ M และ C", table("ระบบมี 2 โหมด", "ส่วน"), tag="README.md · ระบบมี 2 โหมด"))
    add(fig("6 ระยะของงาน เช่า GPU เฉพาะระยะ M และ C", "image/system-lifecycle.jpg",
            "เช่าเครื่องเมื่อเริ่มระยะ M และลบเครื่องเมื่อจบระยะ C · ระยะ D ทำขนานได้เพราะใช้โหมดจำลอง"))

    # ===== กติกากลาง
    CTX.update(kicker="ภาค 2 · กติกากลาง G1–G12", group="กติกากลาง G1–G12")
    g = table("กติกากลาง", "รหัส")
    add(tbl("กติกาขนาดชุดและการปฏิเสธ: ผิดข้อใด ปฏิเสธทั้งชุด", sub_table(g, ["G1", "G2", "G3"], [0, 1, 3], exact=True),
            post=note("จำนวนตัวอักษรนับเป็น Unicode code point หลังตัดช่องว่างหัวท้าย", label="วิธีนับ"), tag="README.md · กติกากลาง"))
    add(nfig("n06-g4"))
    add(nfig("n08-g5"))
    add(nfig("n07-g6"))
    add(tbl("สถานะ การแก้ผล และรายงานรายวัน", sub_table(g, ["G7", "G8", "G9", "G10"], [0, 1, 2], exact=True),
            post=note("ค่าขอบที่เป็นทศนิยมหรือร้อยละ ให้เทียบด้วยจำนวนเต็ม (0.80 เทียบเป็น 80)", label="วิธีเทียบ"), tag="README.md · กติกากลาง"))
    nonce = codes("ค่าที่ได้จาก nonce")[0]["text"]
    add(code("nonce ของแต่ละข้อกำหนด seed และลำดับของชุดวัดผลลับ", nonce, "python",
             post=note("ผู้ใช้จำลองคนที่ `u` ส่งคำขอครั้งที่ `j` ด้วยรายการ `ORDER[(u + j) % len(ORDER)]`", label="ตอนยิงโหลด")))

    # ===== งานที่ต้องทำ 6 ระยะ
    CTX.update(kicker="", group="งานที่ต้องทำ 6 ระยะ")
    add(E.divider("ภาค 3", "งานที่ต้องทำ 6 ระยะ ทุกขั้นมีไฟล์ที่ต้องส่ง",
                  "<p>พรอมต์ที่ใช้จริงเก็บใน <code>hw/PROMPTS.md</code> · รหัสของขั้นตรงกับรหัสในเกณฑ์คะแนน</p>", photo("p03-phases")))
    CTX["kicker"] = "ภาค 3 · งานที่ต้องทำ"
    for k in ("n10-phaseA", "n11-phaseB", "n12-phaseM", "n13-phaseC", "n14-phaseD", "n15-phaseE"):
        add(nfig(k))

    # ===== การวัด
    CTX.update(kicker="", group="การวัดคุณภาพและ Serving")
    add(E.divider("ภาค 4", "วัดคุณภาพบนชุดวัดผลลับ และวัดความจุด้วย protocol ตายตัว",
                  "<p>ทุกการวัดรันบนเครื่องที่เช่า และยิงผ่าน NGINX ที่ <code>http://127.0.0.1:8080</code> เสมอ</p>", photo("p04-measure")))
    CTX["kicker"] = "ภาค 4 · การวัด"
    add(nfig("n16-hidden"))
    add(nfig("n17-configs"))
    sv = table("การวัด Serving", "เรื่อง")
    add(tbl("ผู้ใช้จำลองแบบ closed-loop เพิ่มทีละขั้นจนไม่ผ่าน SLO 2 ขั้นติดกัน",
            sub_table(sv, ["ผู้ใช้จำลอง", "ขั้นผู้ใช้", "ระยะเวลา", "กติกาหยุด", "SLO ของ 1 ขั้น"]), tag="README.md · การวัด Serving"))
    add(S("ความจุของ 1 แบบ = ค่า N สูงสุดในขั้นที่ผ่าน SLO",
          '<p class="bigq">p(q) = xs[ceil(q × len(xs)) − 1]</p>' +
          tiles([("p95 ของ 20 ค่า", "ลำดับที่ 19", "ceil(0.95 × 20) = 19", ""),
                 ("p5 ของ 20 ค่า", "ลำดับที่ 1", "ceil(0.05 × 20) = 1", ""),
                 ("ค่าใน `summary.json`", "≤ 1%", "ต่างจากที่ `hw_checker` คำนวณ · ความจุต้องเท่ากันพอดี", "warn")]) +
          note("percentile แบบ nearest-rank บนคำขอที่นับและสำเร็จ · คำขอที่นับ = `t_start` อยู่ใน [เริ่มขั้น + 10 วินาที, เริ่มขั้น + 70 วินาที)",
               label="นิยาม"), cls="mid", tag="README.md · นิยามที่ hw_checker ใช้"))
    add(nfig("n18-failover"))

    # ===== ระบบหลักฐาน
    CTX.update(kicker="", group="ระบบหลักฐาน")
    add(E.divider("ภาค 5", "ระบบหลักฐาน: ทำให้การปลอมยากและนานกว่าทำจริง",
                  "<p>ข้อมูลที่ไม่รู้ล่วงหน้า · เวลาฝั่ง server ของ GitHub · ความสอดคล้องข้ามไฟล์ · การเทียบข้ามงานของทุกคน</p>", photo("p05-evidence")))
    CTX["kicker"] = "ภาค 5 · ระบบหลักฐาน"
    add(fig("หลักฐานไหลจากเครื่องที่เช่าขึ้น GitHub ระหว่างทำงาน", "image/evidence-system.jpg",
            "`recorder.py` ของผู้สอนบันทึก heartbeat แล้ว push สด · `hw_checker` ตรวจ K1–K15 โดยไม่ใช้โมเดลและไม่ใช้ GPU"))
    add(tbl("หลักฐาน 5 ชั้น แต่ละชั้นพิสูจน์คนละเรื่อง", table("หลักฐาน 5 ชั้น", "ชั้น"), tag="README.md · หลักฐาน 5 ชั้น"))
    add(nfig("n19-before"))
    rec = codes("ขั้นที่ 2")[0]["text"]
    add(code("เปิด recorder เป็นงานแรกบนเครื่องที่เช่า", rec, "bash",
             post=note("token พิมพ์ใน shell เท่านั้น ไม่เขียนลงไฟล์ใน repository · ห้ามแก้ `recorder.py`", label="ข้อห้าม")))
    add(nfig("n20-chain"))
    add(nfig("n21-phase"))
    dash = table("ขั้นที่ 4", "ช่อง")
    add(explain("Live Training Dashboard 4 ช่อง ถูกจับภาพทุก 20 วินาที", "image/live-dashboard.jpg",
                ["**%s** %s" % (re.sub(r"^\d+ ", "", plain(r[0])), r[1]) for r in dash["rows"][:4]],
                note("ฉีด CSS เบลออีเมล ยอดเงิน และ API key ก่อนจับทุกภาพ · ภาพจำลอง ตัวเลขในภาพไม่ใช่ผลจริง", label="ข้อควรระวัง")))
    add(S("timelapse ของการเทรน 60 นาที ดูจบใน 3 นาที", tiles([
        ("จับภาพทุก", "20 วินาที", "JPEG quality 70 กว้าง 1280 px", ""),
        ("ภาพต่อช่วง `train`", "≤ 180", "ช่วง `train` ไม่เกิน 60 นาที", ""),
        ("วิดีโอ 1 fps", "≤ 3 นาที", "`train.mp4` · `eval.mp4` ไฟล์ละ ≤ 10 MB", "")]) +
        note("ภาพที่ไปถึงเครื่องที่เช่าช้ากว่า 60 วินาทีหลังเวลาในภาพถือว่าไม่อยู่ในโซ่ (K15)", label="เงื่อนไข"),
        cls="mid", tag="README.md · ขั้นที่ 4"))
    add(tbl("เพดานขนาดไฟล์หลักฐานที่ GitHub รับได้", table("ขั้นที่ 4", "ไฟล์"),
            post=note("MP4 เกิน 10 MB ให้เพิ่ม `-crf` เป็น 32 หรือลดความกว้างเป็น 960 · timelapse ใช้ MP4 ไม่ใช้ GIF", label="แก้ขนาด"),
            tag="README.md · เพดานขนาดไฟล์"))
    add(nfig("n22-gifs"))
    add(nfig("n23-teardown"))
    add(nfig("n24-backcheck"))
    add(code("ล็อก NGINX รูปแบบเดียวกันทุกงาน ช่องสุดท้ายคือป้ายเครื่อง", codes("รูปแบบล็อก NGINX")[0]["text"], "text",
             post=note("ผู้เรียกอ่าน `X-Request-Id` และ `X-Upstream` จากคำตอบแล้วบันทึกตามที่ได้รับ ไม่สร้างเอง · ห้ามตัดหรือหมุนไฟล์ล็อก",
                       label="กติกา")))
    add(code("predictions.jsonl 1 บรรทัดต่อ 1 รายการ `answer` ต้องคำนวณซ้ำจาก `raw` ได้", codes("schema ของ predictions")[0]["text"], "json",
             post=note("แทร็ก A เก็บทุกกรอบที่ `conf` ≥ 0.10 · แทร็ก B เก็บ `logprobs` ของช่องคำตอบหลัก · ห้ามให้โมเดลพิมพ์ตัวเลขความมั่นใจเอง",
                       label="raw")))

    add(code("ส่งงาน 3 ที่: branch main · branch evidence-live · Release hw-final", codes("โครงของ repository ที่ส่ง")[0]["text"], "text",
             post=note("ไฟล์ใน `results/` ต้องมาจากเครื่องที่เช่าโดยไม่ถูกแก้ · branch `evidence-live` ไม่มีประวัติร่วมกับ `main`", label="จำ"),
             maxfs=1.1))

    # ===== เว็บ
    CTX.update(kicker="", group="ข้อกำหนดของเว็บ")
    add(E.divider("ภาค 6", "เว็บต้องเปิดได้ด้วย 3 คำสั่ง แล้วชุดทดสอบลับของผู้สอนรันได้",
                  "<p>ชุดทดสอบ Playwright ของผู้สอนรันใน GitHub Actions กับเว็บโหมดจำลอง (หมวด V · 22 คะแนน)</p>", photo("p06-web")))
    CTX["kicker"] = "ภาค 6 · ข้อกำหนดของเว็บ"
    add(code("เปิดระบบได้โดยไม่ต้องแก้ไฟล์ใด", codes("1 · การเปิดระบบ")[0]["text"], "bash",
             post=note("`GET http://127.0.0.1:3430/api/health` ต้องตอบ 200 พร้อม `{\"status\":\"ok\"}` ภายใน **600 วินาที** · service ชื่อ `web` · `db` · `nginx` · `mock-ai-0` · `mock-ai-1`",
                       label="ผ่านเมื่อ")))
    add(tbl("บัญชีทดสอบ 4 บัญชี รหัสผ่านเดียวกัน `Hw-test-pass`", table("2 · บัญชีทดสอบ", "ชื่อผู้ใช้"), tag="README.md · บัญชีทดสอบ"))
    add(nfig("n25-mock"))
    vt = table("5 · สิ่งที่ชุดทดสอบ", "รหัส")
    half = 6
    add(tbl("ชุดทดสอบลับ V1–V9 ตรวจกติกาที่ค่าขอบ (หมวด V · 22 คะแนน)",
            {"t": "table", "head": [vt["head"][0], vt["head"][1], vt["head"][3]], "rows": [[r[0], r[1], r[3]] for r in vt["rows"][:half]]},
            post=note("V2–V5: ถูกครบ 3 จุดได้ 2 · ผิด 1 จุดได้ 1 · ผิดตั้งแต่ 2 จุดได้ 0", label="วิธีให้คะแนน"), tag="README.md · หมวด V"))
    add(tbl("ชุดทดสอบลับ V10–V17 ตรวจการลองซ้ำ 429 สิทธิ์ และ Failover ของโหมดจำลอง",
            {"t": "table", "head": [vt["head"][0], vt["head"][1], vt["head"][3]], "rows": [[r[0], r[1], r[3]] for r in vt["rows"][half:]]},
            tag="README.md · หมวด V"))

    # ===== เกณฑ์คะแนน
    CTX.update(kicker="", group="เกณฑ์คะแนนและธงแดง")
    add(E.divider("ภาค 7", "เกณฑ์คะแนน 100 คะแนน ทุกแถวได้เต็มหรือ 0 ตามเงื่อนไข",
                  "<p>ทุกแถวบอก &quot;ได้เต็มเมื่อ…&quot; และ &quot;ได้ 0 เมื่อ…&quot; พร้อมรหัสที่ใช้ตรวจ</p>", photo("p07-grading")))
    CTX["kicker"] = "ภาค 7 · เกณฑ์คะแนน"
    cats = []
    for s in E.SECS:
        m = re.match(r"^([A-Z]) · (.+) \((\d+)\)$", s["text"])
        if m and s["level"] == 3:
            cats.append((m.group(1) + " · " + m.group(2), m.group(3), "คะแนน", ""))
    add(S("คะแนน 100 แบ่งเป็น 7 หมวด", tiles(cats[:4]) + tiles(cats[4:]) +
          note("คะแนนที่ขึ้นกับตัวเลขดีมีแค่ 4 คะแนน (C2b 2 · C2c 1 · C4c 1) ที่เหลือให้กับการทำครบ การวัดถูก และการรายงานตรงกับข้อมูลดิบ · ระบบไม่ผ่าน SLO ไม่เสียคะแนนถ้ารายงานตรงกับข้อมูลดิบ",
               label="สำคัญ"), tag="README.md · เกณฑ์คะแนน"))
    k = table("สิ่งที่ hw_checker ตรวจ", "รหัส")
    for ks, ttl in ((["K1", "K2", "K3", "K4", "K5"], "hw_checker K1–K5: recorder · nonce · เวลา push · GPU · การเทรน"),
                    (["K6", "K7", "K8", "K9", "K10"], "hw_checker K6–K10: ข้อมูลรั่ว · คำขอผ่าน NGINX · คำตอบ · ความจุ"),
                    (["K11", "K12", "K13", "K14", "K15"], "hw_checker K11–K15: Failover · บิล · เทียบข้ามงาน · เว็บ · timelapse")):
        add(tbl(ttl, sub_table(k, ks, exact=True), tag="README.md · K1–K15"))
    add(tbl("การหักคะแนน", table("การหักคะแนน", "กรณี"), tag="README.md · การหักคะแนน"))
    add(nfig("n26-redflag"))
    add(tbl("ช่องโหว่ที่ยังเหลือ บอกไว้ตรง ๆ ว่าผู้ตรวจดูอะไรประกอบ", table("ช่องโหว่ที่เหลือ", "ช่องโหว่"),
            tag="README.md · ช่องโหว่ที่เหลือ"))

    CTX.update(kicker="", group="จบ")
    add(E.divider("จบ", "เริ่มที่วัน T0: รับ nonce และชุดวัดผลลับ แล้วซ้อมทุกสคริปต์กับโหมดจำลองก่อนเช่าเครื่อง",
                  '<p>รายละเอียดเต็ม: <a href="README.md" target="_blank">README.md</a> · '
                  '<a href="_grader/GRADING_GUIDE.md" target="_blank">GRADING_GUIDE.md</a> · ไฟล์โจทย์ใน <code>problems/</code></p>',
                  photo("p08-end")))
    return E.SL


def code_inline(text):
    return E.pre_html(text, "bash")


if __name__ == "__main__":
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    E.write(build(), out=OUT, title=TITLE)

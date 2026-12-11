"""สร้างภาพทดสอบสำหรับ TC-03..TC-10 ใน e2e/fixtures/ (ชื่อไฟล์ตามรูปแบบ mock)"""
import os
from PIL import Image, ImageDraw
out = os.path.join(os.path.dirname(__file__), '..', 'e2e', 'fixtures')
os.makedirs(out, exist_ok=True)
def leaf(name, w, h, color=(70, 150, 60)):
    im = Image.new('RGB', (w, h), (235, 240, 225)); d = ImageDraw.Draw(im)
    d.ellipse([w*0.1, h*0.1, w*0.9, h*0.9], fill=color)
    im.save(os.path.join(out, name), quality=92)
leaf('rust85.jpg', 500, 500, (150, 90, 40))
leaf('als60.jpg', 500, 500, (140, 130, 50))
leaf('ok90.jpg', 500, 500)
leaf('ok50.jpg', 500, 500)
leaf('ok90_len10.jpg', 500, 500)
os.makedirs(os.path.join(out, 'small'), exist_ok=True)
Image.new('RGB', (99, 500), (70, 150, 60)).save(os.path.join(out, 'small', 'ok90.jpg'))
leaf('badjson.jpg', 500, 500)
open(os.path.join(out, 'notes.txt'), 'w').write('this is not an image\n')
# JPG > 5 MB: noise image saved at high quality
big = Image.effect_noise((2600, 2600), 128).convert('RGB')
big.save(os.path.join(out, 'ok90_big.jpg'), quality=100, subsampling=0)
for f in sorted(os.listdir(out)): print(f, os.path.getsize(os.path.join(out, f)) if os.path.isfile(os.path.join(out, f)) else '')

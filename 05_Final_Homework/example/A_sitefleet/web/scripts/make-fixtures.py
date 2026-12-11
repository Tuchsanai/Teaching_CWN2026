# สร้างภาพทดสอบ: python3 scripts/make-fixtures.py
import os
from PIL import Image, ImageDraw
out = os.path.join(os.path.dirname(__file__), '..', 'fixtures')
os.makedirs(os.path.join(out, 'small'), exist_ok=True)
os.makedirs(os.path.join(out, 'big'), exist_ok=True)
def img(name, w, h, sub=''):
    im = Image.new('RGB', (w, h), (120, 100, 70))
    d = ImageDraw.Draw(im)
    for i in range(0, w, 40): d.line([(i, 0), (i, h)], fill=(90, 80, 60))
    d.rectangle([20, 20, w - 20, 60], fill=(250, 204, 21)); d.text((30, 32), f'{name} {w}x{h}', fill=(0, 0, 0))
    im.save(os.path.join(out, sub, name), quality=90)
for n in ['e1_d1_w0', 'e1_d1_w1', 'e2_d1_w1', 'e0_d1_w0', 'e0_d2_w0', 'e0_d0_w0']:
    img(n + '.jpg', 640, 640)
img('e1_d1_w0.jpg', 640, 319, 'small')
open(os.path.join(out, 'notes.txt'), 'w').write('this is not an image\n')
# JPG > 5 MB: ภาพสุ่ม noise คุณภาพ 100
im = Image.frombytes('RGB', (2600, 2600), os.urandom(2600 * 2600 * 3))
im.save(os.path.join(out, 'big', 'e1_d1_w0.jpg'), quality=100)
print('big size', os.path.getsize(os.path.join(out, 'big', 'e1_d1_w0.jpg')))

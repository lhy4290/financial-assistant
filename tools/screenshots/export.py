"""把 build/out/*.png 依編號與中文名稱複製到 repo 的 image/，並產生 00_功能總覽.png（需要 Pillow）"""
import json, pathlib, re, shutil
from PIL import Image

here = pathlib.Path(__file__).parent
build = here / 'build'
dst = here.parent.parent / 'image'
shots = json.load(open(build / 'shots.json', encoding='utf-8'))

for sid, cap in shots:
    no, name = cap.split(' ', 1)
    name = re.sub(r'[\\/:*?"<>|「」]', '', name).replace(' ', '')
    shutil.copy(build / 'out' / f'{sid}.png', dst / f'{no}_{name}.png')

W, H, cols = 390, 720, 5
rows = (len(shots) + cols - 1) // cols
sheet = Image.new('RGB', (W * cols, H * rows), (233, 236, 241))
for k, (sid, _) in enumerate(shots):
    im = Image.open(build / 'out' / f'{sid}.png').convert('RGB').resize((W, H), Image.LANCZOS)
    sheet.paste(im, ((k % cols) * W, (k // cols) * H))
sheet.save(dst / '00_功能總覽.png')
print(f'exported {len(shots)} screenshots + overview to {dst}')

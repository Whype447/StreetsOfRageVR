"""Makes the icons from cover.png, next to this file. Needs Pillow. Writes icon.ico, icon-1024.png, icon/ and ../docs/heroes-in-vr.jpg."""
import os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); cover = Image.open(HERE + "/cover.png").convert("RGB")
HEROES, FACE = (235, 514, 745, 1024), (408, 552, 568, 712)      # small icons zoom in, as the whole cover is unreadable there

def pic(n): return (cover if n > 64 else cover.crop(HEROES if n > 32 else FACE)).resize((n, n), Image.LANCZOS)

os.makedirs(HERE + "/icon", exist_ok=True)
for n in (32, 48, 128, 256): pic(n).save(f"{HERE}/icon/{n}.png")
cover.save(HERE + "/icon-1024.png"); cover.crop((200, 530, 800, 730)).resize((1500, 500), Image.LANCZOS).save(HERE + "/../docs/heroes-in-vr.jpg", quality=92)
sizes = [256, 128, 96, 64, 48, 40, 32, 24, 20, 16]
pic(256).save(HERE + "/icon.ico", sizes=[(n, n) for n in sizes], append_images=[pic(n) for n in sizes[1:]])

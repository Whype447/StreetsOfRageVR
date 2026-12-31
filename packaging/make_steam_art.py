"""Makes the Steam library pictures (steam/*.jpg) from cover.png and docs/heroes-in-vr.jpg. Needs Pillow."""
import os
from PIL import Image, ImageChops, ImageFilter

ME = os.path.dirname(os.path.abspath(__file__)); cover = Image.open(ME + "/cover.png").convert("RGB"); os.makedirs(ME + "/steam", exist_ok=True)
logo = cover.crop((100, 36, 892, 226))
def add_logo(pic, x, y, w):
    l = logo.resize((w, round(logo.height * w / logo.width)), Image.LANCZOS); box = (x, y, x + w, y + l.height); pic.paste(ImageChops.lighter(pic.crop(box), l), box)
def save(pic, name): pic.save(f"{ME}/steam/{name}.jpg", quality=90)

# library cover: the middle of the picture, with the sky rebuilt where the logo was and the logo made to fit
sky = cover.crop((8, 0, 60, 240)).resize((1, 240), Image.BOX).resize((1024, 240)); full = cover.copy(); full.paste(sky, (0, 0))
tall = full.crop((186, 0, 869, 1024)).resize((600, 900), Image.LANCZOS); add_logo(tall, 18, 30, 564); save(tall, "portrait")
hero = Image.open(ME + "/../docs/heroes-in-vr.jpg").convert("RGB").resize((1920, 640), Image.LANCZOS).crop((0, 0, 1920, 620)); save(hero, "hero")
wide = Image.new("RGB", (920, 430)); people = cover.crop((60, 440, 960, 1024)).resize((660, 428), Image.LANCZOS)      # heroes on the right, logo on the left
fade = Image.new("L", people.size, 0); fade.paste(255, (50, 40, 700, 460)); wide.paste(people, (262, 4), fade.filter(ImageFilter.GaussianBlur(18)))
add_logo(wide, 14, 16, 400); save(wide, "wide")

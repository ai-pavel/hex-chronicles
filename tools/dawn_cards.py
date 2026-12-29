"""Compose the illustrated Dawn of Man slides and their accessible gallery text."""
import json

from PIL import Image, ImageDraw, ImageFont

GOLD, INK = "#e5b965", "#f5e8ce"


def font(size, style=""):
    return ImageFont.truetype(f"/System/Library/Fonts/Supplemental/Georgia{style}.ttf", size)


def wrap(text, face, width):
    lines = [""]
    for word in text.split():
        candidate = (lines[-1] + " " + word).strip()
        if face.getlength(candidate) <= width:
            lines[-1] = candidate
        else:
            lines.append(word)
    return lines


def render(pub, scenario, start, speeches, entries):
    gallery = {}
    for number, entry in enumerate(entries, start):
        key, title, ruler, capital, color, art, badge, trait = entry
        en, ru = speeches[key]
        name = f"{number:02}_{key.lower()}.jpg"
        gallery[name] = dict(title=f"{title} · {ruler}", en=en, ru=ru)
        img = Image.new("RGB", (1920, 1080), "#191613")
        d = ImageDraw.Draw(img)
        d.rectangle((64, 64, 824, 1016), "#29241e")
        with Image.open(art) as painting:
            img.paste(painting.resize((760, 760), Image.Resampling.LANCZOS), (64, 64))
        d.rectangle((64, 64, 824, 824), outline=GOLD, width=2)
        d.rectangle((64, 824, 824, 831), color)
        if badge is not None:
            tile = badge.resize((178, 178), Image.Resampling.LANCZOS)
            img.paste(tile, (645, 645), tile)
        d.text((444, 900), ruler, INK, font(47, " Bold"), anchor="mm")
        d.text((444, 967), capital, GOLD, font(36, " Italic"), anchor="mm")

        def line(y, text, face, ink=INK):
            assert face.getlength(text) <= 960, text
            d.text((896, y), text, ink, face, anchor="lm")

        line(90, "DAWN OF MAN", font(28, " Bold"), GOLD)
        d.text((1856, 90), f"{scenario.upper()}    /    {number:02}", GOLD, font(28), anchor="rm")
        line(180, title, font(74, " Bold"))
        d.line((896, 249, 1856, 249), GOLD, 2)
        bottom = 836 if trait else 1016
        for size in range(44, 26, -1):
            face = font(size)
            paragraphs = [wrap(p, face, 960) for p in en.split("\n\n")]
            step = round(size * 1.32)
            height = sum(map(len, paragraphs)) * step + 25 * (len(paragraphs) - 1)
            if height <= bottom - 282:
                break
        else:
            raise ValueError(f"Speech too long for {key}")
        y = (bottom + 249 - height + step) // 2
        for paragraph in paragraphs:
            for row in paragraph:
                line(y, row, face)
                y += step
            y += 25
        if trait:
            d.line((896, bottom, 1856, bottom), "#786243", 2)
            line(888, trait[0], font(34, " Bold"), GOLD)
            for idx, row in enumerate(wrap(trait[1], font(29), 960)):
                assert idx < 3
                line(942 + idx * 36, row, font(29))
        img.save(pub / "screens" / name, quality=94, subsampling=0)
    (pub / "dawn.json").write_text(json.dumps(gallery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

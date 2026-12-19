"""Makes a 16:9 slide with a QR code to your upload form, for the hall screen. Needs: pip install segno pillow
python make_deck_slide.py https://your-form-link "Your event  |  Pitch session, 17 Dec" """
import io, sys
import segno
from PIL import Image, ImageDraw, ImageFont

LINK, EVENT = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Pitch session"
STEPS = ["Scan the QR code and sign in with Google", "Choose your team and upload one PPTX or PDF",
         "Upload before the lunch break ends", "Changed it? Upload again. The latest file wins"]
NAVY, ORANGE, WHITE, SOFT = "#0b1f4d", "#e8720c", "#ffffff", "#c9d3ea"


def font(size, bold=False):
    for name in (("segoeuib.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


img = Image.new("RGB", (1920, 1080), NAVY)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 1920, 14], fill=ORANGE)
d.text((110, 180), "Submit your pitch deck", font=font(86, True), fill=WHITE)
d.text((112, 300), EVENT, font=font(36, True), fill=ORANGE)
for i, step in enumerate(STEPS):
    y = 430 + i * 96
    d.ellipse([110, y, 166, y + 56], fill=ORANGE)
    d.text((138, y + 28), str(i + 1), font=font(32, True), fill=WHITE, anchor="mm")
    size = 38
    while d.textlength(step, font=font(size)) > 960:        # keep the words clear of the QR code
        size -= 1
    d.text((192, y + 28), step, font=font(size), fill=WHITE, anchor="lm")
d.text((110, 880), "No laptop or HDMI swapping: every deck runs from the main laptop.", font=font(28), fill=SOFT)

buf = io.BytesIO()
segno.make(LINK, error="m").save(buf, kind="png", scale=20, border=2)
d.rounded_rectangle([1200, 230, 1840, 870], radius=36, fill=WHITE)
img.paste(Image.open(buf).convert("RGB").resize((600, 600), Image.NEAREST), (1220, 250))
d.text((1520, 930), LINK.split("://")[-1], font=font(38, True), fill=WHITE, anchor="mm")
img.save("deck_slide.png")
print("deck_slide.png")

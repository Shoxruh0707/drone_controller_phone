"""Render project scene art with fixed telemetry for the presentation."""
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "tools/station"))
from views.l14_mission3d import Mission3D


class Canvas:
    def __init__(self, width, height):
        self.size = width, height
        self.configure(bg="#142635")

    def winfo_width(self):
        return self.size[0]

    def winfo_height(self):
        return self.size[1]

    def delete(self, _):
        pass

    def configure(self, bg):
        self.image = Image.new("RGB", self.size, bg)
        self.draw = ImageDraw.Draw(self.image)

    def create_rectangle(self, *xy, fill, outline):
        self.draw.rectangle(xy, fill=fill, outline=outline or None)

    def create_line(self, *xy, fill, width=1, **_):
        self.draw.line(xy, fill=fill, width=width)

    def create_polygon(self, *xy, fill, outline=None, width=1, **_):
        self.draw.polygon(xy, fill=fill, outline=outline, width=width)

    def create_text(self, *_xy, **_kwargs):
        pass


for name, width, height, yaw, roll, pitch in (
    ("cover", 720, 720, 0, 170, 130),
    ("station", 900, 500, 30, -110, 160),
):
    c = Canvas(width, height)
    view = Mission3D(c, None)
    now = time.monotonic()
    view.frame("POS", f"0,HOLD,0,0,50,{yaw},-1,100".split(","), now)
    view.frame("TRU", f"0,0,0,500,0,{roll},{pitch}".split(","), now)
    view.draw()
    c.image.save(here / f"{name}.png")

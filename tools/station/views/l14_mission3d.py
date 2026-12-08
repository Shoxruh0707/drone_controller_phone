"""Lesson 14 chase camera with simulated position and attitude."""

import math
import time

from . import scene3d as s3
from .base import num
from .l14_city import draw_buildings, draw_streets
from .l14_mission import Mission, _ok


class Mission3D(Mission):
    name = "mission3d"
    title = "Lesson 14 - drone chase camera"
    frames = ()  # Select explicitly. Existing telemetry still auto-selects the map.
    layout = "view"
    help = "Fly from the phone. The camera follows the simulated drone."

    def __init__(self, canvas, station):
        super().__init__(canvas, station)
        self.cam = s3.Camera(pitch_deg=23, fov_deg=58)
        self.last_truth = None
        self.follow = None
        self.heading = None
        self.tilt = (0.0, 0.0)

    def frame(self, name, fields, t):
        if name == "TRU" and len(fields) >= 5:
            stamp, x, y, z = (num(value) for value in fields[:4])
            if not _ok(stamp, x, y, z) or max(abs(x), abs(y), abs(z)) > 1e7:
                return
            if self.last_truth is not None and stamp < self.last_truth[0]:
                self.follow = self.heading = None
            self.last_truth = (stamp, t)
            self.tilt = (0.0, 0.0)
            if len(fields) >= 7:
                roll, pitch = (num(value) for value in fields[5:7])
                if _ok(roll, pitch):
                    # The simulator reports nose-down positive in tenths of a degree.
                    self.tilt = (roll / 10.0, -pitch / 10.0)
        super().frame(name, fields, t)

    def draw(self):
        c, cam = self.c, self.cam
        c.delete("all")
        c.configure(bg="#142635")
        if self.truth is None:
            c.create_text(self.w / 2, self.h / 2, text="Waiting for Lesson 14 telemetry",
                          fill="#e7eff5", font=self.fnt(16, bold=True))
            return
        if self.w < 80 or self.h < 80:
            return

        target = (*self.truth[:2], max(0, self.truth[2]) + 0.16)
        yaw = math.pi / 2 - self.pos[3] if self.pos else 0.0
        yaw = math.remainder(yaw, math.tau)
        if self.follow is None:
            self.follow, self.heading = target, yaw
        self.follow = s3.add(self.follow, s3.mul(s3.sub(target, self.follow), 0.28))
        self.heading += math.remainder(yaw - self.heading, math.tau) * 0.12
        x, y, z = self.follow
        cam.heading_deg = math.degrees(self.heading)
        cam.pos = (x - 3.6 * math.sin(self.heading), y - 3.6 * math.cos(self.heading), z + 1.35)
        cam.fit(self.w, self.h)
        horizon = max(0, min(self.h, cam.horizon_y()))
        c.create_rectangle(0, 0, self.w, horizon, fill="#285273", outline="")
        c.create_rectangle(0, horizon, self.w, self.h, fill="#253d3a", outline="")

        def line(a, b, color, width=1):
            segment = cam.segment(a, b)
            if segment:
                c.create_line(*segment[:4], fill=color, width=width)

        gx, gy = math.floor(x / 2) * 2, math.floor(y / 2) * 2
        for offset in range(-36, 37, 2):
            line((gx + offset, gy - 36, 0), (gx + offset, gy + 36, 0), "#466561")
            line((gx - 36, gy + offset, 0), (gx + 36, gy + offset, 0), "#466561")
        draw_streets(c, cam)
        for run in cam.polyline(s3.circle((0, 0, 0.01), (1, 0, 0), (0, 1, 0), 1.5)):
            c.create_line(*run, fill="#f3cb7a", width=3)
        home = cam.project((0, 0, 0))
        if home:
            c.create_text(*home[:2], text="H", fill="#f3cb7a", font=self.fnt(14, bold=True))
        line((x, y, 0), self.follow, "#a8c3bb")
        draw_buildings(c, cam)

        body_to_world = s3.attitude(*self.tilt, math.degrees(yaw))

        def world(v):
            return s3.add(self.follow, body_to_world(v))

        def projected_polygon(points, fill, outline):
            projected = [cam.project(point) for point in points]
            if all(projected):
                c.create_polygon(*(coord for p in projected for coord in p[:2]), fill=fill, outline=outline, width=2)

        hubs = [(sx * 0.34, sy * 0.34, 0.03) for sx in (-1, 1) for sy in (-1, 1)]
        for hub in hubs:
            line(self.follow, world(hub), "#101b23", 9)
        projected_polygon([world(v) for v in [(-0.15, -0.21, -0.06), (0.15, -0.21, -0.06),
                                               (0.15, -0.21, 0.08), (-0.15, -0.21, 0.08)]],
                          "#17232f", "#657c8e")
        projected_polygon([world(v) for v in [(-0.15, -0.21, 0.08), (0.15, -0.21, 0.08),
                                               (0.12, 0.19, 0.08), (-0.12, 0.19, 0.08)]],
                          "#d7e3e9", "#17232f")
        armed = self.mode not in ("?", "DISARMED")
        for i, hub in enumerate(hubs):
            color = "#67e3d1" if hub[1] > 0 else "#ff9b6c"
            projected_polygon([world(p) for p in s3.circle(hub, (1, 0, 0), (0, 1, 0), 0.17, 16)],
                              "#35515d" if armed else "#1b2932", color)
            angle = i * 0.7 + (time.monotonic() * 22 if armed else 0)
            blade = (0.14 * math.cos(angle), 0.14 * math.sin(angle), 0)
            line(world(s3.sub(hub, blade)), world(s3.add(hub, blade)), "#e7eff5", 2)

        stale = self.last_truth is None or time.monotonic() - self.last_truth[1] > 2
        label = "Waiting for live telemetry" if stale else f"{self.mode}   ·   {self.truth[2]:.1f} m"
        if not stale and self.bat is not None:
            label += f"   ·   {self.bat:.0f}% battery"
        c.create_text(18, 20, text=label, anchor="nw", fill="#ffffff", font=self.fnt(16, bold=True))

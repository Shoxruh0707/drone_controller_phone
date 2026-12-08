"""World-space landmarks for the Lesson 14 chase view."""

from . import scene3d as s3


# West, south, width, depth, height, facade. Keep the center clear for takeoff.
BUILDINGS = (
    (9, -10, 5, 5, 3.4, "#bd8668"),
    (10, 4, 4, 4, 7.8, "#648fa9"),
    (17, 5, 7, 6, 4.8, "#b8a578"),
    (20, -12, 6, 5, 5.5, "#869cb2"),
    (5, 13, 5, 6, 5.4, "#a77988"),
    (-11, 10, 7, 5, 3.6, "#8da17c"),
    (-10, -18, 6, 5, 4.5, "#c09673"),
    (5, -19, 5, 6, 6.5, "#7b95ad"),
    (-19, -9, 6, 5, 7.2, "#8d7f9e"),
    (-22, 5, 6, 7, 3.8, "#b88b72"),
)


def polygon(cam, points):
    """Project a face after clipping it to the camera's near plane."""
    vertices = [cam.to_cam(point) for point in points]
    clipped = []
    for a, b in zip(vertices[-1:] + vertices[:-1], vertices):
        a_inside, b_inside = a[2] >= cam.NEAR, b[2] >= cam.NEAR
        if a_inside != b_inside:
            t = (cam.NEAR - a[2]) / (b[2] - a[2])
            clipped.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), cam.NEAR))
        if b_inside:
            clipped.append(b)
    if len(clipped) < 3:
        return ()
    return tuple(v for x, y, z in clipped for v in (cam.cx + cam.f * x / z, cam.cy - cam.f * y / z))


def draw_streets(canvas, cam):
    for x0, y0, x1, y1 in ((-33, -2, 33, 2), (-2, -29, 2, 29)):
        road = polygon(cam, ((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)))
        if road:
            canvas.create_polygon(*road, fill="#36464c", outline="#647478", tags="street")
    for axis, limit in ((0, 33), (1, 29)):
        for start in range(-limit, limit - 1, 3):
            if -4 <= start <= 3:
                continue
            a, b = (start, 0, 0.01), (start + 1.5, 0, 0.01)
            if axis == 1:
                a, b = (a[1], a[0], a[2]), (b[1], b[0], b[2])
            span = cam.segment(a, b)
            if span:
                canvas.create_line(*span[:4], fill="#869397", tags="street")


def draw_buildings(canvas, cam):
    faces = []
    for x, y, w, d, h, color in BUILDINGS:
        base = ((x, y, 0), (x + w, y, 0), (x + w, y + d, 0), (x, y + d, 0))
        roof = tuple((px, py, h) for px, py, _ in base)
        if cam.pos[2] > h:
            faces.append((roof, s3.blend(color, "#ffffff", 0.25), ()))
        for i, shade in enumerate((0.12, 0.28, 0.18, 0.05)):
            j = (i + 1) % 4
            a, b = base[i], base[j]
            edge = s3.sub(b, a)
            normal = (edge[1], -edge[0], 0)
            if s3.dot(normal, s3.sub(cam.pos, a)) <= 0:
                continue
            wall = (a, b, roof[j], roof[i])
            inner_left = s3.add(a, s3.mul(edge, 0.14))
            inner_right = s3.add(a, s3.mul(edge, 0.86))
            bands = []
            for floor in range(1, max(2, int(h))):
                z = floor * h / max(2, int(h))
                lx, ly, _ = inner_left
                rx, ry, _ = inner_right
                bands.append(((lx, ly, z), (rx, ry, z), (rx, ry, z + 0.28), (lx, ly, z + 0.28)))
            faces.append((wall, s3.blend(color, "#243442", shade), bands))

    faces.sort(key=lambda face: sum(cam.to_cam(p)[2] for p in face[0]), reverse=True)
    for vertices, color, bands in faces:
        xy = polygon(cam, vertices)
        if not xy:
            continue
        canvas.create_polygon(*xy, fill=color, outline="#293941", tags="building")
        for band in bands:
            xy = polygon(cam, band)
            if xy:
                canvas.create_polygon(*xy, fill="#c5d9d8", tags="building-window")

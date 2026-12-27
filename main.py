import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i:i + 3] = bytes(color)
        else:
            for c in range(3):
                px[i + c] = int(px[i + c] * (1 - alpha) + color[c] * alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        span = int(rx * math.sqrt(max(0.0, 1 - t * t)))
        for x in range(max(0, cx - span), min(W, cx + span + 1)):
            blend(x, y, color, alpha)


def capsule(x1, y1, x2, y2, r, color, alpha=1.0):
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1
    for y in range(max(0, min(y1, y2) - r), min(H, max(y1, y2) + r + 1)):
        for x in range(max(0, min(x1, x2) - r), min(W, max(x1, x2) + r + 1)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            ddx, ddy = x - (x1 + t * dx), y - (y1 + t * dy)
            if ddx * ddx + ddy * ddy <= r * r:
                blend(x, y, color, alpha)


def curve(points, r, color, alpha=1.0):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        capsule(x1, y1, x2, y2, r, color, alpha)


def background():
    for y in range(H):
        t = y / H
        color = (int(38 + 60 * t), int(24 + 28 * t), int(48 + 10 * t))
        row = bytes(color) * W
        px[y * W * 3:(y + 1) * W * 3] = row
    ellipse(512, 430, 470, 400, (255, 166, 66), 0.16)
    ellipse(512, 430, 350, 300, (255, 190, 90), 0.14)


def draw():
    background()
    # steam curls
    for sx in (250, 512, 770):
        pts = [(sx + int(38 * math.sin(i / 5.2)), 300 - i * 16) for i in range(13)]
        curve(pts, 13, (255, 240, 220), 0.35)
    # chopsticks from top right, holding one tentacle
    capsule(1010, 30, 795, 295, 17, (122, 72, 34))
    capsule(955, 5, 760, 315, 17, (150, 92, 44))
    # lifted tentacle, noodle-like, clear of the head against the dark ground
    curve([(788, 300), (835, 430), (790, 545), (845, 655)], 36, (238, 96, 74))
    curve([(788, 300), (835, 430), (790, 545), (845, 655)], 14, (255, 150, 120), 0.55)
    for cx, cy in ((822, 425), (800, 540), (838, 640)):
        ellipse(cx, cy, 15, 11, (255, 214, 190))
    # bowl body
    ellipse(512, 760, 470, 270, (24, 92, 110))
    ellipse(512, 735, 470, 255, (32, 122, 142))
    ellipse(512, 700, 455, 215, (255, 214, 150))
    ellipse(512, 690, 430, 195, (244, 178, 92))
    # noodle swirls on broth
    for cx, cy, rx in ((300, 720, 130), (700, 735, 140), (500, 790, 170)):
        for k in range(4):
            pts = [(cx - rx + i * 8, cy + k * 17 + int(13 * math.sin(i / 4.5 + k))) for i in range(rx // 4)]
            curve(pts, 8, (255, 232, 170))
    # octopus head, the topping
    ellipse(455, 520, 235, 225, (238, 96, 74))
    ellipse(400, 455, 150, 130, (255, 132, 102), 0.65)
    # side tentacles resting on broth
    curve([(270, 640), (190, 700), (215, 770), (300, 790)], 42, (238, 96, 74))
    curve([(620, 660), (720, 710), (700, 790), (800, 800)], 40, (238, 96, 74))
    for cx, cy in ((235, 735), (285, 775), (725, 755), (785, 795)):
        ellipse(cx, cy, 17, 12, (255, 214, 190))
    # chef headband with red disc
    for y in range(350, 425):
        for x in range(245, 670):
            if ((x - 455) / 225) ** 2 + ((y - 520) / 225) ** 2 <= 1.0:
                blend(x, y, (250, 246, 238))
    ellipse(455, 388, 42, 34, (205, 48, 48))
    capsule(665, 385, 770, 330, 20, (250, 246, 238))
    capsule(665, 410, 755, 405, 18, (240, 234, 224))
    # sheepish face looking up at chopsticks
    ellipse(385, 545, 34, 44, (255, 255, 255))
    ellipse(530, 545, 34, 44, (255, 255, 255))
    ellipse(398, 528, 17, 23, (30, 24, 28))
    ellipse(543, 528, 17, 23, (30, 24, 28))
    ellipse(404, 518, 6, 8, (255, 255, 255))
    ellipse(549, 518, 6, 8, (255, 255, 255))
    ellipse(325, 615, 42, 24, (255, 150, 140), 0.8)
    ellipse(590, 615, 42, 24, (255, 150, 140), 0.8)
    curve([(425, 640), (455, 622), (490, 640)], 9, (120, 44, 40))
    # one sweat drop: he knows he is the topping
    ellipse(672, 470, 17, 28, (170, 225, 250))
    ellipse(665, 458, 6, 10, (255, 255, 255))
    # egg halves and green onions
    ellipse(215, 655, 62, 42, (255, 250, 238))
    ellipse(215, 655, 28, 22, (250, 170, 40))
    ellipse(835, 665, 62, 42, (255, 250, 238))
    ellipse(835, 665, 28, 22, (250, 170, 40))
    for cx, cy in ((330, 820), (420, 845), (620, 835), (730, 855), (520, 865)):
        ellipse(cx, cy, 20, 13, (74, 160, 74))
        ellipse(cx, cy, 10, 6, (170, 220, 140))
    # bowl rim shine and foot
    curve([(90, 700), (250, 610), (430, 575)], 10, (170, 230, 240), 0.7)
    ellipse(512, 985, 190, 34, (18, 70, 86))


def png_bytes():
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b'')


def main():
    draw()
    data = png_bytes()
    targets = []
    env_dir = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if env_dir:
        targets.append(os.path.join(env_dir, 'entry.png'))
    targets.extend(['/output/entry.png', 'output/entry.png',
                    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'entry.png')])
    for path in targets:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as fh:
                fh.write(data)
        except OSError:
            continue


if __name__ == '__main__':
    main()

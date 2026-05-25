#!/usr/bin/env python3
"""Genera el ícono de QR Reader: un QR estilizado sobre fondo degradado."""

from PIL import Image, ImageDraw

SIZE = 256
OUT = "/home/pepe/.local/share/icons/qr-reader.png"


def draw_rounded_rect(draw, xy, radius, fill):
    x0, y0, x1, y1 = xy
    draw.rectangle([x0 + radius, y0, x1 - radius, y1], fill=fill)
    draw.rectangle([x0, y0 + radius, x1, y1 - radius], fill=fill)
    draw.pieslice([x0, y0, x0 + 2 * radius, y0 + 2 * radius], 180, 270, fill=fill)
    draw.pieslice([x1 - 2 * radius, y0, x1, y0 + 2 * radius], 270, 360, fill=fill)
    draw.pieslice([x0, y1 - 2 * radius, x0 + 2 * radius, y1], 90, 180, fill=fill)
    draw.pieslice([x1 - 2 * radius, y1 - 2 * radius, x1, y1], 0, 90, fill=fill)


def draw_qr_finder(draw, x, y, cell, color_dark, color_light):
    """Dibuja un finder pattern de QR (el cuadrado con ojo en las esquinas)."""
    s = cell * 7
    draw_rounded_rect(draw, [x, y, x + s, y + s], cell // 2, color_dark)
    inner1 = cell
    draw.rectangle([x + inner1, y + inner1, x + s - inner1, y + s - inner1], fill=color_light)
    inner2 = cell * 2
    draw_rounded_rect(draw, [x + inner2, y + inner2, x + s - inner2, y + s - inner2], cell // 3, color_dark)


def draw_qr_pattern(draw, ox, oy, cell, color_dark, color_light):
    """Dibuja un QR estilizado con los 3 finders y módulos de datos."""
    draw_qr_finder(draw, ox, oy, cell, color_dark, color_light)
    draw_qr_finder(draw, ox + cell * 14, oy, cell, color_dark, color_light)
    draw_qr_finder(draw, ox, oy + cell * 14, cell, color_dark, color_light)

    # Alignment pattern (cuadrado chico abajo-derecha)
    ax = ox + cell * 16
    ay = oy + cell * 16
    s2 = cell * 5
    draw_rounded_rect(draw, [ax, ay, ax + s2, ay + s2], cell // 2, color_dark)
    draw.rectangle([ax + cell, ay + cell, ax + s2 - cell, ay + s2 - cell], fill=color_light)
    draw_rounded_rect(draw, [ax + cell * 2, ay + cell * 2, ax + s2 - cell * 2, ay + s2 - cell * 2], 2, color_dark)

    # Timing patterns (líneas punteadas entre finders)
    for i in range(7, 14):
        if i % 2 == 0:
            draw_rounded_rect(draw, [ox + i * cell, oy + cell * 3, ox + (i + 1) * cell, oy + cell * 4], 1, color_dark)
            draw_rounded_rect(draw, [ox + cell * 3, oy + i * cell, ox + cell * 4, oy + (i + 1) * cell], 1, color_dark)

    # Módulos de datos simulados
    import random
    random.seed(42)
    for r in range(21):
        for c in range(21):
            # Saltar zonas de finders y alignment
            if r < 8 and c < 8:
                continue
            if r < 8 and c > 12:
                continue
            if r > 12 and c < 8:
                continue
            if 14 <= r <= 20 and 14 <= c <= 20:
                continue
            if r == 3 or c == 3:
                continue
            if random.random() < 0.42:
                px = ox + c * cell
                py = oy + r * cell
                draw_rounded_rect(draw, [px + 1, py + 1, px + cell - 1, py + cell - 1], 2, color_dark)


def main():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Fondo: degradado radial azul-violeta con bordes redondeados
    bg = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    bg_draw = ImageDraw.Draw(bg)
    draw_rounded_rect(bg_draw, [0, 0, SIZE - 1, SIZE - 1], 40, (30, 30, 60, 255))

    # Degradado sutil
    for y in range(SIZE):
        t = y / SIZE
        r = int(25 + 30 * t)
        g = int(20 + 15 * t)
        b = int(70 - 20 * t)
        for x in range(SIZE):
            if bg.getpixel((x, y))[3] > 0:
                bg.putpixel((x, y), (r, g, b, 255))

    img = Image.alpha_composite(img, bg)
    draw = ImageDraw.Draw(img)

    # Glow detrás del QR
    glow_color = (80, 180, 255, 40)
    for offset in range(12, 0, -2):
        alpha = 15 + (12 - offset) * 3
        draw.ellipse(
            [SIZE // 2 - 80 - offset, SIZE // 2 - 80 - offset,
             SIZE // 2 + 80 + offset, SIZE // 2 + 80 + offset],
            fill=(80, 180, 255, alpha),
        )

    # QR pattern
    cell = 9
    qr_size = 21 * cell
    ox = (SIZE - qr_size) // 2
    oy = (SIZE - qr_size) // 2

    white = (240, 248, 255, 255)
    cyan = (0, 220, 255, 255)

    draw_qr_pattern(draw, ox, oy, cell, white, (30, 30, 60, 255))

    # Esquinas de los finders en cyan para el toque estilizado
    for fx, fy in [(ox, oy), (ox + cell * 14, oy), (ox, oy + cell * 14)]:
        s = cell * 7
        inner2 = cell * 2
        draw_rounded_rect(draw, [fx + inner2, fy + inner2, fx + s - inner2, fy + s - inner2], cell // 3, cyan)

    # Scan line animada (una franja horizontal cyan)
    scan_y = SIZE // 2 + 15
    draw.rectangle([ox - 5, scan_y, ox + qr_size + 5, scan_y + 3], fill=(0, 220, 255, 180))

    # Esquinas de encuadre (viewfinder)
    corner_len = 25
    corner_w = 3
    vf_margin = 18
    vf = [(vf_margin, vf_margin), (SIZE - vf_margin, SIZE - vf_margin)]

    for cx, cy, dx, dy in [
        (vf[0][0], vf[0][1], 1, 1),
        (vf[1][0], vf[0][1], -1, 1),
        (vf[0][0], vf[1][1], 1, -1),
        (vf[1][0], vf[1][1], -1, -1),
    ]:
        x1, x2 = sorted([cx, cx + dx * corner_len])
        y1, y2 = sorted([cy, cy + dy * corner_w])
        draw.rectangle([x1, y1, x2, y2], fill=cyan)
        x1, x2 = sorted([cx, cx + dx * corner_w])
        y1, y2 = sorted([cy, cy + dy * corner_len])
        draw.rectangle([x1, y1, x2, y2], fill=cyan)

    img.save(OUT, "PNG")
    print(f"Ícono guardado en {OUT} ({SIZE}x{SIZE})")


if __name__ == "__main__":
    main()

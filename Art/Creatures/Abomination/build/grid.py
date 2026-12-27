"""Enlarged pieces of the sheet with a ruler, to read measurements from. Numbers are u from the axis and the ground line."""
from PIL import Image, ImageDraw
S = 2688 / 2000
im = Image.open('ref/sheet.jpg').convert('RGB')


def g(name, box, ax, gr, k, step=20):
    c = im.crop([round(v * S) for v in box]).resize((round((box[2] - box[0]) * k), round((box[3] - box[1]) * k)), Image.LANCZOS)
    c = c.point(lambda v: min(255, int(255 * (v / 255) ** .6)))
    d = ImageDraw.Draw(c)
    for u in range(-700, 700, step):
        X, Y = (ax + u - box[0]) * k, (gr - u - box[1]) * k
        col = (255, 0, 0) if u % 100 == 0 else (0, 110, 255)
        if 0 <= X < c.width:
            d.line([(X, 0), (X, c.height)], fill=col); d.text((X + 1, 1), str(u), fill=(200, 0, 0))
        if 0 <= Y < c.height:
            d.line([(0, Y), (c.width, Y)], fill=col); d.text((1, Y), str(u), fill=(200, 0, 0))
    c.save(f'rev/grid_{name}.png')


if __name__ == '__main__':
    g('front_head', (190, 170, 490, 450), 337.5, 636, 5)
    g('front_arm', (330, 220, 600, 650), 337.5, 636, 3.4)
    g('front_low', (180, 380, 460, 655), 337.5, 636, 5)
    g('side_head', (685, 200, 905, 450), 1020, 641, 6)
    g('side_body', (820, 185, 1220, 460), 1020, 641, 4)
    g('side_arm', (680, 330, 1010, 655), 1020, 641, 4.5)
    g('side_tail', (930, 330, 1370, 625), 1020, 641, 3.6)
    g('back', (1410, 170, 1925, 655), 1667.5, 636, 3)
    g('top', (365, 700, 985, 1062), 700, 882, 2.6)
    g('bottom', (1095, 700, 1725, 1062), 1430, 882, 2.6)

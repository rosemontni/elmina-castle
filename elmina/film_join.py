"""Joins the pictures of the castle film with its closing card and sound (owner: Claude).
  python elmina/film_join.py PICTURES SOUND.wav OUT.mp4 [--quality 21] [--width 1920]
Stops if a picture is missing. Needs Pillow and ffmpeg."""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

FPS, LAST, END = 24, 1824, 84                                       # the card fills the time from the last picture to the end of the sound
CARD = [('Elmina Castle, Ghana', 64, 0),
        ('The castle is drawn from plans of 1774 and modern surveys, the shore from a map of 1799.', 34, 70),
        ('A simulation with 400 captives gave the places of the 338 people in this room.', 34, 24),
        ('Their faces and clothes, the soldiers, the clerks and the townspeople are imagined.', 34, 24)]


def opt(name, d):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else d


def card():
    im = Image.new('RGB', (1920, 1080), (8, 8, 8))
    d, rows = ImageDraw.Draw(im), []
    for text, size, gap in CARD:
        f = ImageFont.truetype('georgia.ttf', size)
        rows.append((text, f, gap, size))
    y = (1080 - sum(g + s * 1.3 for _, _, g, s in rows)) / 2
    for text, f, gap, size in rows:
        y += gap
        d.text((960, y), text, font=f, fill=(226, 222, 212), anchor='ma')
        y += size * 1.3
    return im


if __name__ == '__main__':
    folder, sound, out = sys.argv[1:4]
    names = [os.path.join(folder, 'f%04d.jpg' % i) for i in range(LAST)]
    gone = [n for n in names if not os.path.exists(n)]
    if gone:
        sys.exit('%d pictures missing, first %s' % (len(gone), gone[0]))
    w = int(opt('--width', 1920))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', sound,
                          '-vf', 'scale=%d:-2:flags=lanczos,format=yuv420p' % w, '-c:v', 'libx264', '-preset', 'slow', '-crf', opt('--quality', '21'), '-tune', 'film',
                          '-c:a', 'aac', '-b:a', '160k', '-t', str(END), '-map_metadata', '-1', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n in names:
        with open(n, 'rb') as f:
            p.stdin.write(f.read())
    base, black = card(), Image.new('RGB', (1920, 1080))
    total = END * FPS - LAST
    for i in range(total):
        k = min(1, max(0, (i - 16) / 30), max(0, (total - 1 - i) / 24))      # from black and back to black
        Image.blend(black, base, k).save(p.stdin, 'JPEG', quality=95)
    p.stdin.close()
    sys.exit(p.wait())

"""Render both article charts from archived CSV files with Pillow."""
import csv
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parents[1]
S = 6
INK, BLUE, ORANGE, GRID = '#182431', '#145f82', '#ca551a', '#ccd5dc'


def read(name):
    with (BASE / 'results' / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def font(bold):
    for directory, family in [('/System/Library/Fonts/Supplemental', 'Arial'),
                              ('C:/Windows/Fonts', 'arial'),
                              ('/usr/share/fonts/truetype/liberation2', 'LiberationSans')]:
        suffix = {'Arial': ' Bold' if bold else '', 'arial': 'bd' if bold else '',
                  'LiberationSans': '-Bold' if bold else '-Regular'}[family]
        path = Path(directory) / (family + suffix + '.ttf')
        if path.exists():
            return ImageFont.truetype(str(path), 10*S)
    raise RuntimeError('Install Arial or Liberation Sans')


regular, strong = font(False), font(True)


def render(name, series, data, counts, stacked):
    im = Image.new('RGB', (350*S, 155*S), 'white')
    d = ImageDraw.Draw(im)

    def label(x, y, text, bold=False, align='lm', color=INK):
        d.text((x*S, y*S), str(text), font=strong if bold else regular,
               fill=color, anchor=align)

    def rect(l, t, r, b, color):
        d.rectangle(tuple(round(i*S) for i in (l, t, r, b)), fill=color)

    left, right = 132, 259
    start, end, step = (0, 750, 250) if stacked else (55, 80, 5)

    def scale(v):
        assert start <= v <= end
        return left+(v-start)*(right-left)/(end-start)

    label(1, 8, 'Правило' if stacked else 'Условие', True)
    if stacked:
        rect(128, 4, 136, 12, BLUE)
        label(140, 8, 'Верно')
        rect(187, 4, 195, 12, ORANGE)
        label(199, 8, 'Ошибка')
    else:
        label(193, 8, 'Полнота, %', True, 'mm')
    for x, key in zip((282, 307, 346), counts):
        label(x, 8, key, True, 'rm')
    rect(0, 17, 349, 17.6, INK)
    for tick in range(start, end+1, step):
        x = scale(tick)
        rect(x, 20, x+.5, 137, GRID)
        label(x, 147, tick, align='mm')
    for i, (key, title) in enumerate(series):
        row = data[key]
        c, w, last = (int(row[k]) for k in ('correct','wrong','answers' if stacked else 'missed'))
        y = 28+i*20
        highlight = key in ('linked','motion')
        label(1, y, title, highlight)
        if stacked:
            assert c+w == last and int(row['P']) == 720
            rect(left, y-5, scale(c), y+5, BLUE)
            rect(scale(c), y-5, scale(last), y+5, ORANGE)
        else:
            assert c+w+last == int(row['positives']) == 120
            v = c/120*100
            x = scale(v)
            color = ORANGE if highlight else BLUE
            d.ellipse(((x-3.1)*S,(y-3.1)*S,(x+3.1)*S,(y+3.1)*S),fill=color)
            offset = 6 if v < 70 else -6
            label(x+offset, y, f'{v:.1f}'.replace('.',','), True,
                  'lm' if offset>0 else 'rm',color)
        for x, value in zip((282,307,346),(c,w,last)):
            label(x, y, value, highlight, 'rm')
    im.save(BASE.parent / 'figures' / name, dpi=(600,600))


render('conditions.png', [
    ('clean','Без искажения'), ('uneven_light','Градиент освещения'),
    ('shadow_blur','Тень и поворот'), ('glare','Светлая полоса'),
    ('low_resolution','Снижение разрешения'), ('motion','Горизонтальный смаз')],
    {r['subset']:r for r in read('summary.csv')
     if (r['file'],r['mode'],r['split'],r['method']) == ('new','raw','test','context')},
    ('C','W','Проп.'), False)
render('methods.png', [
    ('unique','Единственная дата'), ('keyword','Прямая подпись'),
    ('previous','Предыдущий блок'), ('fifo','Очередь подписей'),
    ('linked','Пространственная связь'), ('context','Взвешенная формула')],
    {r['method']:r for r in read('additional.csv')
     if (r['dataset'],r['case']) == ('layout','all')}, ('C','W','B'), True)

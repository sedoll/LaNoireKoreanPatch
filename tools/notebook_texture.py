"""Draw the Korean lettering of the notebook UI texture with Noto Sans KR.

    python tools/notebook_texture.py <original english notebook_page_text.dds> <out.bin> [preview.png]

The game stores this 512x512 DXT5 atlas upside down. Only the 4x4 blocks touched by Korean lettering are
written (<I block index><16 bytes> records), so the original artwork is never redistributed: patcher.py
puts the blocks on top of the user's own file.
"""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import dxt5

TTF = os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts', 'NotoSansKR-VF.ttf')
NAVY, RED = (76, 92, 100), (146, 105, 114)  # ink colours of the original
SS = 8  # supersampling

# text, box (x0, y0, x1, y1) around the English word in upright pixels, font size, align, options
#   red: dark red ink / L, R: extend the ruled line on that side up to the shorter Korean word / fill: draw the whole solid button
WORDS = [(t, (0, 16 * i, 100, 16 * i + 16), 16, 'c', '') for i, t in enumerate(('인물', '단서', '장소', '단서', '장소', '질문', '증거'))]
WORDS += [('설명', (0, 118, 98, 138), 16, 'c', 'red')]
WORDS += [(t, (101, 50 + 32 * i, 212, 78 + 32 * i), 23, 'l', '') for i, t in enumerate(('인물', '단서', '장소'))]
WORDS += [(t, (128, 16 * i, 280, 16 * i + 16), 16, 'c', '') for i, t in enumerate(('관련 인물', '사건 브리핑', '사건 목표'))]
WORDS += [(t, (214, 49 + 16 * i, 300, 64 + 16 * i), 11, 'l', 'red' if t in ('범죄', '장소') else '') for i, t in enumerate(
    ('사건', '사건 번호', '파트너', '이름', '설명', '주소', '발견 장소', '범죄', '장소', '메모', '갱신', '계급', '통찰'))]
WORDS += [(t, (326, 32 * i + 5, 490, 32 * i + 27), 17, 'c', '') if i != 1 else (t, (312, 32, 504, 64), 17, 'c', 'fill') for i, t in enumerate(
    ('목적지로 설정', '현재 목적지', '증거 검토', '사건 목표', '직감', '오답 하나 제거', '커뮤니티에 묻기', '모든 단서 표시'))]
WORDS += [
    ('(각각 직감 포인트 1점 소모)', (238, 256, 398, 271), 11.5, 'c', ''),
    ('현재 계급', (271, 273, 363, 288), 15, 'c', 'LR'),
    ('직감 포인트', (263, 293, 371, 310), 15, 'c', 'LR'),
    ('도움말', (350, 317, 404, 340), 17, 'c', ''),
    ('다음 계급 보상', (260, 341, 360, 353), 11.5, 'c', 'LR'),
    ('계급', (240, 353, 292, 371), 17, 'c', ''),
    ('직감', (326, 353, 406, 371), 17, 'c', ''),
    ('부서', (301, 369, 333, 386), 15, 'c', 'LR'),
    ('형법', (280, 391, 355, 408), 15, 'c', 'red LR'),
    ('도움말 옵션', (280, 445, 356, 460), 12.5, 'c', ''),
    ('이름', (214, 455, 240, 471), 11, 'l', 'R'),
    ('눈', (214, 477, 235, 493), 11, 'l', 'R'),
    ('머리', (214, 499, 235, 512), 11, 'l', 'R'),
    ('나이', (361, 477, 379, 493), 9.5, 'c', 'LR'),
    ('성별', (361, 499, 379, 512), 9.5, 'c', 'LR'),
]
WORDS += [(t, (x, 448 + 11 * i, x + 60, 459 + 11 * i), 10.5, 'l', '') for x, col in (
    (20, ('교통과', '강력과', '절도과')), (119, ('풍속과', '방화과', '사기과'))) for i, t in enumerate(col)]
WORDS += [(t, (454, 444 + 11 * i, 512, 455 + 11 * i), 10.5, 'l', 'red') for i, t in enumerate(
    ('중절도', '절도/날치기', '무장 강도', '폭행', '살인', '침입 절도'))]


def draw(text, size, cx, cy, align, left):
    """Coverage (512x512, 0..1) of text centred on (cx, cy) or starting at x = left."""
    font = ImageFont.truetype(TTF, round(size * SS)); font.set_variation_by_axes([700])
    im = Image.new('L', (512 * SS, 512 * SS), 0)
    l, t, r, b = font.getbbox(text, anchor='ls')
    _, rt, _, rb = font.getbbox('가', anchor='ls')  # same baseline for every word of a group
    x = left * SS - l if align == 'l' else cx * SS - (l + r) / 2
    ImageDraw.Draw(im).text((x, cy * SS - (rt + rb) / 2), text, font=font, fill=255, anchor='ls')
    return np.array(im.resize((512, 512), Image.BOX)) / 255


def render(orig):
    out = orig.astype(float); rng = np.random.default_rng(1947)
    worn = 1 - 0.22 * rng.random((512, 512)) ** 3  # slightly uneven letterpress ink
    for text, (x0, y0, x1, y1), size, align, opt in WORDS:
        old = orig[y0:y1, x0:x1, 3] > 90
        ys, xs = np.where(old)
        assert len(ys), text
        cx, cy, left = x0 + (xs.min() + xs.max() + 1) / 2, y0 + (ys.min() + ys.max() + 1) / 2, x0 + xs.min()
        ink = draw(text, size, cx, cy, align, left)
        cols = np.where(ink.max(0) > .05)[0]; rows = np.where(ink.max(1) > .05)[0]
        limit = 512 if align == 'l' else x1
        assert cols[0] >= x0 - 1 and cols[-1] <= limit and rows[-1] < 512, f'{text}: does not fit'
        color = RED if 'red' in opt else NAVY
        if 'fill' in opt:  # letters are cut out of the solid button
            im = Image.new('L', (512 * SS, 512 * SS), 0)
            ImageDraw.Draw(im).rounded_rectangle([v * SS for v in (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)], 9 * SS, fill=255)
            shape = np.array(im.resize((512, 512), Image.BOX)) / 255
            grain = rng.normal(size=(y1 - y0 + 1, x1 - x0 + 1))  # mottled ink, same spread as the original button
            grain = (grain[:-1, :-1] + .45 * grain[:-1, 1:] + .3 * grain[1:, :-1]) / 1.14
            out[y0:y1, x0:x1, :3] = np.clip(np.array([78, 93, 101]) + 13 * grain[..., None], 30, 150)
            out[y0:y1, x0:x1, 3] = (shape * (1 - ink) * 255)[y0:y1, x0:x1]
            continue
        out[y0:y1, x0:x1, 3] = 0
        if 'L' in opt: out[y0:y1, x0:cols[0] - 4] = orig[y0:y1, x0 - 6:x0 - 5]
        if 'R' in opt: out[y0:y1, cols[-1] + 5:x1] = orig[y0:y1, x1 + 5:x1 + 6]
        m = ink > 0
        out[m, :3] = color
        out[..., 3] = np.maximum(out[..., 3], ink * worn * 250)
        pad = (slice(y0, y1), slice(x0, x1)); empty = out[pad][..., 3] == 0  # no colour fringe from filtering
        out[pad][empty, :3] = color
    return out.round().astype(np.uint8)


def main(src, dst, preview=None):
    raw = open(src, 'rb').read()
    orig = np.array(Image.open(src).convert('RGBA'))[::-1]
    assert orig.shape == (512, 512, 4) and len(raw) == 128 + 512 * 512
    new = render(orig)
    visible = (new[..., 3] > 0) | (orig[..., 3] > 0)
    changed = ((new != orig).any(2) & visible)[::-1].reshape(128, 4, 128, 4).any((1, 3)).ravel()
    enc = dxt5.encode(new[::-1])
    with open(dst, 'wb') as f:
        for i in np.where(changed)[0]: f.write(struct.pack('<I', i) + enc[16 * i:16 * i + 16])
    print(f'  notebook: {len(WORDS)} words, {changed.sum()} of {len(changed)} blocks')
    if preview:
        bg = Image.new('RGBA', (512, 512), (200, 200, 190, 255)); bg.alpha_composite(Image.fromarray(new))
        bg.convert('RGB').resize((1024, 1024)).save(preview)


if __name__ == '__main__':
    main(*sys.argv[1:])

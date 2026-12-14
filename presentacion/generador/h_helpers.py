import json, html

OUT = '/home/pablo/cuarto/sistemas_biometricos/reconocimiento-facial/presentacion/index.html'
REF = '/home/pablo/cuarto/sistemas_biometricos/reconocimiento-facial/outputs/evaluation/reference.json'
TPL = json.load(open(D + 'maeb_t.json'))
AUG = json.load(open(D + 'datos.json'))

def fmt(v, d=3):
    return f'{v:.{d}f}'.replace('.', ',')

S = []
def slide(body, notes, tm, crumb='', scene=None, bare=False, section=False):
    attrs = ' class="slide sec"' if section else ' class="slide"'
    if scene: attrs += f' data-scene="{scene}"'
    if crumb: attrs += f' data-crumb="{crumb}"'
    if bare: attrs += ' data-bare'
    if section: attrs += ' data-section'
    S.append(f'<section{attrs}>\n{body}\n<aside class="notes"><span class="tm">{tm}</span>{notes}</aside>\n</section>')

def head(title, sub=''):
    s = f'<div class="pad ctr"><h2 class="display a" style="--i:0">{title}</h2>'
    if sub: s += f'<p class="sub a" style="--i:1">{sub}</p>'
    return s + '</div>'

# ------------------------------------------------------------------ objeto facial (Maeb)
DET = dict(bbox=(90.2, 124.1, 400.0, 549.7), lm=[(225.4, 318.9), (407.6, 340.7), (323.0, 389.9), (230.4, 527.0), (367.9, 545.4)])
ARCREF = [(38.2946, 51.6963), (73.5318, 51.5014), (56.0252, 71.7366), (41.5493, 92.3655), (70.7299, 92.2041)]

def faceobj(fid, left, top, w, cls='faceobj', score=True, det=None, photo='img/det_maeb.jpg', aligned='img/alineada_maeb.png', conf='0,9994'):
    det = det or DET
    k = w / 600; h = round(720 * k); oy = (h - w) / 2; a = w / 112
    bx, by, bw, bh = [v * k for v in det['bbox']]
    idattr = f' id="{fid}"' if fid else ''
    out = [f'<div class="{cls}"{idattr} style="left:{left}px;top:{top}px;width:{w}px;height:{h}px">',
           f'<img class="photo" src="{photo}" alt="Foto de Maeb" style="left:0;top:0;width:{w}px;height:{h}px">',
           f'<img class="aligned" src="{aligned}" alt="La misma cara alineada a 112 por 112 píxeles" style="left:0;top:{oy:.0f}px;width:{w}px;height:{w}px">',
           f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true">',
           f'<rect class="box" x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="6"/>']
    c = w / 12
    for i in range(1, 12):
        out.append(f'<line class="gridl" x1="{i*c:.1f}" y1="{oy:.1f}" x2="{i*c:.1f}" y2="{oy+w:.1f}"/><line class="gridl" x1="0" y1="{oy+i*c:.1f}" x2="{w}" y2="{oy+i*c:.1f}"/>')
    for (px, py), (ax, ay) in zip(det['lm'], ARCREF):
        sx, sy = px * k, py * k; tx, ty = ax * a, ay * a + oy
        out.append(f'<g class="lmg" style="--dx:{tx-sx:.1f}px;--dy:{ty-sy:.1f}px"><circle class="lm" cx="{sx:.1f}" cy="{sy:.1f}" r="{max(7, w/50):.1f}"/></g>')
    out.append('</svg>')
    if score:
        out.append(f'<span class="scoretag" style="left:{bx:.0f}px;top:{max(by-46,0):.0f}px;font-size:20px">puntuación {conf}</span>')
    out.append('</div>')
    return ''.join(out)

def pose(left, top, w, box=False, **kw):
    cls = 'faceobj pose s-box s-lm' if box else 'faceobj pose s-lm s-align s-grid'
    return faceobj('', left, top, w, cls=cls, score=False, **kw)

def vecsvg(vid, left, top, w=512, h=84, on=False, cls='a fade', tpl=None):
    TPL_ = tpl or TPL
    m = max(abs(v) for v in TPL_); bw = w / 512; mid = h / 2
    idattr = f' id="{vid}"' if vid else ''
    r = [f'<svg class="vecsvg{" on" if on else ""}"{idattr} style="left:{left}px;top:{top}px" width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-label="Los 512 valores de la plantilla de Maeb">',
         f'<line x1="0" y1="{mid}" x2="{w}" y2="{mid}" stroke="#C9CEC5" stroke-width="1"/>']
    for i, v in enumerate(TPL_):
        hh = max(1, abs(v) / m * (mid - 2)); y = mid - hh if v >= 0 else mid
        r.append(f'<rect class="{"" if v >= 0 else "neg"}" x="{i*bw:.2f}" y="{y:.1f}" width="{bw*.8:.2f}" height="{hh:.1f}"/>')
    r.append('</svg>')
    return ''.join(r)

def meter(v, kind=''):
    return f'<div class="meter {kind}"><b data-v="{max(v,0)*100:.1f}"></b><u></u></div>'

DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#123624"/></marker>'
        '<marker id="ahr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#8E5A53"/></marker></defs>')

def separator(n, name, sub, tm, note, box=False):
    slide(f'''
<div class="a fade" style="--i:0">{pose(680, 90, 240, box)}</div>
<div class="pad ctr" style="top:420px">
  <p class="block a" style="--i:1">Bloque {n}</p>
  <h2 class="display-l a" style="--i:2">{name}</h2>
  <p class="sub a" style="--i:3">{sub}</p>
</div>
''', note, tm, crumb=name, section=True)


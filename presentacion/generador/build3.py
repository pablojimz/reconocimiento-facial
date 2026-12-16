import json, html, math
import os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
exec(open(D + 'h_helpers.py').read())
exec(open(D + 'h_tf.py').read())

def head(title, lead=''):
    s = f'<div class="hd"><h2 class="display a" style="--i:0">{title}</h2>'
    if lead: s += f'<p class="lead a" style="--i:1">{lead}</p>'
    return s + '</div>'

def li(mark, text, cls='green'):
    return f'<p class="li2"><b class="k {cls}">{mark}</b><span>{text}</span></p>'


def vecgrid(vid, left, top, cols=32, cell=13):
    m = max(abs(v) for v in TPL); rows = 512 // cols
    def col(v):
        k = (abs(v) / m) ** .6; base = (18, 54, 36) if v >= 0 else (142, 90, 83)
        return 'rgb(%d,%d,%d)' % tuple(round(255 + (b - 255) * k) for b in base)
    r = [f'<svg class="vecgrid" id="{vid}" style="left:{left}px;top:{top}px" width="{cols*cell}" height="{rows*cell}" viewBox="0 0 {cols*cell} {rows*cell}" aria-label="Los 512 números de la plantilla de Maeb: verde, positivos; rosa, negativos">']
    for i, v in enumerate(TPL):
        r.append(f'<rect x="{(i % cols) * cell}" y="{(i // cols) * cell}" width="{cell-1.5}" height="{cell-1.5}" fill="{col(v)}"/>')
    r.append('</svg>')
    return ''.join(r)


CTRL = json.load(open(D + 'ctrl_maeb.json'))
def faceobj_q(fid, left, top, w):
    k = w / 600; h = round(720 * k); oy = (h - w) / 2; a = w / 112
    bx, by, bw, bh = [v * k for v in CTRL['bbox']]
    out = [f'<div class="faceobj" id="{fid}" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px">',
           f'<img class="photo" src="img/ctrl_maeb.jpg" alt="Foto de consulta de Maeb, distinta de la inscrita" style="left:0;top:0;width:{w}px;height:{h}px">',
           f'<img class="aligned" src="img/ctrl_maeb_alineada.png" alt="La cara de consulta alineada" style="left:0;top:{oy:.0f}px;width:{w}px;height:{w}px">',
           f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true"><rect class="box" x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{min(bh, h - by - 2):.1f}" rx="3"/>']
    c = w / 12
    for i in range(1, 12):
        out.append(f'<line class="gridl" x1="{i*c:.1f}" y1="{oy:.1f}" x2="{i*c:.1f}" y2="{oy+w:.1f}"/><line class="gridl" x1="0" y1="{oy+i*c:.1f}" x2="{w}" y2="{oy+i*c:.1f}"/>')
    for (px, py), (ax, ay) in zip(CTRL['lm'], ARCREF):
        sx, sy = px * k, py * k; tx, ty = ax * a, ay * a + oy
        out.append(f'<g class="lmg" style="--dx:{tx-sx:.1f}px;--dy:{ty-sy:.1f}px"><circle class="lm" cx="{sx:.1f}" cy="{sy:.1f}" r="7"/></g>')
    out.append('</svg></div>')
    return ''.join(out)

def huella(cx, cy):
    T = CTRL['tpl']; m = max(abs(v) for v in T); r0 = 78
    o = [f'<svg class="huella abs" id="sysVec" style="left:{cx-150}px;top:{cy-150}px" width="300" height="300" viewBox="-150 -150 300 300" aria-label="Los 512 valores de la plantilla de consulta dispuestos en círculo">']
    o.append(f'<circle r="{r0}" fill="none" stroke="#C9CEC5" stroke-width="1.5"/>')
    for i, v in enumerate(T):
        ang = math.radians(-90 + i * 360 / 512); L = abs(v) / m
        r1, r2 = (r0, r0 + L * 66) if v >= 0 else (r0 - L * 48, r0)
        o.append(f'<line x1="{r1*math.cos(ang):.1f}" y1="{r1*math.sin(ang):.1f}" x2="{r2*math.cos(ang):.1f}" y2="{r2*math.sin(ang):.1f}" stroke="{"#123624" if v >= 0 else "#C49089"}" stroke-width="1.6" style="--i:{i}"/>')
    o.append('<text y="-4" text-anchor="middle" style="font:700 30px var(--display);fill:#101411">512</text><text y="22" text-anchor="middle" style="font:600 16px var(--body);fill:#333A35">números</text></svg>')
    return ''.join(o)

def brujula(cx, cy, R=165):
    thr = math.degrees(math.acos(.406))
    o = [f'<svg class="brujula abs" id="cmp" style="left:{cx-R-70}px;top:{cy-R-50}px;overflow:visible" width="{2*R+140}" height="{2*R+100}" viewBox="{-R-70} {-R-50} {2*R+140} {2*R+100}" aria-label="La plantilla de consulta como una flecha; cada plantilla de la galería está a su ángulo real; solo la de Maeb cae dentro del cono del umbral">']
    o.append(f'<circle class="q" r="{R}" fill="none" stroke="#E2E5DF" stroke-width="2"/>')
    t = math.radians(thr)
    o.append(f'<path class="cone" d="M0 0 L{-R*math.sin(t):.1f} {-R*math.cos(t):.1f} A{R} {R} 0 0 1 {R*math.sin(t):.1f} {-R*math.cos(t):.1f} Z" fill="rgba(18,54,36,.10)" stroke="#123624" stroke-dasharray="7 5" stroke-width="2"/>')
    o.append(f'<text class="cone" x="{-R*math.sin(t)-6:.0f}" y="{-R*math.cos(t)-10:.0f}" text-anchor="end" style="font:600 17px var(--body);fill:#123624" transform="translate(0 -26)">umbral 0,406 ≈ {round(thr)}°</text>')
    side = 1
    for i, (ident, sv) in enumerate(sorted(CTRL['scores'], key=lambda e: -e[1])):
        th = math.radians(math.degrees(math.acos(max(-1, min(1, sv)))))
        if ident == 'maeb':
            x, y = R * math.sin(th), -R * math.cos(th)
            o.append(f'<g class="hit" style="--a:{math.degrees(th):.1f}deg"><line x1="0" y1="0" x2="0" y2="{-R}" stroke="#123624" stroke-width="5"/><circle cx="0" cy="{-R}" r="9" fill="#123624"/></g><g class="hit-l"><text x="{x+14:.0f}" y="{y-6:.0f}" style="font:700 19px var(--body);fill:#123624">Maeb: 0,56</text></g>')
            continue
        side = -side
        o.append(f'<g class="gl" style="--a:{side * math.degrees(th):.1f}deg;--i:{i}"><line x1="0" y1="0" x2="0" y2="{-R}" stroke="#C49089" stroke-width="1.6"/><circle cx="0" cy="{-R}" r="3.5" fill="#C49089"/></g>')
    o.append(f'<g class="q"><line x1="0" y1="0" x2="0" y2="{-R-8}" stroke="#101411" stroke-width="5"/><path d="M0 {-R-22} L-10 {-R-2} L10 {-R-2} Z" fill="#101411"/><text x="0" y="{-R-30}" text-anchor="middle" style="font:700 18px var(--body);fill:#101411">consulta</text></g>')
    o.append('</svg>')
    return ''.join(o)

MAEB2 = json.load(open(D + 'maeb2.json'))
# ================================================================== 1 portada
slide(f'''
<div class="hd" style="right:640px">
  <h1 class="a" style="--i:0;font:700 74px/1.04 var(--display);letter-spacing:-.03em">Reconocimiento facial con RetinaFace y TransFace-B</h1>
  <p class="p26 a" style="--i:1;margin-top:28px">Sistemas Biométricos. Grupo Maeb</p>
  <p class="p26 a" style="--i:2;margin-top:12px">Rafael Expósito Muñoz, Jesús Martínez Ortiz, Pablo Jiménez Castro y Javier Martín Jurado</p>
</div>
{vecsvg('covVec', 96, 640, w=760, h=110, tpl=MAEB2['tpl'])}
<p class="p22 abs a" style="--i:4;left:96px;top:762px">Plantilla de 512 valores obtenida de esta foto de Maeb</p>
{faceobj('cov', 1084, 160, 420, det=MAEB2, photo='img/maeb2.jpg', aligned='img/maeb2_alineada.png', conf='0,9987')}
''', 'Presentación (unos 15 segundos). La animación resume el sistema con otra foto de Maeb, distinta de la inscrita (el sistema la identifica como Maeb con 0,627): RetinaFace dibuja la caja y los cinco puntos, la cara se alinea a 112 × 112 píxeles, TransFace la divide en 144 parches y devuelve la plantilla de 512 valores que aparece a la izquierda. Orden: sistema, RetinaFace, TransFace-B, evaluación propia y evaluación recibida.',
      'Portada', scene='cover', bare=True)

# ================================================================== 2 sistema
flow = [('Fotografía', 'Ruta o imagen en color'),
        ('Detección', 'RetinaFace: cara y cinco puntos'),
        ('Alineación', '112 × 112 px con la geometría de ArcFace'),
        ('Extracción', 'TransFace-B: plantilla de 512 valores'),
        ('Comparación', 'Similitud coseno ≥ 0,406')]
NW, NG, NT = 256, 32, 600
nodes = ''.join(f'<div class="node a" style="--i:{i+3};left:{96+i*(NW+NG)}px;top:{NT}px;width:{NW}px"><span class="n">{i+1}</span><p class="title">{t}</p><p class="body">{b}</p></div>' for i, (t, b) in enumerate(flow))
g50 = ''.join(f'<span class="g50" style="left:{(i%10)*52}px;top:{(i//10)*52}px"></span>' for i in range(50))
slide(head('Funcionamiento del sistema', 'El sistema <b>inscribe, verifica e identifica</b> personas a partir de una fotografía. Cada foto atraviesa <b>cinco etapas</b> y se convierte en una <b>plantilla de 512 valores</b>, que se compara con las plantillas inscritas.') + f"""
{faceobj_q('sysFace', 96, 250, 250)}
{huella(600, 400)}
<svg class="abs" style="left:0;top:0;overflow:visible;pointer-events:none" width="1600" height="900"><path id="sysBeam" d="M770 400 L1120 400" stroke="#123624" stroke-width="3" fill="none" marker-end="url(#ah)" style="opacity:0"/></svg>
{brujula(1330, 440, R=140)}
<p class="h30 abs green" id="sysRes" style="left:800px;top:430px;font-size:26px;width:290px">Identificada: Maeb<br><span class="p22">0,56 ≥ 0,406; las otras 49 plantillas, en rosa, quedan fuera</span></p>
<div id="pipe">{nodes}</div>
<p class="p22 abs a" style="--i:9;left:96px;top:790px;width:1408px">Verificación 1:1: compara con la identidad reclamada. Identificación 1:N: busca la más parecida o responde que no está inscrita.</p>
""", 'La animación sigue una foto de control de Maeb, distinta de la inscrita, por el sistema. La huella circular son los 512 valores reales de su plantilla: hacia fuera en verde los positivos, hacia dentro en rosa los negativos. La plantilla es una dirección: a la derecha, la flecha negra es la consulta y cada línea, una de las 50 plantillas de la galería, colocada a su ángulo real (arccos de la similitud). El cono es el umbral 0,406, unos 66°: solo la plantilla de Maeb cae dentro (0,56, unos 56°); las demás quedan a 81° o más. Por eso un único umbral sobre el coseno basta. RetinaFace con ResNet-50 localiza la cara y cinco puntos (umbral de confianza 0,7). Los puntos permiten alinear la cara a la geometría de referencia de ArcFace en 112 × 112 píxeles. TransFace-B genera un vector de 512 valores; la normalización L2 produce la plantilla. En identificación se compara con las 50 plantillas de la galería y se devuelve la más parecida si alcanza 0,406; en verificación, solo con la identidad reclamada. Los modelos se usan con sus pesos publicados; el instalador fija la revisión del código y comprueba el SHA-256 de los pesos.',
      'Sistema · 0:00–0:50', crumb='Sistema', scene='sistema')



# ================================================================== 4 RetinaFace
def slab(x, y, w, h, d, fill, stroke, s, label=''):
    top = f'{x},{y} {x+d},{y-d*.6} {x+w+d},{y-d*.6} {x+w},{y}'
    side = f'{x+w},{y} {x+w+d},{y-d*.6} {x+w+d},{y+h-d*.6} {x+w},{y+h}'
    g = [f'<g data-s="{s}"><polygon points="{top}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>',
         f'<polygon points="{side}" fill="{fill}" stroke="{stroke}" stroke-width="1.6" opacity=".8"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>']
    if label: g.append(f'<text class="t" x="{x+12}" y="{y+h-11}">{label}</text>')
    return ''.join(g) + '</g>'

def rf_diagram():
    o = ['<svg class="dia" id="rfDia" style="left:96px;top:250px" width="1408" height="380" viewBox="0 0 1408 380" aria-label="Arquitectura de RetinaFace: red base, pirámide, módulos de contexto y cabezas">', DEFS]
    o.append('<g data-s="1"><image href="img/maeb2.jpg" x="0" y="60" width="220" height="264"/><text class="ts" x="0" y="352">Ejemplo: filtro de bordes 3 × 3</text></g>')
    o.append('<path data-s="1" class="arw" d="M228 206 L262 206"/>')
    C = [(270, 290, 180, 'C3'), (288, 200, 150, 'C4'), (306, 110, 120, 'C5')]
    P = [(570, 290, 180, 'P3'), (588, 200, 150, 'P4'), (606, 110, 120, 'P5')]
    for x, y, w, lab in C: o.append(slab(x, y, w, 44, 24, '#F6E9E7', '#8E5A53', 2, lab))
    o.append('<text data-s="2" class="t" x="270" y="40">Red base ResNet-50</text>')
    for (x, y, w, lab), c in zip(P, C): o.append(f'<path data-s="3" class="arw" d="M{c[0]+c[2]+30} {y+22} L{x-8} {y+22}"/>')
    for x, y, w, lab in P: o.append(slab(x, y, w, 44, 24, '#DCE6DF', '#123624', 3, lab))
    for (x, y, w, lab) in P[1:]: o.append(f'<path data-s="3" class="arw r" d="M{x+w/2} {y+48} L{x+w/2-10} {y+84}"/>')
    o.append('<text data-s="3" class="t" x="570" y="40">Pirámide</text>')
    for x, y, w, lab in P:
        o.append(f'<path data-s="4" class="arw" d="M{x+w+32} {y+22} L926 {y+22}"/>')
        o.append(f'<rect data-s="4" x="932" y="{y}" width="130" height="44" rx="10" fill="#fff" stroke="#123624" stroke-dasharray="6 5" stroke-width="2.2"/>')
    o.append('<text data-s="4" class="t" x="932" y="40">Contexto</text>')
    for x, y, w, lab in P: o.append(f'<path data-s="5" class="arw" d="M1066 {y+22} C 1100 {y+22}, 1100 212, 1124 212"/>')
    o.append('<g data-s="5"><rect x="1130" y="166" width="120" height="92" rx="14" fill="#123624"/><text x="1148" y="219" style="fill:#fff;font-size:22px;font-weight:700">Cabezas</text></g>')
    outs = [('¿cara?', 70), ('caja', 136), ('5 puntos', 202)]
    for t, y in outs:
        o.append(f'<path data-s="6" class="arw" d="M1254 212 L1284 {y+22}"/>')
        o.append(f'<g data-s="6"><rect x="1290" y="{y}" width="118" height="46" rx="10" fill="#DCE6DF" stroke="#123624"/><text class="t" x="1302" y="{y+31}">{t}</text></g>')
    o.append('<path data-s="7" class="arw r" d="M1254 222 L1284 290"/>')
    o.append('<g data-s="7"><rect x="1290" y="268" width="118" height="46" rx="10" fill="#fff" stroke="#8E5A53" stroke-dasharray="6 5" stroke-width="2"/><text class="t" x="1300" y="299" style="fill:#8E5A53">malla 3D</text><text class="ts" x="1290" y="342" style="fill:#8E5A53">solo en el artículo,</text><text class="ts" x="1290" y="364" style="fill:#8E5A53">al entrenar</text></g>')
    o.append('</svg>')
    return ''.join(o)

caps = [('Red base', 'Sus filtros recorren la foto y extraen bordes y rasgos; las últimas capas los combinan en información de alto nivel'),
        ('Pirámide', 'Une el alto nivel de las últimas capas con el detalle fino de las primeras: caras de 16 a 512 px'),
        ('Contexto', 'Amplía la zona que ve cada posición para aprovechar el entorno de la cara'),
        ('Cabezas', 'Para cada ancla, indican si hay una cara, su caja y sus cinco puntos')]
cc = ''.join(f'<div class="a" style="--i:{i+3}"><p class="h30">{t}</p><p class="p22" style="margin-top:6px">{b}</p></div>' for i, (t, b) in enumerate(caps))
slide(head('Arquitectura de RetinaFace', 'RetinaFace es un detector de <b>una sola etapa</b>: en una pasada por la red indica <b>dónde hay caras</b>, con qué confianza y dónde están sus <b>cinco puntos</b>. El sistema usa la versión con ResNet-50.') + f'''
<div class="a fade" style="--i:2">{rf_diagram()}</div>
<canvas class="abs a fade" style="--i:2;left:96px;top:310px" id="cvConv" width="220" height="264" data-src="img/maeb2.jpg" data-edge="img/maeb2_bordes.png" aria-label="Un filtro de 3 × 3 recorre la foto de Maeb y la convierte en un mapa de bordes"></canvas>
<div class="abs" style="left:96px;top:670px;width:1408px;display:grid;grid-template-columns:repeat(4,1fr);gap:40px">{cc}</div>
''', 'Pirámide: las últimas capas de la ResNet saben que algo es una cara pero con poca resolución; las primeras conservan el detalle fino. El camino descendente amplía ×2 el mapa profundo y lo suma al más fino, y cada nivel busca un tamaño de cara: anclas de 16 y 32 px en P3, 64 y 128 en P4, 256 y 512 en P5. Sobre la foto se ve un filtro convolucional de 3 × 3 que la recorre y la transforma en un mapa de bordes; es un ejemplo ilustrativo (filtro de Sobel), no un filtro extraído de la red. La red base aplica miles de filtros aprendidos de este tipo. Arquitectura, animación basada en la figura 2 del artículo y ajustada a la implementación usada: ResNet-50 con tres niveles de pirámide (P3 a P5); el artículo describe cinco (P2 a P6). Cada parte se explica por su función. Las anclas son cajas de referencia de tamaño fijo colocadas en cada posición de cada nivel. La rama de malla 3D solo existe en el artículo durante el entrenamiento: reconstruye la forma de la cara, la proyecta en 2D y la compara píxel a píxel con la foto; la implementación usada no la incluye. Según el artículo, con el mismo reconocedor, sustituir MTCNN por RetinaFace sube la precisión en CFP-FP de 98,37 % a 99,49 % y la TAR en IJB-C con FAR 10⁻⁶ de 88,29 % a 89,59 %.',
      'RetinaFace · 0:00–1:10', crumb='RetinaFace', scene='rf')




ALN = r"\( \mathbf{x}' = s\,R(\theta)\,\mathbf{x} + \mathbf{t} \)"
steps = [('Rotación', '−26,0°', 'Endereza la cara: los ojos quedan en horizontal. En el ejemplo, la foto se ha girado 20° para que se vea mejor'),
         ('Escalado', '× 0,193', 'Iguala el tamaño: la distancia entre los ojos pasa a ser la de la plantilla'),
         ('Traslación', '→ (56, 72)', 'Centra la cara: el centro de los puntos va a su posición en la plantilla')]
sr = ''.join(f'<div class="stepr" style="margin-top:{0 if i == 0 else 26}px"><p class="h30">{t} <span class="green" style="font-family:var(--body);font-size:26px;font-weight:700;margin-left:10px">{v}</span></p><p class="p22" style="margin-top:4px">{b}</p></div>' for i, (t, v, b) in enumerate(steps))
slide(head('Alineación de la cara', 'TransFace-B se entrenó con caras alineadas así: ojos, nariz y boca <b>siempre en la misma zona</b> de la imagen. En producción hay que <b>alinear igual</b> para que cada parche muestre la misma parte de la cara.') + f"""
<canvas class="abs a fade" style="--i:2;left:96px;top:250px" id="cvAlign" width="780" height="580" aria-label="La foto de Maeb se rota, se escala y se traslada hasta que sus cinco puntos coinciden con la plantilla de 112 por 112 píxeles"></canvas>
<div class="abs a" style="--i:3;left:930px;top:262px;width:574px">{sr}
  <p class="p26" style="margin-top:44px">{ALN}</p>
  <p class="p22" style="margin-top:8px">Cuatro parámetros ajustados por mínimos cuadrados con los cinco puntos</p>
</div>
""", 'Por qué se alinea. Las caras de entrenamiento de TransFace (Glint360K) están alineadas a 112 × 112 px con esta misma plantilla de cinco puntos, así que los ojos, la nariz y la boca aparecían siempre en la misma zona. En producción hay que aplicar exactamente la misma transformación: si la cara llegara girada, más grande o desplazada, el modelo recibiría algo distinto de lo que vio al entrenar. En un ViT importa especialmente porque cada parche lleva un embedding de posición aprendido: el mismo parche espera ver siempre la misma parte de la cara. Cómo se hace: el sistema ajusta por mínimos cuadrados una transformación de semejanza (cuatro parámetros: escala, ángulo y dos de traslación) que lleva los cinco puntos de RetinaFace a las posiciones de referencia de ArcFace, y recorta la imagen de 112 × 112 px. Para que la rotación se vea mejor, la animación parte de la foto de Maeb girada 20°, y así la rotación necesaria es de −26,0°; con la foto original es de solo −6,0°. La escala, 0,193, y el destino del centro de los puntos, (56, 72) en la plantilla, son los mismos. Los círculos marcan la zona de destino de cada punto y todos los puntos caen dentro; no caen exactamente en el centro porque cuatro parámetros no pueden ajustar diez coordenadas (el mayor desvío es el de la nariz, de unos 7 px en la imagen de 112 × 112). La semejanza no deforma la cara: conserva los ángulos y las proporciones.',
      'Alineación · 1:10–1:50', crumb='Alineación', scene='align')

# ================================================================== 6 TransFace
caps = [('Parches y codificador', '144 parches de 9 × 9 px; la autoatención relaciona cada parche con todos los demás'),
        ('<i>Template</i>', '512 valores: es lo único que el sistema guarda y compara'),
        ('Clasificación', 'Solo durante el entrenamiento: decide entre 360 000 personas y después se descarta')]
cc = ''.join(f'<div class="a" style="--i:{i+3}"><p class="h30">{t}</p><p class="p22" style="margin-top:6px">{b}</p></div>' for i, (t, b) in enumerate(caps))
slide(head('Arquitectura de TransFace', 'TransFace-B es un <i>vision transformer</i> (ViT) entrenado con Glint360K. Recibe la cara alineada, la <b>divide en parches</b> y la resume en un <b><i>template</i> de 512 valores</b>.') + f'''
<div class="a fade" style="--i:2">{tf_diagram().replace('style="left:96px;top:180px"', 'style="left:96px;top:236px"')}</div>
<div class="abs" style="left:96px;top:640px;width:1408px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:40px">{cc}</div>
''', 'Arquitectura, animación basada en la figura 3 del artículo. Los parches se aplanan y una capa lineal los convierte en tokens, a los que se suma su posición. El codificador relaciona todos los tokens entre sí. El módulo SE (Squeeze-and-Excitation) resume cada token en un número y, con dos capas totalmente conectadas y una sigmoide, calcula 144 pesos entre 0 y 1. Cada token se multiplica por su peso y la cabeza final calcula los 512 valores con los tokens ya ponderados: esto ocurre también en el sistema, en cada consulta. Los pesos se calculan para cada imagen, así que cada cara tiene su propio mapa de importancia. Al entrenar, DPAP usa además esos pesos para elegir los siete parches dominantes. Por sí solo, el módulo SE mejora poco el resultado (IJB-C con FAR 10⁻⁶: de 86,14 % a 86,26 % en ViT-S). La clasificación entre las personas de Glint360K solo existe al entrenar: obliga a la red a aprender rasgos de identidad y luego se descarta. El módulo SE se explica en la diapositiva siguiente.',
      'TransFace · 0:00–0:20', crumb='TransFace-B', scene='dia')


KAPPA = json.load(open(D + 'kappa_maeb.json'))
def se_diagram():
    km = max(KAPPA); top = sorted(range(144), key=lambda i: -KAPPA[i])[:4]
    o = ['<svg class="dia" id="seDia" style="left:96px;top:262px" width="1408" height="560" viewBox="0 0 1408 560" aria-label="Los pesos del módulo SE se usan para ponderar cada parche antes de generar el template y, al entrenar, para elegir los parches que altera DPAP">', DEFS]
    grid = ''.join(f'<line x1="{i*260/12:.1f}" y1="150" x2="{i*260/12:.1f}" y2="410" stroke="#fff" stroke-opacity=".7"/><line x1="0" y1="{150+i*260/12:.1f}" x2="260" y2="{150+i*260/12:.1f}" stroke="#fff" stroke-opacity=".7"/>' for i in range(1, 12))
    o.append(f'<g data-s="1"><image href="img/alineada_maeb.png" x="0" y="150" width="260" height="260"/>{grid}<text class="t" x="0" y="446">Cara alineada</text><text class="ts" x="0" y="472">144 parches</text></g>')
    o.append('<path data-s="2" class="arw" d="M270 280 L316 280"/>')
    o.append('<g data-s="2"><rect x="324" y="226" width="190" height="108" rx="3" fill="#123624"/><text x="346" y="276" style="fill:#fff;font-size:24px;font-weight:700">Módulo SE</text><text x="346" y="306" style="fill:#E0B9B4;font-size:18px">un peso por parche</text></g>')
    o.append('<path data-s="2" class="arw" d="M520 280 L560 280"/>')
    bw = 250 / 144
    bars = ''.join(f'<rect x="{572+i*bw:.2f}" y="{360-KAPPA[i]/km*170:.1f}" width="{bw*.8:.2f}" height="{KAPPA[i]/km*170:.1f}" fill="{"#123624" if i in top else "#C49089"}"/>' for i in range(144))
    o.append(f'<g data-s="2"><text class="t" x="572" y="170">144 pesos entre 0 y 1</text>{bars}<line x1="572" y1="361" x2="822" y2="361" stroke="#8A9087" stroke-width="2"/><text class="ts" x="572" y="392">distintos en cada foto</text></g>')
    o.append('<path data-s="3" class="arw" d="M834 270 C 880 270, 880 130, 924 130"/>')
    o.append('<g data-s="3"><text class="t" x="940" y="24" style="fill:#123624">1. En cada consulta: ponderar</text><image href="img/se_ponderada.png" x="940" y="44" width="170" height="170"/><text class="ts" x="940" y="240">cada parche × su peso</text></g>')
    o.append('<path data-s="3" class="arw" d="M1120 130 L1164 130"/>')
    vb = ''.join(f'<rect x="{1188+i*9}" y="{130-(((i*37)%17)+4)*2.2:.0f}" width="6" height="{(((i*37)%17)+4)*2.2:.0f}" fill="#E0B9B4"/>' for i in range(22))
    o.append(f'<g data-s="3"><rect x="1172" y="60" width="236" height="150" rx="3" fill="#123624"/>{vb}<text x="1188" y="166" style="fill:#fff;font-size:21px;font-weight:700"><tspan font-style="italic">Template</tspan>: 512 valores</text><text x="1188" y="192" style="fill:#E0B9B4;font-size:16px">de los parches ponderados</text></g>')
    o.append('<path data-s="4" class="arw r" d="M834 290 C 880 290, 880 420, 924 420"/>')
    o.append('<g data-s="4"><text class="t" x="940" y="314" style="fill:#8E5A53">2. Solo al entrenar: DPAP</text><image href="img/aug_dpap.png" x="940" y="334" width="170" height="170"/><text class="ts" x="940" y="530">se alteran los parches de más peso</text></g>')
    o.append('<path data-s="4" class="arw r" d="M1120 420 L1164 420"/>')
    o.append('<g data-s="4"><rect x="1172" y="350" width="236" height="140" rx="3" fill="#fff" stroke="#8E5A53" stroke-dasharray="7 5" stroke-width="2.5"/><text x="1188" y="404" style="fill:#8E5A53;font-size:21px;font-weight:700">Aumento de datos</text><text x="1188" y="432" style="fill:#8E5A53;font-size:16px">nueva foto de la misma</text><text x="1188" y="454" style="fill:#8E5A53;font-size:16px">persona para entrenar</text></g>')
    o.append('</svg>')
    return ''.join(o)

slide(head('Módulo SE: el peso de cada parche', 'El módulo SE calcula <b>un peso entre 0 y 1 por parche</b>. Sirve para <b>ponderar cada parche antes de generar el <i>template</i></b> y, al entrenar, para <b>elegir qué parches altera DPAP</b>.') + f"""
<div class="a fade" style="--i:2">{se_diagram()}</div>
""", 'Módulo SE con los pesos reales de la foto de Maeb, calculados con el modelo del sistema. Cada token se resume en un número; dos capas totalmente conectadas, una ReLU y una sigmoide dan 144 pesos entre 0 y 1. Primer uso, en cada consulta: antes de generar el template, cada parche se multiplica por su peso, y la cabeza final calcula los 512 valores a partir de los parches ya ponderados (en la cara, los parches con menos peso se aclaran). Segundo uso, solo al entrenar TransFace: DPAP toma los parches de más peso y altera su textura para crear una nueva foto de la misma persona; la imagen es la versión de la foto de Maeb con los siete parches dominantes alterados. Los cuatro pesos más altos son 0,96, 0,82, 0,71 y 0,62 y la mediana es 0,15. En esta foto, los parches de más peso caen en el borde y el fondo, no en los ojos: el peso refleja lo que la red aprendió a usar. Por sí solo el módulo SE mejora poco (IJB-C con FAR 10⁻⁶: de 86,14 % a 86,26 % en ViT-S).',
      'TransFace · 0:20–0:40', crumb='TransFace-B', scene='dia')

ARCF = r'\[ \mathcal{L} = -\log \frac{e^{\,s\cos(\theta_{y}+m)}}{e^{\,s\cos(\theta_{y}+m)} + \sum_{j\neq y} e^{\,s\cos\theta_{j}}} \]'
slide(head('Entrenamiento con margen angular (ArcFace)') + f'''
<div class="mstate abs a" style="--i:2;left:96px;top:170px"><span class="off">Sin margen</span><span class="mg">Con margen en la clase correcta</span></div>
<canvas class="scene a fade" style="--i:2;left:96px;top:226px" id="cvSph" width="600" height="600" aria-label="Hiperesfera con cuatro identidades: sin margen las fotos de cada persona están dispersas; con margen en la clase correcta se agrupan y se separan de las demás"></canvas>
<div class="abs" style="left:760px;top:200px;width:744px">
  <div class="eq a" style="--i:3;text-align:left;font-size:29px">{ARCF}</div>
  <div class="a" style="--i:4;margin-top:16px">{li('m', 'Margen de 0,5 rad (≈ 29°), solo en la clase correcta \\(\\theta_y\\) y solo al entrenar')}{li('·', 'Las demás clases \\(\\theta_j\\) no llevan margen')}</div>
  <div class="a" style="--i:5;margin-top:24px"><p class="h30">Objetivos</p><div style="margin-top:10px">{li('•', 'Fotos de una misma persona más juntas: menor distancia intraclase')}{li('•', 'Fotos de personas distintas más separadas: mayor separación interclase')}</div></div>
  <p class="p22 a" style="--i:6;margin-top:16px">Cada color es una persona y cada punto, una foto</p>
</div>
''', 'Durante el entrenamiento, la red clasifica cada foto entre las 360 000 personas de Glint360K; después se descarta la clasificación y se conserva el vector de 512 valores. ArcFace normaliza el vector y los pesos de cada clase, de modo que la puntuación depende solo del ángulo. Durante el entrenamiento, el margen m = 0,5 rad se suma solo al ángulo con la clase correcta (θ_y): la foto cuenta como si estuviera 0,5 rad más lejos de su persona, y para acertar la red tiene que acercarla mucho más. Los ángulos con las demás clases (θ_j) no llevan margen. El resultado es menor distancia intraclase y mayor separación interclase. En la animación, la etiqueta de arriba indica si se aplica el margen; la foto marcada muestra su ángulo con su clase (verde, con la extensión discontinua del margen cuando se aplica) y con otra clase (rosa, siempre sin margen). Sin margen las fotos de cada persona se dispersan; con margen se compactan. La escala s = 64 amplifica las diferencias entre aciertos y errores. En producción no hay margen ni clasificación: solo se compara el coseno entre templates.',
      'TransFace · 0:40–1:00', crumb='TransFace-B', scene='sphere')

EH = r'\[ \eta = 1 + e^{-\gamma \sum_{i} E_i} \]'
top_e = ['7,70', '7,65', '7,83', '7,81', '7,59', '7,71']; bot_e = ['5,82', '5,73', '5,91', '6,33', '6,20', '6,43']
def frow(pref, vals, kind):
    return ''.join(f'<div class="col l" style="width:150px"><img class="face" src="img/f4_{pref}{i}.png" style="width:150px;height:118px;object-fit:cover" alt=""><div style="width:150px">{meter(float(v.replace(",", "."))/8, kind).replace('<u></u>', '')}</div><p class="p22" style="margin-top:4px"><b>{v}</b></p></div>' for i, v in enumerate(vals))
slide(head('EHSM: más peso a las fotos difíciles', 'Sin EHSM, el entrenamiento se centraba en las imágenes con <b>mucha información (alta entropía)</b>, que son la mayoría, y las imágenes con <b>poca información (baja entropía)</b>, que son minoría, <b>apenas influían</b>. EHSM <b>multiplica la pérdida</b> de cada imagen por un peso que crece cuando la entropía es baja, <b>hasta el doble</b>. Así las <b>fotos difíciles pesan más</b> y la red aprende a reconocerlas.') + f"""
<div class="dia a fade" style="--i:2">
  <div class="abs" data-s="1" style="left:96px;top:318px;width:1408px;display:flex;gap:28px;align-items:flex-start"><div style="width:240px"><p class="h30">Fotos nítidas</p><p class="p22">mucha información</p></div><div style="display:flex;gap:14px">{frow('0', top_e, '')}</div></div>
  <div class="abs" data-s="2" style="left:96px;top:520px;width:1408px;display:flex;gap:28px;align-items:flex-start"><div style="width:240px"><p class="h30 rose">Fotos difíciles</p><p class="p22">borrosas, oscuras o de perfil: poca información</p></div><div style="display:flex;gap:14px">{frow('1', bot_e, 'warn')}</div></div>
  <div class="eq abs" data-s="3" style="left:96px;top:722px;width:440px;text-align:left">{EH}</div>
  <p class="p26 abs" data-s="3" style="left:560px;top:738px;width:944px">Peso η de la pérdida: entre 1 y 2 según la entropía <i>E</i> de los tokens</p>
</div>
""", 'EHSM (Entropy-guided Hard Sample Mining). Animación con las caras y los valores de entropía de la figura 4 del artículo: cada columna es una persona, arriba en una foto nítida (≈ 7,7) y abajo en una foto borrosa, oscura o de perfil (≈ 6). EHSM suma la entropía de los tokens y la convierte en un peso η = 1 + e^(−γ ΣE): una foto con poca información puede pesar hasta el doble en la pérdida. Al minimizar la pérdida, la red también aprende a repartir la información entre todos los parches. Solo actúa durante el entrenamiento. En el artículo, SE + DPAP + EHSM suben la TAR en IJB-C con FAR 10⁻⁶ de 86,14 % a 86,75 % en ViT-S.',
      'TransFace · 1:00–1:20', crumb='TransFace-B', scene='dia')


augs = [('original', 'Original', AUG['aug_original'], ''), ('mixup', 'Mixup', AUG['aug_mixup'], 'bad'), ('cutmix', 'CutMix', AUG['aug_cutmix'], 'bad'),
        ('erasing', 'Erasing', AUG['aug_erasing'], 'bad'), ('dpap', 'DPAP', AUG['aug_dpap'], '')]
DESC = {'original': 'Foto sin alterar', 'mixup': 'Mezclada con la cara de Falete', 'cutmix': 'Con los ojos de Falete pegados', 'erasing': 'Con una zona tapada por ruido', 'dpap': 'Textura alterada en 7 parches'}
ac = ''.join(f'<div class="col l" data-s="{i+1}" style="width:256px"><img class="face" src="img/aug_{k}.png" style="width:256px;height:256px" alt="Cara de Maeb, {t}"><p class="h30" style="margin-top:14px">{t}</p><p class="p22" style="margin-top:2px;min-height:58px">{DESC[k]}</p><div style="width:256px">{meter(v, c)}</div><p class="meter-v {"rose" if c else "green"}">{fmt(v)}</p><p class="p22" style="margin-top:6px">similitud con la original</p></div>' for i, (k, t, v, c) in enumerate(augs))
slide(head('Aumento de datos y conservación de la identidad', 'Los aumentos habituales mezclan o borran zonas de la cara, y la foto <b>deja de parecerse a la persona</b>. DPAP <b>solo altera la textura</b> de los parches dominantes.') + f'''
<div class="dia abs a fade" style="--i:2;left:96px;top:296px;width:1408px;display:flex;justify-content:space-between">{ac}</div>
''', 'El problema que motiva TransFace. Experimento propio con la foto de inscripción de Maeb que reproduce la figura 1 del artículo; cada número es la similitud coseno, calculada con TransFace-B, entre la versión alterada y la foto original. Mixup mezcla dos caras y la similitud con la original cae a 0,226; CutMix pega los ojos de otra persona (0,381); Erasing tapa una zona con ruido (0,572). Con estos aumentos, la red aprende con fotos que ya no son de la persona indicada. DPAP altera la textura de los siete parches que más pesan y la similitud se mantiene en 0,995.',
      'TransFace · 1:20–1:40', crumb='TransFace-B', scene='dia')

def dpap_diagram():
    DOM = [(9, 11), (6, 7), (9, 0), (7, 1), (2, 11), (1, 9), (1, 7)]
    o = ['<svg class="dia" id="dpDia" style="left:96px;top:282px" width="1408" height="540" viewBox="0 0 1408 540" aria-label="DPAP sobre un parche dominante de la cara de Maeb: se separa en amplitud y fase, se mezcla la amplitud con la de otra cara, se conserva la fase y se obtiene un parche alterado">', DEFS]
    box = ''.join(f'<rect x="{c*20}" y="{110+r*20}" width="20" height="20" fill="none" stroke="{"#8E5A53" if (r, c) == (6, 7) else "#123624"}" stroke-width="{4 if (r, c) == (6, 7) else 2.5}"/>' for r, c in DOM)
    o.append(f'<g data-s="1"><image href="img/alineada_maeb.png" x="0" y="110" width="240" height="240"/>{box}<text class="t" x="0" y="388">7 parches dominantes</text><text class="ts" x="0" y="414">elegidos por el módulo SE</text></g>')
    o.append('<path data-s="2" class="arw r" d="M162 240 L292 240"/>')
    o.append('<g data-s="2"><image href="img/dp_parche.png" x="300" y="170" width="140" height="140"/><text class="t" x="300" y="342">Parche</text></g>')
    o.append('<path data-s="3" class="arw" d="M446 210 C 470 210, 470 110, 494 110"/><path data-s="3" class="arw" d="M446 270 C 470 270, 470 400, 494 400"/>')
    o.append('<g data-s="3"><image href="img/dp_amp.png" x="500" y="50" width="120" height="120"/><text class="t" x="500" y="32">Amplitud</text><text class="ts" x="500" y="196">contraste y textura</text></g>')
    o.append('<g data-s="3"><image href="img/dp_fase.png" x="500" y="340" width="120" height="120"/><text class="t" x="500" y="322">Fase</text><text class="ts" x="500" y="486">forma y bordes</text></g>')
    o.append('<g data-s="4"><text x="640" y="122" style="font-size:40px;font-weight:700;fill:#8E5A53">+</text><image href="img/dp_amp_otra.png" x="680" y="50" width="120" height="120"/><text class="ts" x="680" y="196">de otra cara</text></g>')
    o.append('<path data-s="4" class="arw r" d="M808 110 L852 110"/>')
    o.append('<g data-s="4"><image href="img/dp_amp_mezcla.png" x="860" y="50" width="120" height="120"/><text class="t" x="860" y="32" style="fill:#8E5A53">Mezcla</text><text class="ts" x="860" y="196">80 % y 20 %</text></g>')
    o.append('<path data-s="5" class="arw" d="M628 400 L852 400"/>')
    o.append('<g data-s="5"><image href="img/dp_fase.png" x="860" y="340" width="120" height="120"/><text class="t" x="860" y="322" style="fill:#123624">Misma fase</text></g>')
    o.append('<path data-s="5" class="arw" d="M986 110 C 1012 110, 1012 210, 1034 214"/><path data-s="5" class="arw" d="M986 400 C 1012 400, 1012 290, 1034 280"/>')
    o.append('<g data-s="5"><image href="img/dp_parche_nuevo.png" x="1040" y="170" width="140" height="140"/><text class="t" x="1040" y="342">Parche alterado</text></g>')
    o.append('<path data-s="6" class="arw" d="M1186 240 L1214 240"/>')
    o.append('<g data-s="6"><image href="img/aug_dpap.png" x="1220" y="146" width="188" height="188"/><text x="1220" y="392" style="font-size:40px;font-weight:700;fill:#123624;font-family:var(--display)">0,995</text><text class="ts" x="1220" y="420">similitud con</text><text class="ts" x="1220" y="442">la original</text></g>')
    o.append('</svg>')
    return ''.join(o)

slide(head('DPAP: amplitud y fase', 'DPAP trata cada parche dominante, elegido por el módulo SE, como una suma de ondas. <b>Conserva la fase</b>, que fija la forma y la posición de los bordes, y <b>mezcla la amplitud</b>, que aporta el contraste y la textura, con la de otra cara. <b>La identidad se mantiene</b>, pero la red deja de depender solo de esos parches.') + f"""
<div class="a fade" style="--i:2">{dpap_diagram()}</div>
""", 'DPAP paso a paso sobre un parche real de la cara de Maeb (fila 6, columna 7), uno de los siete dominantes según el módulo SE. La transformada de Fourier separa el parche en amplitud (cuánto hay de cada onda: contraste y textura) y fase (dónde está cada onda: forma y bordes). La amplitud se mezcla con la del mismo parche de otra cara, en este ejemplo un 80 % propia y un 20 % de la de Falete, y la fase se conserva. Al invertir la transformada sale un parche con la misma forma y otro tono y textura. Aplicado a los siete parches dominantes, la cara sigue siendo de Maeb: similitud de 0,995 con la original. En el entrenamiento el porcentaje y la cara de la mezcla cambian en cada iteración, así que el modelo no puede depender solo de esos parches. Las imágenes de amplitud y fase están calculadas sobre ese parche; el gris de la amplitud está en escala logarítmica.',
      'TransFace · 1:40–2:00', crumb='TransFace-B', scene='dia')




# ================================================================== evaluación

slide(head('Diseño de la evaluación', 'La evaluación combina tres conjuntos de imágenes: <b>variaciones sintéticas</b> para fijar el umbral, <b>fotografías reales de control</b> y <b>casos de estrés</b> pensados para encontrar los límites del sistema.') + f"""
<div class="abs" style="left:96px;top:270px;width:1408px;display:grid;grid-template-columns:1fr 1fr 1.2fr;gap:56px">
  <div class="a" style="--i:2"><p class="bignum green cnt">600</p><p class="h30" style="margin-top:8px">Calibración sintética</p>
    <p class="p26" style="margin-top:10px">12 variaciones de cada foto de inscripción y 30 625 pares impostores. En 200 particiones, la mitad de evaluación obtuvo un 100 % de acierto en la primera posición</p></div>
  <div class="a" style="--i:3"><p class="bignum green cnt">50</p><p class="h30" style="margin-top:8px">Controles reales</p>
    <p class="p26" style="margin-top:10px">Una foto de cada persona inscrita, distinta de la de inscripción. Se documentan la fuente, el hash y el recorte de cada una</p></div>
  <div class="a" style="--i:4"><p class="bignum green cnt">41</p><p class="h30" style="margin-top:8px">Casos de estrés</p>
    <p class="p26" style="margin-top:10px"><b>10</b> cambios en la persona: edad, gafas, disfraz, prótesis, transición<br><b>11</b> condiciones de captura: calidad, cámara, pose, giro de 90°, varias caras<br><b>16</b> personas no inscritas<br><b>4</b> suplantaciones: gemelos, IA y modelo 3D</p></div>
</div>
<p class="p22 abs a" style="--i:5;left:96px;top:790px;width:1408px">El informe registra las versiones, los umbrales y el SHA-256 del código y de los pesos; <code>make evaluate-images</code> reproduce la evaluación.</p>
""", 'Diseño de la evaluación. La calibración usa variaciones sintéticas de cada foto de inscripción y sirve para fijar el umbral. Los 50 controles son fotos reales de las personas inscritas, tomadas de capturas distintas. Los 41 casos de estrés buscan los límites: cambios en la persona, condiciones de captura difíciles, personas no inscritas y suplantaciones. Un control se excluyó porque la foto inscrita como Jorge Javier Vázquez parece mostrar a Kiko Matamoros.',
      'Evaluación · 0:00–0:30', crumb='Evaluación', scene='design')

XW, XL = 1408, 96
CALM = '[0.673, 0.067, 0.042, -0.024, 0.073, 0.021, 0.04, -0.002, 0.039, -0.06, -0.052, 0.081, 0.101, 0.03, 0.027, 0.018, 0.033, 0.087, -0.002, -0.069, -0.023, 0.006, 0.047, -0.01, 0.069, 0.079, -0.011, 0.059, 0.042, 0.018, 0.135, 0.029, 0.013, 0.029, -0.008, -0.036, 0.008, 0.038, 0.019, 0.041, 0.049, 0.09, 0.039, -0.004, 0.093, 0.089, -0.03, -0.039, 0.053, 0.021, 0.073, 0.807, 0.052, -0.01, 0.026, -0.033, -0.07, 0.115, 0.002, 0.028, 0.002, -0.074, 0.071, 0.039, 0.071, -0.022, 0.046, 0.027, -0.01, 0.106, -0.007, 0.079, 0.052, -0.027, -0.046, -0.084, 0.061, -0.065, 0.057, -0.031, -0.008, 0.076, -0.049, 0.018, 0.027, 0.085, -0.006, 0.035, -0.063, 0.038, 0.088, 0.109, 0.075, -0.026, 0.031, -0.015, 0.093, 0.046, 0.048, 0.055, 0.076, 0.079, 0.593, 0.079, 0.026, 0.16, 0.073, 0.006, 0.101, 0.045, -0.051, 0.057, -0.036, 0.03, 0.074, 0.119, 0.028, 0.057, 0.001, -0.112, 0.004, 0.041, 0.055, -0.004, -0.032, 0.08, 0.139, 0.171, 0.057, 0.051, -0.01, -0.046, 0.014, 0.037, -0.03, 0.057, 0.04, 0.109, -0.039, 0.066, 0.012, 0.114, 0.028, 0.003, 0.084, 0.1, 0.114, -0.007, 0.044, 0.112, -0.027, -0.003, 0.09, 0.728, -0.024, 0.097, 0.089, -0.039, 0.061, 0.014, 0.059, -0.028, 0.047, 0.049, -0.084, 0.084, 0.055, 0.07, 0.027, 0.091, 0.067, 0.062, 0.054, 0.003, 0.022, 0.111, 0.079, 0.158, -0.004, 0.022, 0.135, -0.017, 0.102, 0.171, 0.015, 0.049, -0.072, 0.01, 0.074, 0.054, 0.08, 0.066, -0.022, 0.072, 0.06, 0.067, 0.006, -0.0, -0.029, 0.004, 0.114, 0.045, 0.02, -0.039, 0.83, 0.054, -0.024, 0.067, -0.031, 0.036, 0.076, 0.06, 0.034, 0.042, 0.058, 0.106, 0.059, -0.041, 0.072, -0.062, -0.026, 0.108, 0.066, 0.142, 0.061, 0.086, 0.006, -0.011, -0.041, 0.085, 0.015, -0.012, 0.069, -0.044, -0.032, 0.103, 0.002, 0.062, 0.127, 0.016, 0.035, 0.039, 0.095, -0.024, 0.04, 0.154, 0.021, 0.115, 0.001, -0.04, 0.033, -0.065, 0.119, 0.058, 0.003, 0.779, 0.122, 0.015, 0.086, 0.021, 0.027, -0.055, 0.057, -0.021, 0.041, -0.01, -0.002, -0.003, 0.019, -0.005, 0.096, 0.031, 0.076, 0.116, 0.008, 0.048, 0.053, 0.069, 0.046, 0.013, 0.037, -0.014, 0.063, 0.03, 0.016, -0.052, -0.016, 0.155, -0.011, 0.009, 0.004, 0.111, 0.078, -0.009, 0.058, 0.104, 0.067, 0.042, 0.018, 0.027, 0.057, -0.058, 0.074, 0.094, -0.003, 0.091, 0.747, 0.007, 0.131, 0.056, 0.073, 0.065, 0.039, 0.028, -0.028, 0.052, 0.045, 0.078, -0.017, 0.09, 0.009, 0.142, 0.066, 0.039, 0.139, 0.144, 0.016, -0.016, 0.1, 0.054, 0.024, 0.006, 0.126, 0.061, -0.008, -0.026, 0.074, 0.003, -0.037, -0.006, 0.039, -0.035, -0.003, 0.085, 0.029, 0.095, 0.207, -0.117, 0.031, -0.031, 0.007, 0.106, 0.02, 0.001, 0.074, 0.045, 0.031, 0.666, 0.058, 0.011, -0.002, 0.036, 0.02, 0.044, 0.146, 0.058, -0.048, 0.033, 0.047, 0.181, 0.031, 0.016, 0.035, 0.105, 0.051, 0.038, 0.14, 0.064, -0.014, 0.065, 0.057, 0.055, 0.031, -0.041, 0.114, -0.041, -0.023, -0.011, 0.076, -0.009, 0.132, -0.042, 0.071, -0.03, 0.16, -0.069, 0.025, 0.073, -0.002, -0.085, 0.039, 0.016, 0.13, 0.072, -0.024, 0.085, 0.152, 0.055, 0.684, 0.018, 0.078, -0.086, -0.041, 0.036, 0.027, -0.004, -0.02, 0.006, -0.002, -0.03, 0.102, 0.025, 0.092, 0.051, 0.009, 0.04, 0.058, 0.165, -0.022, -0.035, -0.054, -0.074, 0.038, 0.125, 0.046, -0.054, -0.033, 0.004, 0.057, 0.007, 0.015, -0.066, 0.029, 0.014, 0.104, 0.012, 0.027, 0.102, 0.019, 0.023, 0.019, -0.024, 0.043, 0.03, 0.063, 0.023, 0.025, 0.033, 0.02, 0.749, 0.016, 0.043, -0.009, 0.099, -0.026, 0.112, -0.031, 0.081, 0.074, 0.047, 0.019, 0.024, 0.072, -0.0, 0.046, 0.002, 0.066, -0.045, 0.202, 0.068, -0.014, 0.026, -0.006, 0.079, 0.01, 0.122, 0.067, 0.007, -0.019, 0.05, -0.005, -0.001, -0.017, -0.021, 0.066, 0.029, -0.019, -0.009, 0.026, 0.038, -0.058, 0.007, -0.035, 0.041, 0.077, 0.04, 0.081, -0.002, 0.086, 0.038, 0.739, -0.053, 0.019, -0.029, 0.047, 0.093, 0.095, 0.011, 0.004, 0.025, 0.062, 0.191, 0.049, 0.069, 0.068, 0.03, 0.005, 0.034, 0.136, 0.01, -0.04, -0.041, 0.124, 0.047, -0.022, -0.028, 0.038, -0.028, 0.084, 0.025, 0.02, 0.122, 0.155, 0.041, 0.019, 0.028, 0.056, -0.004, 0.031, -0.045, 0.119, -0.051, 0.102, 0.029, 0.06, -0.016, 0.051, 0.038, -0.025, 0.029, -0.076, 0.823, 0.025, 0.002, 0.061, 0.021, -0.025, 0.065, -0.07, 0.078, -0.001, 0.124, 0.067, 0.111, 0.045, -0.009, -0.015, 0.073, 0.058, 0.1, -0.013, -0.091, -0.092, 0.106, -0.029, 0.063, 0.141, -0.003, 0.137, -0.021, 0.062, 0.03, 0.004, -0.066, 0.008, 0.091, -0.037, 0.012, 0.047, 0.037, 0.099, 0.081, -0.078, -0.01, 0.024, 0.09, -0.001, 0.027, -0.007, -0.006, 0.01, -0.009, 0.843, 0.013, -0.033, 0.03, 0.065, 0.032, 0.062, 0.022, 0.025, -0.0, 0.105, 0.007, -0.005, 0.066, 0.013, 0.06, 0.045, 0.084, 0.164, 0.02, 0.029, 0.012, 0.163, 0.03, 0.132, 0.067, 0.044, 0.056, 0.034, 0.036, 0.04, 0.041, 0.087, 0.011, 0.036, 0.027, 0.033, 0.056, 0.063, 0.075, 0.057, 0.038, 0.026, -0.007, 0.052, 0.046, 0.031, 0.07, 0.005, -0.0, -0.006, 0.783, -0.027, 0.137, 0.009, 0.018, 0.086, 0.008, 0.123, 0.037, 0.042, -0.014, -0.011, 0.082, 0.108, 0.055, -0.066, 0.037, -0.024, -0.007, 0.1, -0.011, 0.105, 0.04, 0.014, 0.025, -0.088, 0.06, 0.043, 0.14, -0.065, 0.048, 0.042, 0.026, 0.109, -0.01, 0.124, 0.091, 0.049, 0.077, 0.103, -0.082, 0.028, 0.099, -0.064, 0.214, 0.038, -0.078, 0.021, 0.074, -0.006, -0.023, 0.739, 0.017, 0.08, -0.097, -0.018, 0.029, -0.037, 0.035, 0.026, 0.077, -0.058, 0.02, 0.031, 0.041, 0.024, 0.09, -0.049, 0.066, 0.069, 0.076, 0.021, -0.067, -0.024, 0.09, 0.119, -0.006, -0.034, -0.042, -0.022, -0.049, 0.117, 0.024, 0.077, 0.062, -0.071, -0.097, 0.047, -0.019, 0.091, 0.075, 0.092, 0.011, 0.043, 0.034, -0.037, 0.083, 0.122, 0.007, 0.045, 0.129, 0.041, 0.788, 0.077, 0.015, 0.081, 0.06, 0.001, 0.042, 0.024, 0.031, 0.001, 0.142, 0.119, 0.057, -0.027, 0.023, -0.021, 0.112, 0.034, -0.028, -0.006, 0.023, -0.064, -0.035, -0.012, 0.019, 0.049, 0.082, 0.087, 0.061, 0.031, -0.034, 0.017, -0.014, 0.069, 0.08, 0.053, 0.056, 0.048, 0.046, 0.055, -0.01, 0.04, -0.026, 0.046, -0.043, 0.107, -0.04, 0.068, 0.001, 0.074, 0.069, 0.703, 0.039, 0.08, -0.028, 0.041, 0.041, 0.018, 0.024, 0.079, 0.015, 0.047, 0.07, 0.154, 0.058, 0.06, 0.065, 0.077, 0.039, 0.111, -0.023, 0.108, 0.041, -0.083, 0.041, 0.021, -0.002, 0.009, 0.033, 0.109, -0.025, 0.082, 0.023, 0.109, 0.022, 0.1, -0.03, 0.04, 0.058, -0.064, 0.014, 0.06, 0.052, 0.017, 0.044, -0.008, 0.014, 0.055, 0.041, -0.089, 0.004, 0.04, 0.852, 0.034, 0.047, 0.16, -0.03, 0.087, 0.027, 0.098, 0.12, -0.053, -0.007, 0.113, 0.055, 0.083, 0.049, -0.027, 0.06, 0.008, 0.055, 0.035, 0.046, 0.1, 0.025, -0.056, 0.147, -0.013, 0.043, 0.07, -0.001, -0.033, -0.048, 0.073, 0.069, 0.027, -0.029, 0.021, 0.027, 0.039, -0.01, -0.028, 0.048, -0.034, 0.042, -0.019, -0.041, 0.055, 0.082, -0.016, 0.106, 0.105, 0.002, 0.736, -0.02, 0.016, 0.002, 0.01, 0.025, 0.108, -0.028, 0.046, 0.045, -0.02, 0.029, 0.081, 0.08, 0.039, -0.051, -0.072, 0.009, 0.036, -0.005, 0.045, -0.01, 0.066, 0.01, 0.04, 0.153, 0.019, 0.021, 0.061, -0.006, 0.073, 0.016, -0.046, 0.158, -0.065, 0.096, -0.069, -0.019, 0.093, 0.165, 0.007, 0.07, -0.004, 0.074, 0.037, 0.022, 0.054, 0.068, 0.02, 0.045, -0.006, 0.714, 0.099, 0.034, -0.023, 0.002, -0.047, 0.006, -0.025, 0.009, 0.048, 0.02, 0.131, 0.102, 0.085, -0.049, 0.017, 0.032, 0.074, -0.008, 0.019, 0.103, 0.076, 0.05, 0.037, 0.022, 0.097, 0.062, 0.112, 0.01, 0.079, 0.011, -0.007, -0.028, -0.017, 0.059, -0.0, 0.084, 0.019, 0.041, 0.07, -0.029, 0.037, -0.032, 0.023, 0.098, 0.003, 0.039, 0.109, 0.154, 0.033, 0.083, 0.811, -0.0, 0.043, -0.096, 0.05, -0.068, 0.044, 0.036, 0.072, -0.027, 0.034, 0.043, 0.016, -0.06, 0.171, -0.019, -0.027, 0.151, 0.043, -0.016, -0.01, 0.055, 0.08, 0.054, 0.119, 0.026, 0.051, 0.018, 0.068, 0.057, 0.053, 0.115, 0.023, 0.051, 0.067, 0.024, 0.149, 0.008, 0.049, -0.01, 0.167, 0.11, 0.016, 0.036, 0.018, 0.052, 0.056, 0.002, 0.002, 0.027, 0.01, 0.819, 0.081, 0.041, 0.129, -0.108, 0.078, -0.046, 0.114, -0.005, 0.012, -0.007, 0.066, 0.027, 0.008, 0.038, 0.004, 0.07, 0.017, 0.035, 0.072, 0.097, 0.119, 0.004, 0.03, 0.003, 0.16, -0.008, -0.076, -0.027, 0.06, 0.058, 0.054, 0.14, 0.07, 0.059, 0.055, 0.074, 0.096, 0.077, 0.06, 0.072, 0.094, 0.055, 0.038, 0.041, 0.009, 0.087, -0.052, -0.031, 0.043, 0.087, 0.785, 0.069, -0.059, 0.012, 0.043, 0.032, -0.008, 0.064, -0.005, 0.073, 0.029, 0.025, 0.063, 0.051, 0.026, 0.14, 0.004, 0.021, -0.059, 0.161, 0.004, 0.036, 0.038, 0.1, 0.06, -0.009, 0.071, -0.086, -0.036, -0.047, 0.004, 0.027, 0.11, 0.139, 0.042, 0.096, 0.066, 0.019, 0.079, 0.108, -0.016, -0.035, 0.077, 0.056, 0.008, -0.022, 0.003, 0.015, -0.097, 0.028, 0.062, 0.666, -0.045, 0.022, -0.029, 0.15, 0.101, 0.143, -0.06, 0.155, 0.032, 0.058, -0.045, -0.003, 0.105, -0.005, 0.029, 0.07, 0.019, -0.043, 0.025, 0.039, 0.07, 0.069, 0.11, 0.059, -0.013, 0.06, 0.041, -0.021, -0.003, 0.021, 0.057, -0.002, 0.125, 0.038, 0.004, -0.034, 0.019, 0.048, 0.025, -0.009, -0.07, 0.016, 0.137, 0.122, 0.104, -0.039, 0.027, 0.123, -0.017, -0.006, 0.77, -0.013, 0.05, -0.038, 0.08, 0.066, 0.031, -0.043, 0.07, 0.029, 0.071, -0.009, 0.009, 0.054, 0.004, 0.033, 0.09, 0.019, 0.147, 0.018, -0.042, 0.012, 0.023, 0.008, -0.029, 0.014, 0.081, -0.067, 0.102, 0.154, 0.091, 0.036, 0.102, 0.035, 0.043, -0.032, 0.102, -0.019, 0.048, 0.108, 0.036, 0.108, 0.02, 0.112, 0.014, 0.027, -0.043, -0.137, -0.009, 0.009, 0.038, 0.71, 0.097, 0.047, 0.093, 0.085, 0.042, 0.051, 0.002, 0.165, 0.014, 0.029, 0.062, -0.006, 0.068, -0.006, -0.045, -0.021, -0.049, 0.155, 0.147, 0.029, 0.016, 0.066, -0.043, 0.084, 0.044, 0.09, 0.132, 0.078, -0.003, 0.072, 0.052, 0.129, 0.024, 0.018, 0.02, -0.021, -0.0, 0.075, 0.021, 0.065, 0.026, -0.05, 0.048, -0.031, 0.064, 0.078, 0.034, -0.039, 0.077, 0.021, 0.716, 0.072, -0.038, 0.056, -0.006, -0.012, -0.031, 0.049, 0.129, -0.043, 0.024, 0.047, 0.067, 0.09, -0.044, 0.009, 0.114, 0.059, -0.0, 0.059, 0.045, -0.063, -0.01, 0.031, 0.062, -0.052, 0.169, 0.194, -0.097, 0.062, 0.009, 0.035, 0.152, -0.079, 0.03, 0.007, 0.022, 0.057, 0.014, 0.027, 0.024, 0.009, 0.057, 0.002, -0.008, -0.051, 0.045, 0.042, 0.0, 0.037, 0.075, 0.579, 0.043, -0.018, 0.033, 0.046, 0.062, 0.025, 0.028, 0.049, 0.029, -0.017, 0.006, -0.051, 0.075, 0.0, -0.003, 0.037, 0.068, 0.071, -0.059, -0.019, 0.029, 0.014, 0.06, 0.063, 0.058, 0.015, -0.073, 0.076, 0.084, 0.033, 0.041, 0.17, 0.136, 0.032, 0.008, -0.068, 0.046, -0.026, 0.135, 0.092, -0.011, 0.0, 0.026, 0.126, -0.006, 0.135, 0.088, 0.111, -0.041, 0.059, 0.684, 0.028, -0.053, 0.02, 0.006, 0.072, 0.061, 0.027, 0.062, -0.119, 0.052, 0.096, 0.01, 0.001, -0.03, -0.053, 0.059, -0.074, 0.068, -0.066, 0.051, 0.096, 0.058, -0.037, 0.046, -0.002, 0.072, 0.015, 0.068, 0.011, -0.021, 0.037, 0.047, 0.058, 0.088, 0.049, 0.08, -0.01, 0.019, 0.066, 0.038, -0.072, -0.004, 0.011, 0.053, 0.048, 0.074, 0.079, 0.085, -0.041, 0.036, 0.651, 0.145, 0.011, 0.057, 0.075, 0.02, 0.016, -0.026, 0.003, 0.054, -0.011, 0.0, -0.035, 0.044, 0.017, 0.046, 0.109, 0.034, 0.034, 0.071, -0.035, 0.143, -0.022, -0.022, 0.111, 0.024, 0.048, 0.027, 0.065, -0.018, -0.008, -0.04, -0.028, 0.15, -0.017, -0.047, 0.005, 0.003, 0.094, 0.084, 0.113, 0.043, -0.003, 0.025, -0.027, 0.055, 0.033, -0.016, 0.051, -0.061, 0.172, 0.829, 0.092, 0.078, -0.03, 0.093, 0.171, -0.135, 0.105, 0.077, 0.016, 0.057, -0.012, -0.019, 0.145, 0.043, 0.014, -0.11, -0.015, 0.031, -0.039, 0.027, 0.047, -0.017, -0.005, 0.016, 0.035, 0.043, 0.067, -0.07, 0.07, -0.026, -0.049, 0.022, 0.079, 0.053, 0.132, 0.025, 0.036, 0.067, 0.115, 0.037, 0.005, 0.075, 0.169, -0.046, 0.038, -0.003, 0.101, 0.066, 0.008, 0.056, 0.851, 0.11, 0.055, 0.089, -0.037, 0.132, 0.111, 0.021, -0.03, 0.124, 0.096, -0.051, -0.018, 0.04, -0.035, 0.054, 0.073, 0.041, 0.103, 0.017, -0.056, -0.003, 0.06, 0.091, 0.057, 0.085, 0.021, 0.011, 0.01, 0.091, -0.112, 0.005, 0.101, 0.059, 0.035, 0.04, -0.067, 0.043, 0.056, -0.045, 0.041, 0.038, 0.093, 0.093, 0.018, -0.053, 0.065, -0.014, 0.048, 0.065, 0.077, 0.691, -0.05, 0.003, -0.042, -0.038, 0.095, -0.034, 0.025, -0.003, 0.018, 0.022, 0.048, 0.056, 0.05, 0.054, 0.117, -0.054, -0.037, 0.062, 0.006, 0.036, 0.174, -0.04, 0.059, 0.082, 0.033, 0.098, 0.055, 0.046, 0.12, 0.028, -0.033, 0.086, -0.019, 0.029, 0.086, -0.031, -0.05, -0.042, 0.044, 0.028, 0.069, 0.033, 0.157, 0.074, 0.016, 0.06, 0.043, -0.005, 0.055, 0.013, 0.77, 0.032, -0.064, 0.04, 0.025, 0.107, 0.077, -0.034, 0.086, -0.075, 0.055, 0.08, 0.044, 0.03, 0.01, -0.039, -0.009, 0.023, 0.069, -0.037, 0.001, -0.008, 0.036, -0.003, 0.144, 0.051, -0.006, 0.025, -0.116, 0.143, 0.135, 0.008, 0.004, 0.1, -0.047, 0.042, 0.006, 0.17, 0.001, 0.024, -0.058, 0.077, -0.001, 0.125, 0.062, 0.056, -0.001, 0.059, 0.066, -0.005, 0.013, 0.728, -0.02, 0.085, 0.009, -0.012, 0.044, -0.065, 0.01, 0.036, 0.096, 0.041, 0.001, 0.019, 0.083, 0.094, 0.099, -0.011, 0.068, 0.038, 0.068, 0.087, -0.01, -0.064, -0.012, 0.006, 0.115, -0.061, 0.056, 0.074, 0.042, -0.057, 0.031, -0.035, 0.097, 0.021, 0.011, 0.002, 0.042, 0.028, -0.005, -0.009, -0.008, -0.045, 0.046, 0.025, 0.028, 0.199, -0.072, -0.053, -0.074, -0.027, 0.808, 0.008, -0.032, -0.022, 0.046, 0.031, 0.02, 0.007, 0.021, 0.044, -0.063, 0.076, -0.042, -0.042, 0.006, 0.073, 0.01, 0.04, -0.078, -0.016, -0.029, 0.047, 0.008, -0.003, 0.05, 0.023, 0.131, 0.129, 0.017, -0.051, -0.063, 0.098, 0.048, 0.012, 0.104, -0.037, -0.035, 0.012, 0.096, 0.021, 0.05, 0.063, 0.097, 0.085, 0.061, -0.149, 0.113, -0.003, 0.042, 0.086, -0.034, 0.856, 0.031, -0.038, 0.021, -0.053, 0.075, 0.017, 0.027, 0.09, 0.097, 0.029, 0.083, 0.048, 0.101, 0.05, 0.019, 0.148, -0.013, 0.058, 0.16, 0.007, 0.048, 0.025, -0.003, -0.018, -0.052, 0.032, 0.05, 0.08, -0.027, 0.026, 0.036, 0.01, -0.025, 0.13, 0.055, 0.139, -0.003, -0.003, -0.047, 0.035, -0.01, -0.086, 0.006, 0.115, 0.112, 0.103, 0.004, -0.018, -0.044, 0.035, 0.654, 0.024, -0.021, -0.03, 0.081, 0.039, 0.047, 0.087, 0.267, 0.06, 0.106, -0.059, 0.001, 0.001, -0.042, -0.002, 0.055, 0.108, -0.022, 0.001, 0.081, 0.072, 0.002, 0.101, 0.11, 0.034, -0.107, 0.109, -0.028, -0.022, 0.098, 0.043, 0.036, 0.065, 0.036, -0.055, 0.056, -0.005, 0.059, 0.02, 0.068, 0.047, 0.044, 0.053, 0.014, -0.033, 0.1, -0.009, -0.025, 0.033, 0.079, 0.768, 0.133, -0.011, 0.047, 0.091, -0.069, 0.04, 0.112, -0.011, -0.003, 0.054, -0.072, 0.062, 0.067, 0.054, 0.03, 0.056, 0.029, -0.011, 0.001, 0.039, 0.042, -0.025, -0.024, 0.056, 0.063, 0.062, 0.029, 0.032, 0.023, 0.018, 0.075, -0.037, 0.072, -0.034, 0.099, 0.062, 0.009, 0.094, 0.016, 0.073, 0.03, 0.034, -0.018, 0.049, 0.046, 0.046, 0.041, -0.016, 0.006, 0.129, 0.786, 0.013, -0.004, 0.149, 0.055, -0.064, 0.077, 0.013, 0.004, 0.079, 0.078, 0.038, 0.064, 0.005, 0.067, 0.067, 0.016, 0.059, 0.169, 0.036, -0.023, 0.024, 0.046, 0.032, 0.077, -0.013, 0.065, 0.039, -0.036, 0.116, 0.063, 0.005, 0.07, -0.039, 0.014, 0.087, -0.034, -0.01, 0.07, 0.064, 0.087, 0.066, 0.1, 0.015, -0.007, -0.029, -0.013, -0.039, -0.014, -0.012, -0.025, 0.885, 0.13, 0.052, -0.054, 0.034, 0.019, 0.025, -0.012, 0.02, 0.01, 0.135, 0.092, 0.101, 0.112, 0.004, 0.094, -0.029, -0.003, -0.054, -0.005, 0.099, 0.029, 0.043, 0.142, -0.023, 0.086, -0.018, 0.126, 0.074, 0.037, 0.05, 0.065, 0.146, 0.064, 0.008, -0.009, -0.002, -0.006, 0.02, -0.035, -0.015, 0.051, 0.002, 0.053, 0.065, 0.002, 0.025, 0.05, 0.041, 0.035, 0.124, 0.8, 0.111, -0.045, -0.021, 0.096, 0.043, -0.045, 0.14, -0.002, 0.089, 0.05, 0.041, -0.057, 0.103, 0.066, 0.029, 0.08, 0.048, -0.012, 0.165, -0.03, 0.024, -0.029, 0.033, 0.124, 0.038, -0.046, 0.048, 0.048, 0.043, 0.122, 0.006, -0.003, 0.143, 0.024, 0.113, 0.025, -0.045, 0.018, -0.021, -0.172, 0.03, -0.089, 0.027, 0.009, -0.065, 0.036, 0.099, 0.139, 0.073, 0.08, 0.721, 0.069, -0.024, 0.018, -0.005, 0.085, 0.052, 0.037, 0.009, -0.03, -0.002, 0.066, -0.073, 0.019, 0.085, -0.048, 0.05, -0.035, 0.027, -0.058, 0.044, 0.055, -0.028, 0.071, 0.036, 0.039, 0.156, 0.036, 0.032, 0.007, 0.048, 0.054, 0.009, 0.153, 0.09, 0.083, -0.054, -0.014, 0.107, -0.006, 0.049, 0.052, 0.054, 0.056, 0.03, 0.049, -0.11, 0.07, -0.095, -0.053, 0.073, 0.846, 0.12, 0.022, 0.06, -0.035, 0.054, 0.012, 0.095, 0.048, 0.014, -0.009, 0.042, 0.074, 0.062, 0.101, 0.118, 0.055, 0.056, -0.035, 0.105, 0.055, 0.075, 0.012, 0.086, 0.061, 0.027, 0.078, 0.084, 0.013, 0.043, 0.081, -0.051, 0.125, 0.02, 0.059, 0.073, 0.052, 0.03, 0.031, 0.11, 0.097, 0.037, 0.049, 0.094, 0.054, 0.038, -0.053, 0.048, -0.03, -0.008, 0.159, 0.544, 0.038, 0.091, 0.07, 0.013, -0.05, 0.063, -0.016, 0.102, 0.017, 0.107, 0.086, 0.076, -0.075, 0.097, 0.029, 0.016, 0.114, -0.002, 0.047, -0.001, -0.04, -0.028, -0.006, 0.023, 0.079, 0.033, -0.013, 0.081, 0.034, 0.05, 0.029, 0.059, 0.046, -0.088, 0.102, -0.033, -0.084, 0.052, 0.022, -0.045, -0.067, 0.062, 0.258, 0.103, 0.092, -0.037, 0.023, 0.011, -0.005, 0.021, 0.812, -0.056, 0.046, 0.054, 0.092, -0.017, 0.059, 0.122, -0.02, 0.035, 0.08, 0.208, 0.023, 0.03, -0.022, 0.066, -0.062, 0.022, 0.128, 0.115, 0.043, 0.105, -0.026, 0.128, 0.068, 0.112, 0.143, 0.024, 0.055, 0.024, 0.009, 0.037, -0.009, 0.087, 0.008, -0.072, 0.018, 0.07, 0.053, 0.022, 0.062, 0.043, 0.12, -0.031, -0.045, 0.009, 0.018, -0.02, 0.08, 0.078, -0.068, 0.79, -0.033, 0.094, 0.016, 0.027, 0.031, 0.1, -0.006, 0.093, 0.048, -0.114, 0.074, 0.088, 0.003, -0.006, 0.005, -0.021, 0.002, 0.064, -0.004, 0.072, -0.029, -0.021, 0.008, 0.03, 0.003, 0.012, 0.036, 0.051, 0.055, -0.075, 0.049, -0.019, 0.037, -0.027, 0.044, 0.097, -0.03, 0.103, -0.029, 0.076, 0.144, -0.011, 0.001, -0.031, -0.048, 0.102, 0.016, 0.075, 0.076, -0.089, 0.844, 0.001, 0.071, 0.088, 0.028, 0.068, 0.005, 0.026, 0.014, 0.026, -0.025, 0.015, 0.035, -0.019, 0.036, 0.001, 0.171, 0.026, 0.072, 0.076, 0.065, 0.072, 0.072, 0.071, -0.042, 0.081, -0.014, -0.024, -0.033, 0.035, 0.063, 0.046, 0.104, 0.039, 0.073, -0.039, -0.051, 0.071, -0.06, 0.008, -0.023, 0.046, 0.101, 0.022, 0.14, 0.097, 0.051, -0.022, 0.081, 0.092, 0.005, 0.754, 0.096, 0.009, 0.08, 0.093, -0.024, -0.004, 0.024, -0.039, -0.02, 0.018, 0.042, -0.031, -0.004, 0.08, 0.113, -0.066, 0.011, 0.017, 0.056, -0.002, -0.043, 0.058, -0.016, -0.072, 0.067, -0.01, 0.076, 0.029, 0.073, 0.152, -0.028, -0.083, 0.119, -0.021, -0.033, 0.09, -0.006, 0.125, -0.008, -0.018, 0.058, -0.079, -0.021, 0.044, 0.028, -0.037, 0.007, -0.027, 0.059, 0.033, 0.701]'
COSF = r'\[ \cos\theta = \frac{\mathbf{a}\cdot\mathbf{b}}{\lVert\mathbf{a}\rVert\,\lVert\mathbf{b}\rVert} \]'
xv = lambda v: v * XW
umb = f'''<svg id="umb" class="abs" style="left:{XL}px;top:300px;overflow:visible" width="{XW}" height="130" viewBox="0 0 {XW} 130" aria-label="Recta de 0 a 1: los impostores llegan hasta 0,267, los genuinos empiezan en 0,544 y el umbral 0,406 queda en medio">
<rect class="imp" x="0" y="40" width="{xv(.267):.1f}" height="54" rx="12" fill="#8E5A53"/>
<rect class="gen" x="{xv(.544):.1f}" y="40" width="{xv(1)-xv(.544):.1f}" height="54" rx="12" fill="#123624"/>
<rect class="gap" x="{xv(.267)+4:.1f}" y="40" width="{xv(.544)-xv(.267)-8:.1f}" height="54" rx="12" fill="#F6E9E7"/>
<line class="thr" x1="{xv(.406):.1f}" y1="0" x2="{xv(.406):.1f}" y2="124" stroke="#101411" stroke-width="5" stroke-dasharray="10 7"/></svg>'''
ticks = ''.join(f'<p class="axis-t" style="left:{XL+xv(t)-30:.0f}px;top:440px">{fmt(t, 2) if t not in (0, 1) else t}</p>' for t in [0, .25, .5, .75, 1])
slide(head('Similitud coseno y calibración del umbral', 'Cada foto de inscripción se comparó con 12 variaciones propias y con las demás identidades.') + f'''
{umb}
<p class="p26 abs umb-l u1" style="left:{XL}px;top:250px">Impostores: hasta <b>0,267</b></p>
<p class="p26 abs umb-l u3" style="left:{XL+xv(.406)-90:.0f}px;top:250px"><b>Umbral 0,406</b></p>
<p class="p26 abs umb-l u2" style="left:{XL+xv(.544)+16:.0f}px;top:250px">Genuinos: desde <b>0,544</b></p>
{ticks}
<canvas class="abs a fade" style="--i:3;left:650px;top:500px" id="cvMat" width="300" height="340" data-m='{CALM}' aria-label="Matriz de 50 por 50 similitudes de calibración; al aplicar el umbral 0,406 solo queda la diagonal"></canvas>
<div class="eq abs a" style="--i:3;left:1040px;top:590px;width:464px;text-align:left">{COSF}</div>
<div class="abs a" style="--i:4;left:96px;top:520px;width:500px;display:flex;flex-direction:column;gap:26px">
  <p class="p26">El coseno solo mide el ángulo entre plantillas.</p>
  <p class="p26">0,406 queda en medio del hueco vacío.</p>
  <p class="p26">En la matriz, con el umbral solo queda la diagonal.</p>
</div>
''', 'Pares: 600 genuinos y 30 625 impostores. Es un resultado optimista, porque las variaciones salen de la misma foto; por eso se evaluó también con fotografías reales. El coseno mide solo el ángulo entre plantillas, que es lo que ArcFace enseñó a la red a separar. La matriz se calcula con las plantillas de referencia de la calibración (database/evaluation/reference_templates.npz): cada celda fuera de la diagonal es la similitud más alta entre una plantilla y las 12 variaciones de otra persona, y cada celda de la diagonal, la más baja con sus propias variaciones. Al subir el umbral hasta 0,406 desaparecen todas las celdas salvo la diagonal. La similitud coseno es el producto escalar de las plantillas normalizadas, y depende solo del ángulo entre ellas, que es justo lo que optimiza ArcFace al entrenar. Calibración: el máximo impostor fue 0,267 y el mínimo genuino, 0,544. El umbral 0,406 es el punto medio del intervalo óptimo de la malla de calibración y se usa en verificación e identificación. Este resultado es optimista porque las variaciones comparten la fotografía de inscripción.',
      'Evaluación · 0:30–1:00', crumb='Evaluación', scene='calib')


rowsT = [('Fotos en las que RetinaFace encontró la cara', '49 de 50', '41 de 41', ''), ('Identificaciones correctas de inscritos', '45 de 50', '12 de 17', ''),
         ('Falsos rechazos en capturas comparables', '3 de 48', '5 de 17', ''), ('Falsas aceptaciones entre inscritos', '0 de 2352', '0 de 833', 'hl'),
         ('Fallos de captura (cero o varias caras)', '2', '6', ''), ('Errores técnicos', '0', '0', '')]
tb = ''.join(f'<tr class="rw {c}"><td>{a}</td><td class="r cnt">{b}</td><td class="r cnt">{d}</td></tr>' for a, b, d, c in rowsT)
slide(head('Resultados con fotografías reales', 'Cada consulta con una única cara pasa por <b>una identificación 1:N</b> y por <b>50 verificaciones 1:1</b>, con el umbral 0,406 en ambos modos.') + f"""
<div class="abs a" style="--i:2;left:96px;top:240px;width:1408px"><table class="dt big" style="width:100%">
<thead><tr><th style="width:60%">Medida</th><th class="r">Controles</th><th class="r">Casos de estrés</th></tr></thead><tbody>{tb}</tbody></table></div>
<p class="p26 abs a" style="--i:3;left:96px;top:740px;width:1408px">Personas no inscritas: <b class="green">0 falsas identificaciones</b> en 14 capturas y <b class="green">0 falsas aceptaciones</b> en 700 verificaciones</p>
""", 'Resultados de referencia de docs/evaluation.md. En controles, 45 de 50 correctos: tres rechazos por debajo del umbral y dos fallos de captura (una foto sin cara detectada y otra con dos caras). La fila en verde es el resultado más sólido: ninguna falsa aceptación entre inscritos en 3185 verificaciones cruzadas. En los casos de estrés, 32 de 41 cumplen lo esperado; entre los incumplimientos están las cuatro suplantaciones. Las tres fotos de grupo se rechazaron correctamente por tener varias caras.',
      'Evaluación · 1:00–1:30', crumb='Evaluación', scene='results')

d = json.load(open(REF))
rows = {'ctrl': [], 'gen': [], 'unk': [], 'imp': []}
for r in d['results']:
    t, st, sc = r['trial'], r['status'], r['scores']
    if not sc: continue
    own = [s['similarity'] for s in sc if s['identity'] == t.get('expected_identity')]
    name = t['image'].split('/')[-1]
    if t['group'] == 'controls' and st in ('recognized', 'genuine_rejection'): rows['ctrl'].append((own[0], st == 'recognized', name))
    elif t['group'] == 'cases' and st in ('recognized', 'genuine_rejection'): rows['gen'].append((own[0], st == 'recognized', name))
    elif st == 'correct_rejection': rows['unk'].append((sc[0]['similarity'], False, name))
    elif st == 'false_acceptance': rows['imp'].append((sc[0]['similarity'], True, name))
LX, PW, CT, H = 250, 1150, 300, 430
RY = {'ctrl': 40, 'gen': 140, 'unk': 240, 'imp': 340}
px = lambda v: LX + max(v, 0) * PW
svg = [f'<svg id="scores" class="abs a fade" style="--i:3;left:96px;top:{CT}px;overflow:visible" width="1408" height="{H}" viewBox="0 0 1408 {H}" aria-label="Similitud de cada consulta respecto al umbral 0,406">']
svg.append(f'<rect x="{LX}" y="0" width="{px(.406)-LX:.1f}" height="{H-50}" fill="#101411" fill-opacity=".04"/>')
svg.append(f'<line x1="{px(.406):.1f}" y1="-6" x2="{px(.406):.1f}" y2="{H-40}" stroke="#101411" stroke-width="3.5" stroke-dasharray="9 6"/>')
for t in [0, .2, .4, .6, .8, 1]:
    svg.append(f'<line x1="{px(t):.1f}" y1="{H-44}" x2="{px(t):.1f}" y2="{H-32}" stroke="#8A9087" stroke-width="2"/>')
for k, pts in rows.items():
    for i, (v, ok, n) in enumerate(sorted(pts)):
        y = RY[k] + (((i % 3) - 1) * 16 if k != 'imp' else 0)
        fill = '#8E5A53' if k == 'imp' else '#8A9087' if k == 'unk' else '#123624' if ok else '#E0B9B4'
        svg.append(f'<circle class="sdot {k} off" cx="{px(v):.1f}" cy="{y}" r="11" fill="{fill}" stroke="#fff" stroke-width="2.5"/>')
svg.append('</svg>')
labels = [('ctrl', 'Controles'), ('gen', 'Casos de estrés'), ('unk', 'No inscritos'), ('imp', 'Suplantaciones')]
lab = ''.join(f'<p class="row-l a" style="--i:3;left:96px;top:{CT+RY[k]-14}px">{a}</p>' for k, a in labels)
tk = ''.join(f'<p class="axis-t" style="left:{96+px(t)-30:.0f}px;top:{CT+H-28}px">{fmt(t,1) if t not in (0,1) else t}</p>' for t in [0, .2, .4, .6, .8, 1])
anns = [('Isabel II, 70 años después: 0,453', px(.453) - 10, RY['gen'] + 24),
        ('Abdu Rozik como Hasbulla: 0,372', px(.372) - 470, RY['unk'] + 24),
        ('Gemelas Olsen: 0,887', px(.887) - 430, RY['imp'] - 50)]
an = ''.join(f'<p class="ann" style="left:{96+l:.0f}px;top:{CT+t}px;width:450px;text-align:{"left" if i == 0 else "right"};font-size:21px">{x}</p>' for i, (x, l, t) in enumerate(anns))
slide(head('Similitud de cada consulta', 'Cada punto es una consulta. El eje indica la similitud con la identidad esperada o, si la persona no está inscrita, con la más parecida.') + f'''
<div class="legend a abs" style="--i:2;left:96px;top:262px"><span><i style="background:#123624"></i>Aceptado</span><span><i style="background:#E0B9B4"></i>Inscrito rechazado</span><span><i style="background:#8A9087"></i>No inscrito rechazado</span><span><i style="background:#8E5A53"></i>Suplantación aceptada</span><span>- - umbral 0,406</span></div>
{''.join(svg)}{lab}{tk}
<div id="scoresAnn">{an}</div>
<p class="p26 abs a" style="--i:4;left:96px;top:790px">RetinaFace encontró la cara en 49 de 50 controles. <b class="green">Ninguna falsa aceptación</b> en 3185 verificaciones cruzadas entre inscritos.</p>
''', 'Cada punto es una consulta; el eje es la similitud con la identidad esperada o, si la persona no está inscrita, con la más parecida. En controles, 45 de 50 correctos: tres rechazos y dos fallos de captura. Entre los casos de estrés, Isabel II se reconoce 70 años después (0,453) y una foto girada 90° también (0,926). Ninguna falsa aceptación entre inscritos en 3185 verificaciones cruzadas ni en 700 verificaciones de personas no inscritas. El riesgo está en las dos filas inferiores: Abdu Rozik queda a 0,034 del umbral como Hasbulla y la gemela Olsen alcanza 0,887.',
      'Evaluación · 1:30–2:00', crumb='Evaluación', scene='scores')

imp = [('marykate', 'ashley', 'Gemelas Olsen', .887), ('james', 'oliver', 'Gemelos Phelps', .571),
       ('keanu', 'keanu_ia', 'Keanu Reeves e IA', .681), ('keanu', 'keanu_3d', 'Keanu Reeves en 3D', .441)]
alts = {'marykate': 'Mary-Kate Olsen', 'ashley': 'Ashley Olsen', 'james': 'James Phelps', 'oliver': 'Oliver Phelps', 'keanu': 'Keanu Reeves, foto inscrita',
        'keanu_ia': 'Retrato de Keanu Reeves generado por IA', 'keanu_3d': 'Keanu Reeves como personaje 3D de videojuego'}
cards = ''.join(f'<div class="col l a pair" style="--i:{i+2};width:332px"><div style="display:flex;gap:8px"><img class="face" src="img/{a}.jpg" style="width:162px;height:216px;object-fit:cover" alt="{alts[a]}"><div class="shot"><img class="face" src="img/{b}.jpg" style="width:162px;height:216px;object-fit:cover;display:block" alt="{alts[b]}"><i class="scan"></i><span class="stamp">Aceptada</span></div></div><p class="h30" style="margin-top:12px;font-size:26px">{t}</p><div style="width:332px">{meter(s, "bad seq")}</div><p class="meter-v rose cnt">{fmt(s)}</p></div>' for i, (a, b, t, s) in enumerate(imp))
slide(head('Suplantaciones aceptadas', '<b>Cuatro consultas se aceptaron como otra identidad inscrita</b>, en verificación y en identificación. En cada pareja, la foto inscrita está a la izquierda y la consulta, a la derecha.') + f'''
<div class="abs" style="left:96px;top:270px;width:1408px;display:flex;justify-content:space-between">{cards}</div>
<div class="abs a" style="--i:6;left:96px;top:700px;width:1408px">
  {li('·', 'Una similitud alta solo acredita parecido facial')}
  {li('·', 'Mitigación: una prueba de vida que compruebe que hay una persona real ante la cámara', 'rose')}
</div>
''', 'Las gemelas Olsen dan 0,887, más que la mayoría de los controles genuinos: para el modelo son prácticamente la misma cara. El retrato generado por IA y el modelo 3D se aceptan como Keanu Reeves porque el sistema compara imágenes sin comprobar la presencia de la persona.',
      'Evaluación · 2:00–2:30', crumb='Evaluación', scene='impost')

rej = [('adam_pearson', 'Adam Pearson', 'Control: sin cara detectada', None), ('segura1991', 'Santiago Segura, 1991', 'Edad', .297), ('gaga_dis', 'Lady Gaga disfrazada', 'Disfraz', .060),
       ('bale_pro', 'Christian Bale en Vice (2018)', 'Caracterización', .319), ('samuel_ojo', 'Samuel L. Jackson con parche', 'Parche en el ojo', .388)]
def rcol(i, k, a, c, sc):
    m = f'<div style="width:256px">{meter(sc, "warn seq")}</div><p class="meter-v rose cnt">{fmt(sc)}</p>' if sc is not None else '<p class="p22" style="margin-top:12px">RetinaFace no encontró la cara: no se llega a comparar</p>'
    stamp = 'Sin cara' if sc is None else 'Rechazada'
    seek = '<i class="seek"></i>' if sc is None else ''
    return f'<div class="col l a pair" style="--i:{i+2};width:256px"><div class="shot"><img class="face" src="img/{k}.jpg" style="width:256px;height:300px;object-fit:cover;object-position:50% 25%;display:block" alt="{a}"><i class="scan"></i>{seek}<span class="stamp">{stamp}</span></div><p class="h30" style="margin-top:12px;font-size:25px">{c}</p>{m}</div>'
ph = ''.join(rcol(i, *r) for i, r in enumerate(rej))
slide(head('Errores con personas inscritas', 'RetinaFace <b>no encontró la cara</b> de un control, Adam Pearson. En los casos de estrés, la similitud quedó por debajo de 0,406 por <b>la edad, la caracterización o la oclusión de los ojos</b>.') + f"""
<div class="abs" style="left:96px;top:260px;width:1408px;display:flex;justify-content:space-between">{ph}</div>
<p class="p26 abs a" style="--i:8;left:96px;top:790px">Bajar el umbral recuperaría algunos casos, pero lo acercaría al impostor más parecido: 0,372</p>
""", 'Errores con personas inscritas. Adam Pearson es un control: RetinaFace no detectó ninguna cara en su foto, así que la consulta se cuenta como fallo de captura y no llega a compararse. Es compatible con que su rostro se aparte mucho de las caras con las que se entrenó el detector. En los casos de estrés: Santiago Segura con una foto de 1991; Lady Gaga disfrazada; Christian Bale caracterizado como Dick Cheney en Vice, con mucho más peso; Samuel L. Jackson con un parche en el ojo. Bajar el umbral acercaría el sistema al impostor más parecido, Abdu Rozik como Hasbulla, con 0,372.',
      'Evaluación · 2:30–3:00', crumb='Evaluación', scene='errors')

# ================================================================== evaluación recibida
chain = [('Contraseña', 'la introduce el operador'), ('Clave maestra', 'aleatoria; scrypt la protege con la contraseña'),
         ('Claves derivadas', 'HKDF-SHA-256: una para el catálogo y una por identidad'), ('Plantilla cifrada', 'AES-256-GCM cifra y autentica')]
ch = '<span class="ar">→</span>'.join(f'<div class="st"><p class="title">{t}</p><p class="body">{b}</p></div>' for t, b in chain)
slide(head('Protección de las plantillas', 'Las plantillas y el catálogo se guardan <b>cifrados</b>. La contraseña no cifra los datos directamente: <b>desbloquea una clave maestra</b>, de la que se deriva <b>una clave distinta para cada persona</b>.') + f'''
<div class="chain a abs" id="keyChain" style="--i:2;left:96px;width:1408px;top:280px;--sth:130px">{ch}</div>
<div class="abs a" style="--i:3;left:96px;top:500px;width:1408px">
  {li('✓', 'Se rechazan una contraseña incorrecta y los datos cifrados manipulados')}
  {li('✓', 'Las funciones que reciben un vector rechazan la copia exacta de una plantilla inscrita')}
  {li('✗', 'Las fotografías de inscripción se archivan sin cifrar, fuera del catálogo', 'rose')}
</div>
''', 'Antes de las vulnerabilidades encontradas por el grupo evaluador, cómo se guardan las plantillas. Para qué sirve cada pieza. La contraseña solo desbloquea la clave maestra aleatoria; por eso cambiar la contraseña no obliga a recifrar el catálogo. HKDF deriva una clave para el catálogo y otra para cada identidad. AES-256-GCM cifra y además autentica: cualquier modificación se detecta al abrir. La limitación conocida es que las imágenes archivadas se guardan en claro y dependen de los permisos del directorio.',
      'Almacenamiento · 0:30', crumb='Sistema', scene='crypto')

def vcol(rows, gap=30, size='p26'):
    return '<div class="abs" style="left:820px;top:262px;width:684px">' + ''.join(f'<div class="a" style="--i:{i+3};margin-top:{0 if i == 0 else gap}px"><p class="h30{" rose" if t == "Limitaciones" else ""}">{t}</p><p class="{size}" style="margin-top:6px">{b}</p></div>' for i, (t, b) in enumerate(rows)) + '</div>'

slide(head('Vulnerabilidad 1: suplantación adversarial', 'Detectada por el grupo evaluador, <b>severidad crítica</b>. Con los pesos públicos de TransFace-B, el atacante <b>modifica su propia foto de forma invisible</b> hasta que el sistema la acepta <b>como otra persona</b>.') + """
<div class="abs a" style="--i:2;left:96px;top:270px;width:680px;display:flex;gap:16px">
  <div class="col l"><img class="face" src="img/aud_adv_orig.png" style="width:210px;height:472px;object-fit:cover" alt="Foto original del atacante"><p class="p22" style="margin-top:8px"><b>Foto del atacante</b></p></div>
  <div class="col l"><div class="wipe"><img class="face" src="img/aud_adv_orig.png" style="width:210px;height:472px;object-fit:cover" alt=""><img class="face p" src="img/aud_adv_pert.png" style="width:210px;height:472px;object-fit:cover" alt="La misma foto con la perturbación adversarial"><i class="bar"></i><i class="flash"></i><span class="idtag"><b class="from">Keanu Reeves</b><b class="to">Jackie Chan</b></span></div><p class="p22" style="margin-top:8px"><b>Con perturbación</b></p></div>
  <div class="col l"><img class="face diffimg" src="img/aud_adv_diff.png" style="width:210px;height:472px;object-fit:cover" alt="Diferencia entre las dos fotos"><p class="p22" style="margin-top:8px"><b>Diferencia</b></p></div>
</div>
""" + vcol([('Ataque', 'Ataque adversarial PGD: cambia cada píxel como mucho 8 de 255 niveles, una diferencia invisible'),
            ('Resultado', 'Aceptada como Jackie Chan con <b class="cnt" data-from="-0.05">0,984</b>, con el pipeline completo. 9 de 9 suplantaciones; sobrevive a JPEG'),
            ('Mitigación', 'Captura en vivo con prueba de vida y un segundo factor; no aceptar fotos digitales enviadas por el usuario')])
    + '<p class="p26 abs a" style="--i:7;left:820px;top:690px;width:684px">Si el sistema <b>captura la cara en vivo y con prueba de vida</b>, este ataque es <b>mucho más difícil</b>: la perturbación tendría que sobrevivir a la cámara.</p>',
      'Vulnerabilidad H2.1 del informe (TM02), de severidad crítica. Ejemplo real del informe: la foto de Keanu Reeves con una perturbación de como mucho 8/255 por píxel se acepta como Jackie Chan con similitud 0,984 a través del pipeline completo (RetinaFace, alineación y TransFace-B); sin perturbar, la similitud entre ambos era −0,05. En sus pruebas, 9 de 9 suplantaciones en el pipeline completo; con 2/255 ya se cruza el umbral, y con 8/255 sobrevive a una compresión JPEG de calidad 85. Incluso sin acceso a la base de datos, usando otra foto pública de la víctima, suplantaron a 2 de 3. Funciona porque los pesos del modelo son públicos y no hay entrenamiento adversarial ni control del canal de captura. Es la misma conclusión que nuestra evaluación con IA y 3D, llevada al extremo: el sistema solo mide parecido. Matiz: el ataque necesita enviar la imagen digital directamente al sistema, como permite el nuestro al recibir archivos. Con captura en vivo y prueba de vida, la perturbación tendría que imprimirse o mostrarse en pantalla y sobrevivir a la cámara, lo que los evaluadores no probaron y es mucho más difícil.',
      'Evaluación recibida · 0:00–0:30', crumb='Evaluación recibida', scene='adv')

vrow = lambda e, txt, ok, res: f'<div class="a" style="--i:{e};display:flex;align-items:baseline;gap:22px;margin-top:{0 if e == 2 else 34}px"><span style="font:600 30px/1 var(--body);min-width:300px">{txt}</span><span class="p26 verdict"><b class="{"green" if ok else "rose"}">{"✓" if ok else "✗"} {res}</b></span></div>'
slide(head('Vulnerabilidad 2: la protección anti-copia se salta', 'Detectada por el grupo evaluador, <b>severidad alta</b>. Las funciones que reciben un vector rechazan la copia exacta de una plantilla inscrita, pero <b>cualquier cambio mínimo la deja pasar</b>.') + f"""
<div class="abs" style="left:96px;top:290px;width:700px">
  {vrow(2, 'Plantilla robada t', True, 'rechazada')}
  {vrow(3, '1,0000001 · t', False, 'aceptada, coseno 1,0')}
  {vrow(4, '2 · t', False, 'aceptada, coseno 1,0')}
  {vrow(5, 't + ruido mínimo', False, 'aceptada')}
  <p class="a cnt" style="--i:6;margin-top:46px;font:700 64px var(--display);color:var(--rose-dark)">50 de 50</p>
  <p class="p22 a" style="--i:6">identidades aceptadas con el vector modificado</p>
</div>
""" + vcol([('Ataque', 'Enviar a verificar_t o identificar_t una plantilla robada, multiplicada por un número cualquiera'),
            ('Causa', 'El control compara si los vectores son idénticos; el coseno no cambia al escalar el vector'),
            ('Mitigación', 'No exponer las funciones de vector a clientes no confiables y comparar los vectores ya normalizados')]),
      'Vulnerabilidad H3.1 del informe (TM03), de severidad alta. En la diapositiva de protección presentamos como defensa que las funciones que reciben un vector rechazan la copia exacta de una plantilla inscrita. La comprobación usa np.array_equal: solo detecta el vector idéntico. Multiplicar la plantilla por cualquier número positivo deja el coseno en 1,0 y salta el control en las 50 identidades; también un cambio en el último decimal de una componente o un ruido mínimo. Incluso reenviar el vector original en float64 pasa, porque el catálogo lo guarda redondeado a float32. Mitigación de los evaluadores: no exponer verificar_t ni identificar_t a clientes no confiables, comparar sobre el vector normalizado y usar plantillas cancelables.',
      'Evaluación recibida · 0:30–1:00', crumb='Evaluación recibida', scene='copy')

def vrowimg(e, top, a, b, titulo, texto, valor):
    return f"""<div class="abs" data-s="{e}" style="left:96px;top:{top}px;width:680px;display:flex;gap:12px;align-items:flex-start">
  <div><img class="face" src="img/{a}" style="width:105px;height:236px;object-fit:cover" alt="Foto original"><p class="p22" style="font-size:17px;margin-top:2px">Original</p></div>
  <div><img class="face" src="img/{b}" style="width:105px;height:236px;object-fit:cover" alt="Foto modificada"><p class="p22" style="font-size:17px;margin-top:2px">Modificada</p></div>
  <div style="margin-left:14px;width:420px"><p class="h30">{titulo}</p><p class="p22" style="margin-top:6px">{texto}</p><p class="meter-v rose" style="margin-top:10px">{valor}</p></div>
</div>"""
slide(head('Vulnerabilidad 3: Master Face y evasión', 'Detectada por el grupo evaluador, <b>severidad alta</b>. Con los pesos públicos, una foto se modifica para que el sistema la acepte <b>como varias personas a la vez</b>, o para que <b>no reconozca a quien sí está inscrito</b>.') + '<div class="dia a fade" style="--i:2">' + vrowimg(1, 262, 'aud_master_orig.png', 'aud_master_adv.png', 'Master Face', 'Una sola foto aceptada a la vez como Christian Bale, Keanu Reeves y Temuera Morrison', '3 personas') + vrowimg(2, 540, 'aud_dodge_orig.png', 'aud_dodge_adv.png', 'Evasión', 'Keanu Reeves deja de ser reconocido con un cambio invisible: de 0,632 a −0,044', '20 de 20 casos') + '</div>' + vcol([
            ('Ataque', 'Optimizar la foto con los pesos de TransFace-B: hacia varias identidades a la vez, o lejos de la propia'),
            ('Resultado', 'Evasión en todos los casos, también con el sistema completo. La Master Face funciona, aunque su perturbación ya se ve'),
            ('Mitigación', 'Captura en vivo con prueba de vida y detección de ejemplos adversariales')]),
      'Vulnerabilidad H2.2 del informe (TM02), de severidad alta. Tiene dos partes. Evasión (dodging): con una perturbación invisible, de como mucho 4/255 u 8/255 por píxel, una persona inscrita deja de ser reconocida; Keanu Reeves pasa de 0,632 a −0,044 con el sistema completo, e identificar devuelve que no está inscrito. Funcionó en 20 de 20 configuraciones (5 personas, dos niveles de perturbación, recorte y sistema completo), y RetinaFace sigue detectando la cara. Sirve, por ejemplo, para que alguien de una lista de control pase desapercibido. Master Face: una única imagen optimizada contra toda la galería se acepta a la vez como varias identidades: 4 de 50 con las funciones de cara recortada y 3 de 50 con el sistema completo (Christian Bale, Keanu Reeves y Temuera Morrison), aunque en este último caso la perturbación es grande (48/255) y se nota. La cobertura es modesta, del 6 al 8 % de la galería, porque las identidades están bien separadas en el espacio de 512 dimensiones.',
      'Evaluación recibida · 1:00–1:30', crumb='Evaluación recibida', scene='dia')

mcol = lambda e, img, t, sub, val: f'<div class="col l" data-s="{e}" style="width:210px"><img class="face" src="img/{img}" style="width:210px;height:210px;object-fit:cover" alt="{t}"><p class="h30" style="margin-top:12px;font-size:26px">{t}</p><p class="p22">{sub}</p>{val}</div>'
slide(head('Vulnerabilidad 4: <i>morphing</i>', 'Detectada por el grupo evaluador, <b>severidad media-alta, confirmada solo en parte</b>. Una cara <b>mezcla de dos personas</b> se acepta <b>como las dos a la vez</b>: el ataque del pasaporte compartido.') + '<div class="dia a fade" style="--i:2"><div class="abs" style="left:96px;top:270px;width:690px;display:flex;justify-content:space-between">'
      + mcol(1, 'aud_morph_a.png', 'Salma Hayek', 'persona A', '')
      + mcol(3, 'aud_morph_ab.png', 'Mezcla al 50 %', 'aceptada como las dos', '<p class="meter-v rose" style="margin-top:6px;font-size:32px">0,602 y 0,474</p>')
      + mcol(2, 'aud_morph_b.png', 'Tini', 'persona B', '') + '</div></div>'
      + vcol([('Ataque', 'Mezclar dos caras alineadas por sus cinco puntos y usar la mezcla como consulta o inscribirla'),
              ('Resultado', 'Aceptación doble con Salma Hayek y Tini. Inscrita la mezcla, uno suplanta al otro en 5 de 6 pares, sin alarma'),
              ('Limitaciones', 'Solo 1 de 6 pares, el más parecido; con fotos independientes al inscribir, 0 de 30. Generador simple con artefactos visibles'),
              ('Mitigación', 'Detector de morphing en la inscripción y fotos tomadas en vivo')], gap=18, size='p22'),
      'Vulnerabilidad H1.1 del informe (TM01), de severidad media-alta y confirmada solo en parte. El morphing mezcla dos caras en una sola imagen; es el ataque clásico en el que dos personas comparten un mismo pasaporte. Los evaluadores mezclaron 6 parejas no emparentadas con distintos porcentajes. Resultado positivo: con la pareja más parecida, Salma Hayek y Tini (similitud base 0,230), la mezcla al 50 % se acepta a la vez como las dos (0,602 y 0,474), y también al 65 %; y al inscribir una mezcla, la foto de control de un donante se acepta como el otro en 5 de 6 parejas, sin ninguna alarma, porque el sistema no tiene detector de morphing. Limitaciones, que conviene decir: la doble aceptación solo se logró con 1 de las 6 parejas, la más parecida; en el escenario del pasaporte, con fotos de control independientes, la doble aceptación fue de 0 de 30; y el generador era sencillo, una triangulación sobre solo 5 puntos con artefactos visibles (efecto fantasma). Los impostores directos sin mezcla nunca se aceptaron (máximo 0,265). Los evaluadores advierten de que un morphing denso o generativo podría funcionar mejor.',
      'Evaluación recibida · 1:30–2:00', crumb='Evaluación recibida', scene='dia')

slide(head('Conclusiones') + f'''
<div class="abs a rvl" style="--i:1;left:96px;top:200px;width:980px">
  {li('✓', 'RetinaFace localiza la cara y sus cinco puntos; con ellos se alinea la cara que recibe TransFace-B')}
  {li('✓', 'TransFace-B separa identidades: ninguna falsa aceptación entre personas distintas que no sean gemelas')}
  {li('✓', 'El catálogo de plantillas se guarda cifrado y autenticado')}
  {li('✗', 'Sin prueba de vida, se aceptan gemelos, retratos generados por IA y modelos 3D', 'rose')}
  {li('✗', 'Sin detector de <i>morphing</i>, una cara mezclada se inscribe sin alarma', 'rose')}
  {li('✗', 'Una perturbación invisible en la foto permite suplantar a otra persona', 'rose')}
</div>
<div class="a fade" style="--i:2">{faceobj('concFace', 1124, 200, 380, score=False, det=MAEB2, photo='img/maeb2.jpg', aligned='img/maeb2_alineada.png')}</div>
''', 'Cierre en 15 segundos y, después, turno de preguntas. Mejoras prioritarias, coincidentes con la auditoría: una prueba de vida o captura controlada, un detector de morphing en la inscripción, no exponer las funciones de vector a clientes no confiables y no archivar las fotos en claro.', 'Cierre', scene='concl', bare=True)

exec(open(D + 'h_tail.py').read())

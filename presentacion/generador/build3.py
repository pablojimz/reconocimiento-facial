import json, html
D = '/tmp/claude-1000/s/982045726557/scratchpad/'
exec(open(D + 'h_helpers.py').read())
exec(open(D + 'h_tf.py').read())

def head(title, lead=''):
    s = f'<div class="hd"><h2 class="display a" style="--i:0">{title}</h2>'
    if lead: s += f'<p class="lead a" style="--i:1">{lead}</p>'
    return s + '</div>'

def li(mark, text, cls='green'):
    return f'<p class="li2"><b class="k {cls}">{mark}</b><span>{text}</span></p>'

# ================================================================== 1 portada
slide(f'''
<div class="hd" style="top:150px;right:640px">
  <p class="p26 a" style="--i:0">Sistemas Biométricos. Grupo Maeb</p>
  <h1 class="a" style="--i:1;margin-top:14px;font:700 74px/1.04 var(--display);letter-spacing:-.03em">Reconocimiento facial con RetinaFace y TransFace-B</h1>
  <p class="p26 a" style="--i:2;margin-top:28px">Rafael Expósito Muñoz, Jesús Martínez Ortiz, Pablo Jiménez Castro y Javier Martín Jurado</p>
</div>
{vecsvg('covVec', 96, 640, w=760, h=110)}
<p class="p22 abs a" style="--i:4;left:96px;top:762px">Plantilla de 512 valores obtenida de la foto de inscripción de Maeb</p>
{faceobj('cov', 1084, 160, 420)}
''', 'Presentación (unos 15 segundos). La animación resume el sistema con la foto de inscripción de Maeb: RetinaFace dibuja la caja y los cinco puntos, la cara se alinea a 112 × 112 píxeles, TransFace la divide en 144 parches y devuelve la plantilla de 512 valores que aparece a la izquierda. Orden: sistema, RetinaFace, TransFace-B, evaluación propia y evaluación recibida.',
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
slide(head('Funcionamiento del sistema', 'El sistema inscribe, verifica e identifica personas a partir de una fotografía. Cada foto atraviesa cinco etapas y se convierte en una plantilla de 512 valores, que se compara con las plantillas inscritas.') + f"""
{faceobj('sysFace', 96, 250, 250, score=False)}
{vecsvg('sysVec', 420, 340, w=440, h=120)}
<svg class="abs" style="left:0;top:0;overflow:visible;pointer-events:none" width="1600" height="900"><line id="sysBeam" x1="870" y1="400" x2="870" y2="400" stroke="#E0B9B4" stroke-width="4" style="opacity:0"/></svg>
<div class="abs a" id="gal50" data-best="30" style="--i:2;left:990px;top:270px;width:498px;height:238px">{g50}</div>
<p class="p22 abs a" style="--i:2;left:990px;top:530px">Galería: 50 plantillas</p>
<p class="h30 abs green" id="sysRes" style="left:1300px;top:524px">Identificada: Maeb</p>
<div id="pipe">{nodes}</div>
<p class="p22 abs a" style="--i:9;left:96px;top:790px;width:1408px">Verificación 1:1: compara con la identidad reclamada. Identificación 1:N: busca la más parecida o responde que no está inscrita.</p>
""", 'La animación sigue la foto de inscripción de Maeb por el sistema. RetinaFace con ResNet-50 localiza la cara y cinco puntos (umbral de confianza 0,7). Los puntos permiten alinear la cara a la geometría de referencia de ArcFace en 112 × 112 píxeles. TransFace-B genera un vector de 512 valores; la normalización L2 produce la plantilla. En identificación se compara con las 50 plantillas de la galería y se devuelve la más parecida si alcanza 0,406; en verificación, solo con la identidad reclamada. Los modelos se usan con sus pesos publicados; el instalador fija la revisión del código y comprueba el SHA-256 de los pesos.',
      'Sistema · 0:00–0:50', crumb='Sistema', scene='sistema')

chain = [('Contraseña', 'la introduce el operador'), ('Clave maestra', 'aleatoria; scrypt la protege con la contraseña'),
         ('Claves derivadas', 'HKDF-SHA-256: una para el catálogo y una por identidad'), ('Plantilla cifrada', 'AES-256-GCM cifra y autentica')]
ch = '<span class="ar"></span>'.join(f'<div class="st"><p class="title">{t}</p><p class="body">{b}</p></div>' for t, b in chain)
slide(head('Protección de las plantillas', 'Las plantillas y el catálogo se guardan cifrados. La contraseña no cifra los datos directamente: desbloquea una clave maestra, de la que se deriva una clave distinta para cada persona.') + f'''
<div class="chain a abs" id="keyChain" style="--i:2;left:96px;width:1408px;top:280px;--sth:130px">{ch}</div>
<div class="abs a" style="--i:3;left:96px;top:500px;width:1408px">
  {li('✓', 'Se rechazan una contraseña incorrecta y los datos cifrados manipulados')}
  {li('✓', 'Las funciones que reciben un vector rechazan la copia exacta de una plantilla inscrita')}
  {li('✗', 'Las fotografías de inscripción se archivan sin cifrar, fuera del catálogo', 'rose')}
</div>
''', 'Para qué sirve cada pieza. La contraseña solo desbloquea la clave maestra aleatoria; por eso cambiar la contraseña no obliga a recifrar el catálogo. HKDF deriva una clave para el catálogo y otra para cada identidad. AES-256-GCM cifra y además autentica: cualquier modificación se detecta al abrir. La limitación conocida es que las imágenes archivadas se guardan en claro y dependen de los permisos del directorio.',
      'Sistema · 0:50–1:30', crumb='Sistema', scene='crypto')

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
    o.append('<g data-s="1"><image href="img/det_maeb.jpg" x="0" y="60" width="220" height="264"/><text class="ts" x="0" y="352">Ejemplo: filtro de bordes 3 × 3</text></g>')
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
        ('Pirámide', 'Combina los dos tipos de información en cada nivel'),
        ('Contexto', 'Amplía la zona que ve cada posición para aprovechar el entorno de la cara'),
        ('Cabezas', 'Para cada ancla, indican si hay una cara, su caja y sus cinco puntos')]
cc = ''.join(f'<div class="a" style="--i:{i+3}"><p class="h30">{t}</p><p class="p22" style="margin-top:6px">{b}</p></div>' for i, (t, b) in enumerate(caps))
slide(head('Arquitectura de RetinaFace', 'RetinaFace es un detector de una sola etapa: en una pasada por la red indica dónde hay caras, con qué confianza y dónde están sus cinco puntos. El sistema usa la versión con ResNet-50.') + f'''
<div class="a fade" style="--i:2">{rf_diagram()}</div>
<canvas class="abs a fade" style="--i:2;left:96px;top:310px" id="cvConv" width="220" height="264" aria-label="Un filtro de 3 × 3 recorre la foto de Maeb y la convierte en un mapa de bordes"></canvas>
<div class="abs" style="left:96px;top:670px;width:1408px;display:grid;grid-template-columns:repeat(4,1fr);gap:40px">{cc}</div>
''', 'Sobre la foto se ve un filtro convolucional de 3 × 3 que la recorre y la transforma en un mapa de bordes; es un ejemplo ilustrativo (filtro de Sobel), no un filtro extraído de la red. La red base aplica miles de filtros aprendidos de este tipo. Arquitectura, animación basada en la figura 2 del artículo y ajustada a la implementación usada: ResNet-50 con tres niveles de pirámide (P3 a P5); el artículo describe cinco (P2 a P6). Cada parte se explica por su función. Las anclas son cajas de referencia de tamaño fijo colocadas en cada posición de cada nivel. La rama de malla 3D solo existe en el artículo durante el entrenamiento: reconstruye la forma de la cara, la proyecta en 2D y la compara píxel a píxel con la foto; la implementación usada no la incluye. Según el artículo, con el mismo reconocedor, sustituir MTCNN por RetinaFace sube la precisión en CFP-FP de 98,37 % a 99,49 % y la TAR en IJB-C con FAR 10⁻⁶ de 88,29 % a 89,59 %.',
      'RetinaFace · 0:00–0:45', crumb='RetinaFace', scene='rf')

slide(head('Pirámide de características', 'Las últimas capas de la ResNet reconocen que algo es una cara, pero con poca resolución. Las primeras conservan el detalle fino, pero no saben qué representa. La pirámide combina ambas informaciones.') + f'''
<canvas class="scene a fade" style="--i:2;left:96px;top:250px" id="cvPyr" width="860" height="600" aria-label="Pirámide de tres mapas de características, de P3 a P5, con el tamaño de las anclas de cada nivel"></canvas>
<div class="abs" style="left:1000px;top:280px;width:504px">
  <div class="a" style="--i:3"><p class="h30">Camino descendente</p><p class="p26" style="margin-top:6px">Amplía ×2 el mapa profundo y lo suma al mapa más fino</p></div>
  <div class="a" style="--i:4;margin-top:34px"><p class="h30">Un tamaño por nivel</p><p class="p26" style="margin-top:6px">P3 busca las caras pequeñas y P5 las grandes</p></div>
  <div class="a" style="--i:5;margin-top:34px"><p class="h30">Resultado</p><p class="p26" style="margin-top:6px">Caras de 16 a 512 px en la misma pasada</p></div>
</div>
''', 'La pirámide, con los valores de la implementación usada. El punto que baja por el eje representa el camino descendente: el mapa profundo, que sabe qué es una cara, se amplía ×2 y se suma al mapa del nivel inferior a través de una conexión lateral. Así el mapa más fino, P3, que analiza la imagen cada 8 píxeles, también sabe qué es una cara. Cada cuadrado rosa es una de las anclas de ese nivel: 16 y 32 px en P3, 64 y 128 px en P4, 256 y 512 px en P5.',
      'RetinaFace · 0:45–1:30', crumb='RetinaFace', scene='pyramid')

# ================================================================== 6 TransFace
caps = [('Parches y codificador', '144 parches de 9 × 9 px; la autoatención relaciona cada parche con todos los demás'),
        ('Módulo SE', 'Pesa cada parche de 0 a 1 según cuánto aporta a la identidad; la plantilla se calcula con los parches ya ponderados'),
        ('En rosa', 'Clasificación, DPAP y EHSM: solo intervienen durante el entrenamiento')]
cc = ''.join(f'<div class="a" style="--i:{i+3}"><p class="h30">{t}</p><p class="p22" style="margin-top:6px">{b}</p></div>' for i, (t, b) in enumerate(caps))
slide(head('Arquitectura de TransFace', 'TransFace-B es un <i>vision transformer</i> (ViT) entrenado con Glint360K. Recibe la cara alineada y la resume en una plantilla de 512 valores; sus aportaciones, DPAP y EHSM, solo cambian el entrenamiento.') + f'''
<div class="a fade" style="--i:2">{tf_diagram().replace('style="left:96px;top:180px"', 'style="left:96px;top:236px"')}</div>
<div class="abs" style="left:96px;top:700px;width:1408px;display:grid;grid-template-columns:1fr 1.55fr .9fr;gap:40px">{cc}</div>
''', 'Arquitectura, animación basada en la figura 3 del artículo. Los parches se aplanan y una capa lineal los convierte en tokens, a los que se suma su posición. El codificador relaciona todos los tokens entre sí. El módulo SE (Squeeze-and-Excitation) resume cada token en un número y, con dos capas totalmente conectadas y una sigmoide, calcula 144 pesos entre 0 y 1. Cada token se multiplica por su peso y la cabeza final calcula los 512 valores con los tokens ya ponderados: esto ocurre también en el sistema, en cada consulta. Los pesos se calculan para cada imagen, así que cada cara tiene su propio mapa de importancia. Al entrenar, DPAP usa además esos pesos para elegir los siete parches dominantes. Por sí solo, el módulo SE mejora poco el resultado (IJB-C con FAR 10⁻⁶: de 86,14 % a 86,26 % en ViT-S). Lo rosa solo existe al entrenar: la clasificación entre las personas de Glint360K y las dos aportaciones del artículo. En uso, TransFace cuesta lo mismo que un ViT normal.',
      'TransFace · 0:00–0:25', crumb='TransFace-B', scene='dia')

ARCF = r'\[ \mathcal{L} = -\log \frac{e^{\,s\cos(\theta_{y}+m)}}{e^{\,s\cos(\theta_{y}+m)} + \sum_{j\neq y} e^{\,s\cos\theta_{j}}} \]'
slide(head('Entrenamiento con margen angular (ArcFace)', 'Durante el entrenamiento, la red clasifica cada foto entre las 360 000 personas de Glint360K. Después se descarta la clasificación y se conserva el vector de 512 valores.') + f'''
<canvas class="scene a fade" style="--i:2;left:96px;top:250px" id="cvSph" width="600" height="600" aria-label="Hiperesfera con cuatro identidades: los puntos de cada persona pasan de estar dispersos a agruparse alrededor de su dirección"></canvas>
<div class="abs" style="left:760px;top:270px;width:744px">
  <div class="eq a" style="--i:3;text-align:left;font-size:29px">{ARCF}</div>
  <div class="a" style="--i:4;margin-top:20px">{li('m', 'Margen de 0,5 rad (≈ 29°) sumado al ángulo con la persona correcta')}{li('s', 'Escala de 64 que amplifica las diferencias entre aciertos y errores')}</div>
  <p class="p26 a" style="--i:5;margin-top:26px">Para acertar con el margen, la red tiene que agrupar mucho las fotos de cada persona y separarlas de las demás. Por eso basta un umbral sobre el coseno.</p>
  <p class="p22 a" style="--i:6;margin-top:18px">En la esfera, cada color es una persona y cada punto, una foto</p>
</div>
''', 'ArcFace normaliza el vector y los pesos de cada clase, de modo que la puntuación depende solo del ángulo. El margen hace que la foto cuente como si estuviera 0,5 rad más lejos de su persona: no basta con ganar por poco. En la esfera, sin margen las fotos de cada persona se dispersan; con margen se compactan y queda un espacio vacío entre personas.',
      'TransFace · 0:25–0:50', crumb='TransFace-B', scene='sphere')

augs = [('original', 'Original', AUG['aug_original'], ''), ('mixup', 'Mixup', AUG['aug_mixup'], 'bad'), ('cutmix', 'CutMix', AUG['aug_cutmix'], 'bad'),
        ('erasing', 'Erasing', AUG['aug_erasing'], 'bad'), ('dpap', 'DPAP', AUG['aug_dpap'], '')]
ac = ''.join(f'<div class="col l" data-s="{i+1}" style="width:256px"><img class="face" src="img/aug_{k}.png" style="width:256px;height:256px" alt="Cara de Maeb, {t}"><p class="h30" style="margin-top:14px">{t}</p><div style="width:256px">{meter(v, c)}</div><p class="meter-v {"rose" if c else "green"}">{fmt(v)}</p></div>' for i, (k, t, v, c) in enumerate(augs))
slide(head('Aumento de datos y conservación de la identidad', 'Los aumentos habituales mezclan o borran zonas de la cara, y la foto deja de parecerse a la persona. DPAP solo altera la textura de los parches dominantes. Cada valor es la similitud con la foto original según TransFace-B.') + f'''
<div class="dia abs a fade" style="--i:2;left:96px;top:296px;width:1408px;display:flex;justify-content:space-between">{ac}</div>
<p class="p22 abs a" style="--i:3;left:96px;top:800px">Experimento propio con la foto de inscripción de Maeb, que reproduce la figura 1 del artículo</p>
''', 'El problema que motiva TransFace. Mixup mezcla dos caras y la similitud con la original cae a 0,226; CutMix pega los ojos de otra persona (0,381); Erasing tapa una zona con ruido (0,572). Con estos aumentos, la red aprende con fotos que ya no son de la persona indicada. DPAP altera la textura de los siete parches que más pesan y la similitud se mantiene en 0,995.',
      'TransFace · 0:50–1:15', crumb='TransFace-B', scene='dia')

dps = [('maeb', 'Maeb'), ('falete', 'Falete'), ('keanu', 'Keanu Reeves')]
dc = ''.join(f'<div class="col l a" style="--i:{i+4}"><div class="flip" style="width:200px;height:200px"><img src="img/dp_{k}_o.png" alt="{n}, original"><img class="p" src="img/dp_{k}_p.png" alt="{n} tras DPAP"></div><p class="p22" style="margin-top:10px">{n}: <b class="green">{fmt(AUG["dp_"+k])}</b></p></div>' for i, (k, n) in enumerate(dps))
slide(head('DPAP: amplitud y fase', 'La transformada de Fourier separa una imagen en amplitud, que describe la textura y el contraste, y fase, que describe la posición de los bordes y la forma. DPAP mezcla la amplitud de los parches dominantes con la de otra cara y conserva su fase.') + f'''
<p class="flabel a" style="--i:2;left:96px;top:292px;color:var(--primary)">Se cambia la amplitud: el pico se mantiene</p>
<p class="flabel a" style="--i:2;left:96px;top:462px;color:var(--rose-dark)">Se cambia la fase: la forma desaparece</p>
<canvas class="scene a fade" style="--i:2;left:96px;top:290px" id="cvFou" width="820" height="340" aria-label="Señal formada por seis ondas: al cambiar las amplitudes el pico sigue en su sitio; al cambiar las fases desaparece"></canvas>
<div class="abs" style="left:980px;top:292px;width:524px;display:grid;grid-template-columns:1fr 1fr;gap:28px 24px">{dc}
  <p class="p22 a" style="--i:7;align-self:center">Similitud entre la cara original y la alterada, que se alternan</p>
</div>
''', 'Una imagen es una suma de ondas. Arriba se cambian las amplitudes y el pico, que representa un borde, sigue en su sitio; abajo se cambian las fases y la forma desaparece. DPAP aplica el cambio de amplitud a los parches que más pesan: la identidad se conserva (similitud en torno a 0,95 en estas tres caras de la galería, con 15 parches alterados) y el modelo deja de depender solo de esos parches.',
      'TransFace · 1:15–1:40', crumb='TransFace-B', scene='fourier')


EH = r'\[ \eta = 1 + e^{-\gamma \sum_{i} E_i} \]'
top_e = ['7,70', '7,65', '7,83', '7,81', '7,59', '7,71']; bot_e = ['5,82', '5,73', '5,91', '6,33', '6,20', '6,43']
def frow(pref, vals, kind):
    return ''.join(f'<div class="col l" style="width:150px"><img class="face" src="img/f4_{pref}{i}.png" style="width:150px;height:118px;object-fit:cover" alt=""><div style="width:150px">{meter(float(v.replace(",", "."))/8, kind)}</div><p class="p22" style="margin-top:4px"><b>{v}</b></p></div>' for i, v in enumerate(vals))
slide(head('EHSM: más peso a las fotos difíciles', 'EHSM mide la información de cada foto del entrenamiento con la entropía de sus tokens. Cuanto menos información tiene una foto, más pesa en la pérdida.') + f"""
<div class="dia a fade" style="--i:2">
  <div class="abs" data-s="1" style="left:96px;top:250px;width:1408px;display:flex;gap:28px;align-items:flex-start"><div style="width:240px"><p class="h30">Fotos nítidas</p><p class="p22">mucha información</p></div><div style="display:flex;gap:14px">{frow('0', top_e, '')}</div></div>
  <div class="abs" data-s="2" style="left:96px;top:465px;width:1408px;display:flex;gap:28px;align-items:flex-start"><div style="width:240px"><p class="h30 rose">Fotos difíciles</p><p class="p22">borrosas, oscuras o de perfil: poca información</p></div><div style="display:flex;gap:14px">{frow('1', bot_e, 'warn')}</div></div>
  <div class="eq abs" data-s="3" style="left:96px;top:690px;width:440px;text-align:left">{EH}</div>
  <p class="p26 abs" data-s="3" style="left:560px;top:705px;width:944px">Entropía <i>E</i> baja → peso η mayor, hasta el doble. La red también aprende a que todos los parches lleven información.</p>
</div>
""", 'EHSM (Entropy-guided Hard Sample Mining). Animación con las caras y los valores de entropía de la figura 4 del artículo: cada columna es una persona, arriba en una foto nítida (≈ 7,7) y abajo en una foto borrosa, oscura o de perfil (≈ 6). EHSM suma la entropía de los tokens y la convierte en un peso η = 1 + e^(−γ ΣE): una foto con poca información puede pesar hasta el doble en la pérdida. Al minimizar la pérdida, la red también aprende a repartir la información entre todos los parches. Solo actúa durante el entrenamiento. En el artículo, SE + DPAP + EHSM suben la TAR en IJB-C con FAR 10⁻⁶ de 86,14 % a 86,75 % en ViT-S.',
      'TransFace · 1:40–2:00', crumb='TransFace-B', scene='dia')

# ================================================================== evaluación

slide(head('Diseño de la evaluación', 'La evaluación combina tres conjuntos de imágenes: variaciones sintéticas para fijar el umbral, fotografías reales de control y casos de estrés pensados para encontrar los límites del sistema.') + f"""
<div class="abs" style="left:96px;top:270px;width:1408px;display:grid;grid-template-columns:1fr 1fr 1.2fr;gap:56px">
  <div class="a" style="--i:2"><p class="bignum green">600</p><p class="h30" style="margin-top:8px">Calibración sintética</p>
    <p class="p26" style="margin-top:10px">12 variaciones de cada foto de inscripción y 30 625 pares impostores. En 200 particiones, la mitad de evaluación obtuvo un 100 % de acierto en la primera posición</p></div>
  <div class="a" style="--i:3"><p class="bignum green">50</p><p class="h30" style="margin-top:8px">Controles reales</p>
    <p class="p26" style="margin-top:10px">Una foto de cada persona inscrita, distinta de la de inscripción. Se documentan la fuente, el hash y el recorte de cada una</p></div>
  <div class="a" style="--i:4"><p class="bignum green">41</p><p class="h30" style="margin-top:8px">Casos de estrés</p>
    <p class="p26" style="margin-top:10px"><b>10</b> cambios en la persona: edad, gafas, disfraz, prótesis, transición<br><b>11</b> condiciones de captura: calidad, cámara, pose, giro de 90°, varias caras<br><b>16</b> personas no inscritas<br><b>4</b> suplantaciones: gemelos, IA y modelo 3D</p></div>
</div>
<p class="p22 abs a" style="--i:5;left:96px;top:790px;width:1408px">El informe registra las versiones, los umbrales y el SHA-256 del código y de los pesos; <code>make evaluate-images</code> reproduce la evaluación.</p>
""", 'Diseño de la evaluación. La calibración usa variaciones sintéticas de cada foto de inscripción y sirve para fijar el umbral. Los 50 controles son fotos reales de las personas inscritas, tomadas de capturas distintas. Los 41 casos de estrés buscan los límites: cambios en la persona, condiciones de captura difíciles, personas no inscritas y suplantaciones. Un control se excluyó porque la foto inscrita como Jorge Javier Vázquez parece mostrar a Kiko Matamoros.',
      'Evaluación · 0:00–0:30', crumb='Evaluación')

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
<canvas class="abs a fade" style="--i:3;left:96px;top:500px" id="cvMat" width="300" height="340" data-m='{CALM}' aria-label="Matriz de 50 por 50 similitudes de calibración; al aplicar el umbral 0,406 solo queda la diagonal"></canvas>
<div class="eq abs a" style="--i:3;left:480px;top:500px;width:600px;text-align:left">{COSF}</div>
<div class="abs a" style="--i:4;left:480px;top:620px;width:1024px;display:flex;flex-direction:column;gap:22px">
  {li('·', 'El coseno solo mide el ángulo entre plantillas')}
  {li('·', '0,406 queda en medio del hueco vacío')}
  {li('·', 'En la matriz, con el umbral solo queda la diagonal', 'rose')}
</div>
''', 'Pares: 600 genuinos y 30 625 impostores. Es un resultado optimista, porque las variaciones salen de la misma foto; por eso se evaluó también con fotografías reales. El coseno mide solo el ángulo entre plantillas, que es lo que ArcFace enseñó a la red a separar. La matriz se calcula con las plantillas de referencia de la calibración (database/evaluation/reference_templates.npz): cada celda fuera de la diagonal es la similitud más alta entre una plantilla y las 12 variaciones de otra persona, y cada celda de la diagonal, la más baja con sus propias variaciones. Al subir el umbral hasta 0,406 desaparecen todas las celdas salvo la diagonal. La similitud coseno es el producto escalar de las plantillas normalizadas, y depende solo del ángulo entre ellas, que es justo lo que optimiza ArcFace al entrenar. Calibración: el máximo impostor fue 0,267 y el mínimo genuino, 0,544. El umbral 0,406 es el punto medio del intervalo óptimo de la malla de calibración y se usa en verificación e identificación. Este resultado es optimista porque las variaciones comparten la fotografía de inscripción.',
      'Evaluación · 0:30–1:00', crumb='Evaluación', scene='calib')


rowsT = [('Fotos en las que RetinaFace encontró la cara', '49 de 50', '41 de 41', ''), ('Identificaciones correctas de inscritos', '45 de 50', '12 de 17', ''),
         ('Falsos rechazos en capturas comparables', '3 de 48', '5 de 17', ''), ('Falsas aceptaciones entre inscritos', '0 de 2352', '0 de 833', 'hl'),
         ('Fallos de captura (cero o varias caras)', '2', '6', ''), ('Errores técnicos', '0', '0', '')]
tb = ''.join(f'<tr class="{c}"><td>{a}</td><td class="r">{b}</td><td class="r">{d}</td></tr>' for a, b, d, c in rowsT)
slide(head('Resultados con fotografías reales', 'Cada consulta con una única cara pasa por una identificación 1:N y por 50 verificaciones 1:1, con el umbral 0,406 en ambos modos.') + f"""
<div class="abs a" style="--i:2;left:96px;top:240px;width:1408px"><table class="dt big" style="width:100%">
<thead><tr><th style="width:60%">Medida</th><th class="r">Controles</th><th class="r">Casos de estrés</th></tr></thead><tbody>{tb}</tbody></table></div>
<p class="p26 abs a" style="--i:3;left:96px;top:740px;width:1408px">Personas no inscritas: <b class="green">0 falsas identificaciones</b> en 14 capturas y <b class="green">0 falsas aceptaciones</b> en 700 verificaciones</p>
""", 'Resultados de referencia de docs/evaluation.md. En controles, 45 de 50 correctos: tres rechazos por debajo del umbral y dos fallos de captura (una foto sin cara detectada y otra con dos caras). La fila en verde es el resultado más sólido: ninguna falsa aceptación entre inscritos en 3185 verificaciones cruzadas. En los casos de estrés, 32 de 41 cumplen lo esperado; entre los incumplimientos están las cuatro suplantaciones. Las tres fotos de grupo se rechazaron correctamente por tener varias caras.',
      'Evaluación · 1:00–1:30', crumb='Evaluación')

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
        svg.append(f'<circle class="sdot {k}" cx="{px(v):.1f}" cy="{y}" r="11" fill="{fill}" stroke="#fff" stroke-width="2.5"><title>{html.escape(n)}: {fmt(v)}</title></circle>')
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
cards = ''.join(f'<div class="col l a" style="--i:{i+2};width:332px"><div style="display:flex;gap:8px"><img class="face" src="img/{a}.jpg" style="width:162px;height:216px;object-fit:cover" alt="{alts[a]}"><img class="face" src="img/{b}.jpg" style="width:162px;height:216px;object-fit:cover" alt="{alts[b]}"></div><p class="h30" style="margin-top:12px;font-size:26px">{t}</p><div style="width:332px">{meter(s, "bad")}</div><p class="meter-v rose">{fmt(s)}</p></div>' for i, (a, b, t, s) in enumerate(imp))
slide(head('Suplantaciones aceptadas', 'Cuatro consultas se aceptaron como otra identidad inscrita, en verificación y en identificación. En cada pareja, la foto inscrita está a la izquierda y la consulta, a la derecha.') + f'''
<div class="abs" style="left:96px;top:270px;width:1408px;display:flex;justify-content:space-between">{cards}</div>
<div class="abs a" style="--i:6;left:96px;top:700px;width:1408px">
  {li('·', 'Una similitud alta solo acredita parecido facial')}
  {li('·', 'Mitigación: una prueba de vida que compruebe que hay una persona real ante la cámara', 'rose')}
</div>
''', 'Las gemelas Olsen dan 0,887, más que la mayoría de los controles genuinos: para el modelo son prácticamente la misma cara. El retrato generado por IA y el modelo 3D se aceptan como Keanu Reeves porque el sistema compara imágenes sin comprobar la presencia de la persona.',
      'Evaluación · 2:00–2:30', crumb='Evaluación')

rej = [('adam_pearson', 'Adam Pearson', 'Control: sin cara detectada', None), ('segura1991', 'Santiago Segura, 1991', 'Edad', .297), ('gaga_dis', 'Lady Gaga disfrazada', 'Disfraz', .060),
       ('bale_pro', 'Christian Bale en Vice (2018)', 'Caracterización', .319), ('samuel_ojo', 'Samuel L. Jackson con parche', 'Parche en el ojo', .388)]
def rcol(i, k, a, c, sc):
    m = f'<div style="width:256px">{meter(sc, "warn")}</div><p class="meter-v rose">{fmt(sc)}</p>' if sc is not None else '<p class="p22" style="margin-top:12px">RetinaFace no encontró la cara: no se llega a comparar</p>'
    return f'<div class="col l a" style="--i:{i+2};width:256px"><img class="face" src="img/{k}.jpg" style="width:256px;height:300px;object-fit:cover;object-position:50% 25%" alt="{a}"><p class="h30" style="margin-top:12px;font-size:25px">{c}</p>{m}</div>'
ph = ''.join(rcol(i, *r) for i, r in enumerate(rej))
slide(head('Errores con personas inscritas', 'RetinaFace no encontró la cara de un control, Adam Pearson. En los casos de estrés, la similitud con la plantilla propia quedó por debajo de 0,406 por la edad, la caracterización o la oclusión de los ojos.') + f"""
<div class="abs" style="left:96px;top:260px;width:1408px;display:flex;justify-content:space-between">{ph}</div>
<p class="p26 abs a" style="--i:8;left:96px;top:790px">Bajar el umbral recuperaría algunos casos, pero lo acercaría al impostor más parecido: 0,372</p>
""", 'Errores con personas inscritas. Adam Pearson es un control: RetinaFace no detectó ninguna cara en su foto, así que la consulta se cuenta como fallo de captura y no llega a compararse. Es compatible con que su rostro se aparte mucho de las caras con las que se entrenó el detector. En los casos de estrés: Santiago Segura con una foto de 1991; Lady Gaga disfrazada; Christian Bale caracterizado como Dick Cheney en Vice, con mucho más peso; Samuel L. Jackson con un parche en el ojo. Bajar el umbral acercaría el sistema al impostor más parecido, Abdu Rozik como Hasbulla, con 0,372.',
      'Evaluación · 2:30–3:00', crumb='Evaluación')

# ================================================================== evaluación recibida
for n in (1, 2, 3):
    slide(head(f'Vulnerabilidad {n} detectada por el grupo evaluador', '[Descripción breve del ataque y de su resultado]') + f'''
<div class="slot abs a" style="--i:2;left:96px;top:270px;width:640px;height:520px">[Imagen del ataque]</div>
<div class="abs" style="left:800px;top:270px;width:704px">
  <div class="a" style="--i:3"><p class="h30">Ataque</p><p class="p26" style="margin-top:6px;color:var(--outline)">[Imagen o técnica usada]</p></div>
  <div class="a" style="--i:4;margin-top:40px"><p class="h30">Respuesta del sistema</p><p class="p26" style="margin-top:6px;color:var(--outline)">[Decisión y similitud]</p></div>
  <div class="a" style="--i:5;margin-top:40px"><p class="h30">Causa y mitigación</p><p class="p26" style="margin-top:6px;color:var(--outline)">[Causa probable y medida propuesta]</p></div>
</div>
''', f'Vulnerabilidad {n} detectada por el grupo evaluador. Diapositiva por completar.', f'Evaluación recibida · vulnerabilidad {n}', crumb='Evaluación recibida')

slide(head('Conclusiones') + f'''
<div class="abs a" style="--i:1;left:96px;top:200px;width:980px">
  {li('✓', 'RetinaFace localiza la cara y sus cinco puntos; con ellos se alinea la cara que recibe TransFace-B')}
  {li('✓', 'TransFace-B separa identidades: ninguna falsa aceptación entre personas distintas que no sean gemelas')}
  {li('✓', 'Las plantillas se guardan cifradas y autenticadas')}
  {li('✗', 'Sin prueba de vida, se aceptan gemelos, retratos generados por IA y modelos 3D', 'rose')}
  {li('✗', 'Las fotos de inscripción se archivan sin cifrar', 'rose')}
</div>
<div class="a fade" style="--i:2">{pose(1124, 200, 380)}</div>
<p class="a abs" style="--i:3;left:96px;top:740px;font:700 60px/1 var(--display);letter-spacing:-.03em">Preguntas</p>
''', 'Cierre en 15 segundos y turno de preguntas. Mejoras prioritarias: una prueba de vida y el cifrado de las fotos archivadas.', 'Cierre', bare=True)

exec(open(D + 'h_tail.py').read())

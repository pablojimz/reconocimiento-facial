def tf_diagram():
    o = [f'<svg class="dia" id="tfDia" style="left:96px;top:180px" width="1408" height="480" viewBox="0 0 1408 480" aria-label="Arquitectura de TransFace animada: cara, parches, tokens, codificador, módulo SE, plantilla y, solo en entrenamiento, clasificación, DPAP y EHSM">', DEFS]
    o.append('<g data-s="1"><image href="img/alineada_maeb.png" x="0" y="60" width="190" height="190"/>')
    for i in range(1, 12):
        p = 190 / 12 * i
        o.append(f'<line x1="{p:.1f}" y1="60" x2="{p:.1f}" y2="250" stroke="#fff" stroke-opacity=".7"/><line x1="0" y1="{60+p:.1f}" x2="190" y2="{60+p:.1f}" stroke="#fff" stroke-opacity=".7"/>')
    o.append('<text class="t" x="0" y="290">Cara</text></g>')
    o.append('<path data-s="2" class="arw" d="M198 155 L236 155"/>')
    o.append('<g data-s="2">' + ''.join(f'<image href="img/alineada_maeb.png" x="246" y="{66+i*32}" width="28" height="28" preserveAspectRatio="xMidYMid slice"/>' for i in range(6)) + '<text class="t" x="232" y="290">Parches</text></g>')
    o.append('<path data-s="3" class="arw" d="M286 155 L324 155"/>')
    o.append('<g data-s="3">' + ''.join(f'<rect x="334" y="{66+i*32}" width="14" height="26" rx="3" fill="#E0B9B4"/><rect x="350" y="{66+i*32}" width="44" height="26" rx="3" fill="#DCE6DF" stroke="#123624"/>' for i in range(6)) + '<text class="t" x="330" y="290">Tokens</text></g>')
    o.append('<path data-s="4" class="arw" d="M404 155 L440 155"/>')
    o.append('<g data-s="4"><rect x="448" y="60" width="210" height="190" rx="16" fill="#123624"/><text x="470" y="150" style="fill:#fff;font-size:22px;font-weight:700">Codificador</text><text x="470" y="178" style="fill:#E0B9B4;font-size:18px">relaciona todo</text><text x="470" y="200" style="fill:#E0B9B4;font-size:18px">con todo</text></g>')
    o.append('<path data-s="5" class="arw" d="M664 155 L700 155"/>')
    ws = [.9, .3, .55, .2, .75, .4]
    o.append('<g data-s="5">' + ''.join(f'<rect x="708" y="{66+i*32}" width="44" height="26" rx="3" fill="#DCE6DF" stroke="#123624"/><rect x="760" y="{72+i*32}" width="{80*w:.0f}" height="14" rx="3" fill="#E0B9B4"/>' for i, w in enumerate(ws)) + '<text class="t" x="708" y="290">Módulo SE</text></g>')
    o.append('<path data-s="6" class="arw" d="M850 155 L886 155"/>')
    o.append('<g data-s="6"><rect x="894" y="60" width="40" height="190" rx="8" fill="#DCE6DF" stroke="#123624"/>' + ''.join(f'<rect x="900" y="{68+i*10:.0f}" width="{8+(i*37%17)*1.3:.0f}" height="6" fill="#123624"/>' for i in range(18)) + '<text class="t" x="880" y="290">Plantilla</text></g>')
    o.append('<path data-s="7" class="arw r" d="M942 155 L1010 155"/>')
    o.append('<g data-s="7"><rect x="1018" y="100" width="210" height="110" rx="14" fill="#fff" stroke="#8E5A53" stroke-dasharray="6 5" stroke-width="2.4"/><text class="t" x="1036" y="148">Clasificación</text><text class="ts" x="1036" y="176">360 000 personas</text></g>')
    o.append('<g data-s="8"><rect x="0" y="340" width="520" height="110" rx="16" fill="#F6E9E7"/><text class="t" x="24" y="384">DPAP</text><text class="ts" x="24" y="416">altera los parches que más pesan</text></g>')
    o.append('<path data-s="8" class="arw r" d="M95 336 L95 262"/>')
    o.append('<g data-s="8"><rect x="720" y="340" width="520" height="110" rx="16" fill="#F6E9E7"/><text class="t" x="744" y="384">EHSM</text><text class="ts" x="744" y="416">da más peso a las caras difíciles</text></g>')
    o.append('<path data-s="8" class="arw r" d="M780 300 L800 336"/><path data-s="8" class="arw r" d="M1180 336 L1150 218"/>')
    o.append('<text data-s="8" class="ts" x="1260" y="400" style="fill:#8E5A53;font-weight:700">en rosa:</text><text data-s="8" class="ts" x="1260" y="424" style="fill:#8E5A53;font-weight:700">solo al entrenar</text>')
    o.append('</svg>')
    return ''.join(o)


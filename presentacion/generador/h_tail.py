page = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Reconocimiento facial con RetinaFace y TransFace-B, Grupo Maeb</title>
<link rel="stylesheet" href="vendor/katex/katex.min.css">
<link rel="stylesheet" href="deck.css">
<script src="vendor/katex/katex.min.js"></script>
<script src="vendor/katex/auto-render.min.js"></script>
</head>
<body class="bare">
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{DEFS}</svg>
<div id="stage">
  <div id="portal"></div>

{chr(10).join(S)}

  <div id="progress"></div>
  <div id="counter"></div>
</div>
<div id="notes"></div>
<script src="deck.js"></script>
</body>
</html>
'''
import re
page = re.sub(r'rx="(\d+(?:\.\d+)?)"', lambda m: f'rx="{min(float(m.group(1)), 3):g}"', page)
open(OUT, 'w').write(page)
print(len(S), 'diapositivas', len(page), 'bytes')

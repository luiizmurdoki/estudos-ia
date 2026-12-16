"""Copia os dois Atlas para o site e acrescenta o link "Meus estudos".
Uso: python3 atualizar.py   (depois: git add -A && git commit && git push)"""
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = {
    'pos/index.html': os.path.join(AQUI, '..', 'MBA - Intelegencia Artificial', '_Estudo Visual', 'atlas-pos-ia.html'),
    'pratica/index.html': os.path.join(AQUI, '..', 'IA na Prática', 'atlas-ia-pratica.html'),
}
NAV = '<nav class="crumbs" id="crumbs" aria-label="Você está em"></nav>'
LINK = NAV + '\n  <a href="../" style="margin-left:auto;font-size:14px;color:var(--ink-2);text-decoration:none">← Meus estudos</a>'
for destino, origem in FONTES.items():
    s = open(origem, encoding='utf-8').read()
    assert s.startswith('<!DOCTYPE html>') and s.count(NAV) == 1, origem
    os.makedirs(os.path.join(AQUI, os.path.dirname(destino)), exist_ok=True)
    open(os.path.join(AQUI, destino), 'w', encoding='utf-8').write(s.replace(NAV, LINK, 1))
    print('ok', destino)

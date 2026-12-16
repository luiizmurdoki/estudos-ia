"""Atualiza o site a partir dos dois Atlas.

1. Copia cada Atlas para pos/ e pratica/ e acrescenta o link "← Meus estudos".
2. Lê as disciplinas e aulas de cada Atlas (rodando o próprio JavaScript dele
   no motor do macOS) e monta a página inicial a partir de inicio.modelo.html.

Uso: python3 atualizar.py   (depois: git add -A && git commit && git push)
"""
import json, os, subprocess, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = {
    'pos': os.path.join(AQUI, '..', 'MBA - Intelegencia Artificial', '_Estudo Visual', 'atlas-pos-ia.html'),
    'pratica': os.path.join(AQUI, '..', 'IA na Prática', 'atlas-ia-pratica.html'),
}
NAV = '<nav class="crumbs" id="crumbs" aria-label="Você está em"></nav>'
LINK = NAV + '\n  <a href="../" style="margin-left:auto;font-size:14px;color:var(--ink-2);text-decoration:none">← Meus estudos</a>'

# Um "navegador de mentira": só o bastante pro script do Atlas carregar sem tela.
FALSO = """
var el = function(){ return { innerHTML:'', textContent:'', style:{}, dataset:{}, classList:{toggle:function(){},add:function(){}},
  addEventListener:function(){}, appendChild:function(){}, querySelector:function(){return el()}, querySelectorAll:function(){return []}, scrollIntoView:function(){} }; };
var document = { querySelector:function(){ return el(); }, querySelectorAll:function(){return []}, documentElement:{}, title:'', createElement:el };
var window = { addEventListener:function(){}, scrollTo:function(){} };
var localStorage = { getItem:function(){return null}, setItem:function(){} };
var location = { hash:'#inicio' }; var history = { replaceState:function(){} };
function getComputedStyle(){ return { getPropertyValue:function(){return '#000'} }; }
function matchMedia(){ return { matches:true }; }
var setInterval=function(){return 1}, clearInterval=function(){};
"""
EXPORTA = """
;JSON.stringify(DISC.map(function(d){ return { id:d.id, n:d.n, sem:d.sem, cor:d.cor, status:d.status, nome:d.nome, curto:d.curto,
  resumo:d.resumo, aulas:(d.aulas||[]).map(function(a){ return { id:a.id || null, t:a.t }; }) }; }));
"""

def disciplinas(html):
    js = html[html.rfind('<script>') + 8: html.rfind('</script>')]
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write(FALSO + js + EXPORTA)
        caminho = f.name
    try:
        rodar = ("ObjC.import('Foundation');"
                 f"eval(ObjC.unwrap($.NSString.stringWithContentsOfFileEncodingError({json.dumps(caminho)},$.NSUTF8StringEncoding,null)))")
        saida = subprocess.run(['osascript', '-l', 'JavaScript', '-e', rodar], capture_output=True, text=True, check=True).stdout
    finally:
        os.remove(caminho)
    return json.loads(saida)

dados = {}
for pasta, origem in FONTES.items():
    s = open(origem, encoding='utf-8').read()
    assert s.startswith('<!DOCTYPE html>') and s.count(NAV) == 1, origem
    os.makedirs(os.path.join(AQUI, pasta), exist_ok=True)
    open(os.path.join(AQUI, pasta, 'index.html'), 'w', encoding='utf-8').write(s.replace(NAV, LINK, 1))
    dados[pasta] = disciplinas(s)
    prontas = [d for d in dados[pasta] if d['status'] == 'pronto']
    print(f'ok {pasta}/index.html: {len(dados[pasta])} disciplinas, {len(prontas)} prontas, {sum(len(d["aulas"]) for d in prontas)} aulas prontas')

modelo = open(os.path.join(AQUI, 'inicio.modelo.html'), encoding='utf-8').read()
assert modelo.count('/*DADOS*/null/*FIM*/') == 1
inicio = modelo.replace('/*DADOS*/null/*FIM*/', json.dumps(dados, ensure_ascii=False).replace('</', '<\\/'))
open(os.path.join(AQUI, 'index.html'), 'w', encoding='utf-8').write(inicio)
print('ok index.html (página inicial)')

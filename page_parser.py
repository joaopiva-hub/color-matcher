"""Extrai titulo e filamentos (cor/tipo/gramas) do HTML de uma pagina de modelo."""
import html as htmllib
import json
import re

# lista do perfil completo vem logo apos "weight":N, ; as de cada placa ficam em partitions (com "id")
_FIL = re.compile(r'"weight":[\d.]+,"filaments":(?=\[)')
_DEC = json.JSONDecoder()
_TITLE = re.compile(r'<title>(.*?)</title>', re.S)

def parse_model_page(raw):
    text = raw.replace('\\"', '"')  # payload RSC vem com aspas escapadas
    m = _TITLE.search(raw)
    title = htmllib.unescape(m.group(1)).split(' - Free 3D')[0].strip() if m else ''
    profiles, seen = [], set()
    for fm in _FIL.finditer(text):
        try:
            fil, _ = _DEC.raw_decode(text, fm.end())
        except ValueError:
            continue
        fil = [{'type': f.get('type', ''), 'color': f['color'], 'used_g': f.get('used_g', 0)}
               for f in fil if isinstance(f, dict) and re.fullmatch(r'#[0-9A-Fa-f]{6}', f.get('color', ''))]
        key = json.dumps(fil, sort_keys=True)
        if fil and key not in seen:
            seen.add(key)
            profiles.append(fil)
    return {'title': title, 'profiles': profiles}

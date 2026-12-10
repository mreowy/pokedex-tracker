"""Hojas de sprites propias de cada juego (img/sprites/*.webp) y su índice en data/pokedex.json.
Builds one sprite sheet per game (img/sprites/*.webp) and indexes them in data/pokedex.json.

Uso / usage:  python tools/sprites.py     (necesita / needs: data/pokedex.json, data/info.json, SPRITES, POKEAPI)
Si falta un sprite, la web usa img/sprites.png / The page falls back to img/sprites.png for missing sprites.
"""
import csv, json, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get('SPRITES', os.path.join(ROOT, 'vendor/sprites')) + '/sprites/pokemon/versions/generation-'
POKEMON = os.environ.get('POKEAPI', os.path.join(ROOT, 'vendor/pokeapi')) + '/data/v2/csv/pokemon.csv'
OUT = os.path.join(ROOT, 'img/sprites')
COLS = 32
GENMAX = [0, 151, 251, 386, 493, 649, 721, 809, 905, 1025]

BDSP, SV = 'viii/brilliant-diamond-shining-pearl/icons', 'ix/scarlet-violet/icons'
# clave: juegos, carpetas (por orden de preferencia), celda, ampliación, forma regional
# key: games, folders (in order of preference), cell, upscale, regional form
SETS = {
  'rb': (['rojo', 'azul'], ['i/red-blue/transparent'], 60, 2, None),
  'y': (['amarillo'], ['i/yellow/transparent'], 60, 2, None),
  'g': (['oro'], ['ii/gold/transparent'], 60, 2, None),
  's': (['plata'], ['ii/silver/transparent'], 60, 2, None),
  'c': (['cristal'], ['ii/crystal/transparent'], 60, 2, None),
  'rs': (['rubi', 'zafiro'], ['iii/ruby-sapphire'], 64, 2, None),
  'frlg': (['rojofuego', 'verdehoja'], ['iii/firered-leafgreen'], 64, 2, None),
  'e': (['esmeralda'], ['iii/emerald'], 64, 2, None),
  'dp': (['diamante', 'perla'], ['iv/diamond-pearl'], 80, 2, None),
  'pt': (['platino'], ['iv/platinum'], 80, 2, None),
  'hgss': (['heartgold', 'soulsilver'], ['iv/heartgold-soulsilver'], 80, 2, None),
  'bw': (['negro', 'blanco', 'negro2', 'blanco2'], ['v/black-white'], 96, 1, None),
  'xy': (['x', 'y'], ['vi/x-y'], 120, 0, None),
  'oras': (['rubiomega', 'zafiroalfa'], ['vi/omega-ruby-alpha-sapphire'], 120, 0, None),
  'sm': (['sol', 'luna', 'ultrasol', 'ultraluna'], ['vii/ultra-sun-ultra-moon'], 120, 0, None),
  'lgpe': (['letsgopikachu', 'letsgoeevee'], ['vii/lets-go-pikachu-lets-go-eevee'], 120, 0, None),
  'swsh': (['espada', 'escudo'], ['viii/sword-shield/icons'], 60, 2, None),
  'bdsp': (['diamantebrillante', 'perlareluciente'], [BDSP], 120, 0, None),
  # los iconos de LA y Z-A son primeros planos: su silueta no se reconoce / LA and Z-A icons are close-ups, useless as silhouettes
  'la': (['leyendasarceus'], [BDSP, SV], 120, 0, 'hisui'),
  'sv': (['escarlata', 'purpura'], [SV], 120, 0, None),
  'za': (['leyendasza'], [SV, BDSP, 'vi/omega-ruby-alpha-sapphire', 'vii/ultra-sun-ultra-moon'], 120, 0, None),
}

def main():
    path = os.path.join(ROOT, 'data/pokedex.json')
    D = json.load(open(path, encoding='utf-8'))
    parent = {i + 1: s[3] for i, s in enumerate(json.load(open(os.path.join(ROOT, 'data/info.json'), encoding='utf-8'))['sp'])}
    games = {g['k']: g for g in D['games']}
    forms = {}
    for r in csv.DictReader(open(POKEMON, encoding='utf-8')):
        if r['is_default'] == '0': forms.setdefault(int(r['species_id']), []).append((r['id'], r['identifier']))
    os.makedirs(OUT, exist_ok=True)

    def needed(g):
        ids = set(range(1, g['nat'] + 1)).union(*(D['dexes'][str(d)]['e'] for d in g['d']))
        def root(i):
            while parent[i]: i = parent[i]
            return i
        roots = {root(i) for i in ids}                     # líneas evolutivas completas / whole evolution lines
        return ids | {i for i in parent if i <= GENMAX[g['g']] and root(i) in roots}

    def find(i, folders, region):
        if region:                                          # solo si la especie de ese juego es la regional
            own = [p for p, n in forms.get(i, []) if n.endswith('-' + region)]
            for pid in own:
                for f in folders[::-1]:
                    if os.path.exists(p := f'{BASE}{f}/{pid}.png'): return p
        for f in folders:
            for ext in ('png', 'gif'):
                if os.path.exists(p := f'{BASE}{f}/{i}.{ext}'): return p

    D['sets'] = {}
    for key, (ks, folders, cell, up, region) in SETS.items():
        ids = sorted(set().union(*(needed(games[k]) for k in ks)))
        found = [(i, p) for i in ids if (p := find(i, folders, region))]
        big = cell * (up or 1)
        sheet = Image.new('RGBA', (COLS * big, -(-len(found) // COLS) * big))
        for n, (i, p) in enumerate(found):
            im = Image.open(p).convert('RGBA'); im = im.crop(im.getbbox())
            if up: im = im.resize((im.width * up, im.height * up), Image.Resampling.NEAREST)
            if max(im.size) > big: im.thumbnail((big, big), Image.Resampling.LANCZOS)
            sheet.paste(im, (n % COLS * big + (big - im.width) // 2, n // COLS * big + (big - im.height) // 2))
        out = os.path.join(OUT, key + '.webp')
        sheet.save(out, method=6, **(dict(lossless=True, quality=100) if up else dict(quality=84, alpha_quality=90)))
        have = [i for i, _ in found]
        D['sets'][key] = dict(smooth=int(not up), **({'n': len(have)} if have == list(range(1, len(have) + 1)) else {'ids': have}))
        for k in ks: games[k]['s'] = key
        print(f'{key:5} {len(have):4} sprites  {os.path.getsize(out) // 1024:5} KB  faltan/missing: {sorted(set(ids) - set(have))}')
    json.dump(D, open(path, 'w', encoding='utf-8', newline=''), ensure_ascii=False, separators=(',', ':'))

if __name__ == '__main__': main()

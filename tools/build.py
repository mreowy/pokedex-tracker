"""Genera todos los datos de la web a partir de las fuentes originales.
Builds every data file the page uses from the original sources.

Fuentes / sources (clónalas en ./vendor o pasa las rutas por variables de entorno):
  POKEAPI   -> https://github.com/PokeAPI/pokeapi          (data/v2/csv)
  SPRITES   -> https://github.com/PokeAPI/sprites          (sprites/pokemon/*.png)
  FIRERED   -> https://github.com/pret/pokefirered         (data/maps, src/data/wild_encounters.json)

Uso / usage:  python tools/build.py
"""
import csv, json, os, re, sys, collections
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from places_es import by_slug as es_place, suffix as es_suffix

POKEAPI = os.environ.get('POKEAPI', os.path.join(ROOT, 'vendor/pokeapi')) + '/data/v2/csv/'
SPRITES = os.environ.get('SPRITES', os.path.join(ROOT, 'vendor/sprites')) + '/sprites/pokemon/'
FIRERED = os.environ.get('FIRERED', os.path.join(ROOT, 'vendor/pokefirered')) + '/'
OUT = os.path.join(ROOT, 'data') + '/'
os.makedirs(OUT + 'how', exist_ok=True); os.makedirs(OUT + 'zones', exist_ok=True); os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
ES, EN = '7', '9'
LANGS = ('es', 'en')

def R(f): return list(csv.DictReader(open(POKEAPI + f + '.csv', encoding='utf-8')))
def names(f, key, col='name'):
    """{lang: {id: text}} con respaldo en inglés / falls back to English."""
    out = {'es': {}, 'en': {}}
    for r in R(f):
        if r['local_language_id'] == ES: out['es'][r[key]] = r[col]
        if r['local_language_id'] == EN: out['en'][r[key]] = r[col]
    for k, v in out['en'].items(): out['es'].setdefault(k, v)
    return out
def dump(obj, path):
    json.dump(obj, open(OUT + path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

items = names('item_names', 'item_id'); moves = names('move_names', 'move_id'); types = names('type_names', 'type_id')
spn = names('pokemon_species_names', 'pokemon_species_id'); genus = names('pokemon_species_names', 'pokemon_species_id', 'genus')
species = {int(r['id']): r for r in R('pokemon_species')}
pokemon = {r['id']: r for r in R('pokemon')}
N = 1025

# ---------------------------------------------------------------- juegos / games
dexnum = collections.defaultdict(list)
for r in R('pokemon_dex_numbers'): dexnum[int(r['pokedex_id'])].append((int(r['pokedex_number']), int(r['species_id'])))
dex_en = {int(r['pokedex_id']): r['name'] for r in R('pokedex_prose') if r['local_language_id'] == EN}
DEX_ES = {2: 'Kanto', 3: 'Johto', 4: 'Hoenn', 5: 'Sinnoh', 6: 'Sinnoh', 7: 'Johto', 8: 'Teselia', 9: 'Teselia', 12: 'Kalos Centro',
  13: 'Kalos Costa', 14: 'Kalos Montaña', 15: 'Hoenn', 16: 'Alola', 21: 'Alola', 26: 'Kanto', 27: 'Galar', 28: 'Isla de la Armadura',
  29: 'Nieves de la Corona', 30: 'Hisui', 31: 'Paldea', 32: 'Kitakami', 33: 'Arándano', 34: 'Luminalia', 35: 'Hiperespacio'}
def dex_en_name(i): return re.sub(r'^(Original|Updated|Extended|New|Let’s Go) ', '', dex_en[i])
# clave, ES, EN, gen, pokédex, tamaño Nacional, color, grupo de versión, versiones PokéAPI, versión hermana
G = [
 ('rojo', 'Rojo', 'Red', 1, [2], 0, '#e8505b', '1', [1], 'azul'), ('azul', 'Azul', 'Blue', 1, [2], 0, '#4a7fd4', '1', [2], 'rojo'),
 ('amarillo', 'Amarillo', 'Yellow', 1, [2], 0, '#f2c230', '2', [3], None),
 ('oro', 'Oro', 'Gold', 2, [3], 0, '#d6a73c', '3', [4], 'plata'), ('plata', 'Plata', 'Silver', 2, [3], 0, '#9aa3b5', '3', [5], 'oro'),
 ('cristal', 'Cristal', 'Crystal', 2, [3], 0, '#5fc3d6', '4', [6], None),
 ('rubi', 'Rubí', 'Ruby', 3, [4], 386, '#d23c5a', '5', [7], 'zafiro'), ('zafiro', 'Zafiro', 'Sapphire', 3, [4], 386, '#3a5fc8', '5', [8], 'rubi'),
 ('rojofuego', 'Rojo Fuego', 'FireRed', 3, [2], 386, '#ef6a3a', '7', [10], 'verdehoja'),
 ('verdehoja', 'Verde Hoja', 'LeafGreen', 3, [2], 386, '#5fb85a', '7', [11], 'rojofuego'),
 ('esmeralda', 'Esmeralda', 'Emerald', 3, [4], 386, '#2fae7a', '6', [9], None),
 ('diamante', 'Diamante', 'Diamond', 4, [5], 493, '#6f9fd8', '8', [12], 'perla'), ('perla', 'Perla', 'Pearl', 4, [5], 493, '#e09ac0', '8', [13], 'diamante'),
 ('platino', 'Platino', 'Platinum', 4, [6], 493, '#8e8a9c', '9', [14], None),
 ('heartgold', 'Oro HeartGold', 'HeartGold', 4, [7], 493, '#d8a93a', '10', [15], 'soulsilver'),
 ('soulsilver', 'Plata SoulSilver', 'SoulSilver', 4, [7], 493, '#a2adc0', '10', [16], 'heartgold'),
 ('negro', 'Negro', 'Black', 5, [8], 649, '#4a4a55', '11', [17], 'blanco'), ('blanco', 'Blanco', 'White', 5, [8], 649, '#b9b4ae', '11', [18], 'negro'),
 ('negro2', 'Negro 2', 'Black 2', 5, [9], 649, '#3d4a66', '14', [21], 'blanco2'), ('blanco2', 'Blanco 2', 'White 2', 5, [9], 649, '#c9a6a6', '14', [22], 'negro2'),
 ('x', 'X', 'X', 6, [12, 13, 14], 721, '#3f6fd1', '15', [23], 'y'), ('y', 'Y', 'Y', 6, [12, 13, 14], 721, '#d64a5a', '15', [24], 'x'),
 ('rubiomega', 'Rubí Omega', 'Omega Ruby', 6, [15], 721, '#c8324b', '16', [25], 'zafiroalfa'),
 ('zafiroalfa', 'Zafiro Alfa', 'Alpha Sapphire', 6, [15], 721, '#3550b8', '16', [26], 'rubiomega'),
 ('sol', 'Sol', 'Sun', 7, [16], 802, '#f29a38', '17', [27], 'luna'), ('luna', 'Luna', 'Moon', 7, [16], 802, '#6c5cc4', '17', [28], 'sol'),
 ('ultrasol', 'Ultrasol', 'Ultra Sun', 7, [21], 807, '#ee7a2c', '18', [29], 'ultraluna'),
 ('ultraluna', 'Ultraluna', 'Ultra Moon', 7, [21], 807, '#5a4cc0', '18', [30], 'ultrasol'),
 ('letsgopikachu', 'Let’s Go, Pikachu!', 'Let’s Go, Pikachu!', 7, [26], 0, '#f2c230', '19', [31], 'letsgoeevee'),
 ('letsgoeevee', 'Let’s Go, Eevee!', 'Let’s Go, Eevee!', 7, [26], 0, '#c98a4e', '19', [32], 'letsgopikachu'),
 ('espada', 'Espada', 'Sword', 8, [27, 28, 29], 0, '#3f8fd6', '22', [33, 35, 36], 'escudo'),
 ('escudo', 'Escudo', 'Shield', 8, [27, 28, 29], 0, '#d6405a', '22', [34, 50, 51], 'espada'),
 ('diamantebrillante', 'Diamante Brillante', 'Brilliant Diamond', 8, [5], 493, '#5a8fd8', '23', [], 'perlareluciente'),
 ('perlareluciente', 'Perla Reluciente', 'Shining Pearl', 8, [5], 493, '#e28ab8', '23', [], 'diamantebrillante'),
 ('leyendasarceus', 'Leyendas: Arceus', 'Legends: Arceus', 8, [30], 0, '#c9a24a', '24', [], None),
 ('escarlata', 'Escarlata', 'Scarlet', 9, [31, 32, 33], 0, '#e0503c', '27', [], 'purpura'),
 ('purpura', 'Púrpura', 'Violet', 9, [31, 32, 33], 0, '#8a4cc8', '27', [], 'escarlata'),
 ('leyendasza', 'Leyendas: Z-A', 'Legends: Z-A', 9, [34, 35], 0, '#46b08c', '31', [], None)]
games = [dict(k=k, n={'es': es, 'en': en}, g=g, d=d, nat=nat, c=c) for k, es, en, g, d, nat, c, *_ in G]
used = {x for g in games for x in g['d']}
dexes = {i: dict(n={'es': DEX_ES[i], 'en': dex_en_name(i)}, e=[s for _, s in sorted(dexnum[i])], num=[n for n, _ in sorted(dexnum[i])]) for i in used}
dump(dict(names={l: [spn[l][str(i)] for i in range(1, N + 1)] for l in LANGS}, games=games, dexes=dexes, cols=32, cell=96), 'pokedex.json')

# ---------------------------------------------------------------- sprites
CELL, COLS = 96, 32
sheet = Image.new('RGBA', (COLS * CELL, ((N + COLS - 1) // COLS) * CELL), (0, 0, 0, 0))
for i in range(1, N + 1):
    im = Image.open(f'{SPRITES}{i}.png').convert('RGBA'); im = im.crop(im.getbbox()); w, h = im.size
    sheet.paste(im, (((i - 1) % COLS) * CELL + (CELL - w) // 2, ((i - 1) // COLS) * CELL + (CELL - h) // 2), im)
sheet.quantize(colors=256, method=Image.Quantize.FASTOCTREE).save(os.path.join(ROOT, 'img/sprites.png'), optimize=True)

# ---------------------------------------------------------------- especies / species
ptypes = collections.defaultdict(list)
for r in R('pokemon_types'): ptypes[r['pokemon_id']].append((int(r['slot']), int(r['type_id'])))
default = {p['species_id']: p for p in pokemon.values() if p['is_default'] == '1'}
sp = []
for i in range(1, N + 1):
    p = default[str(i)]
    sp.append([[t for _, t in sorted(ptypes[p['id']])], int(p['height']), int(p['weight']), int(species[i]['evolves_from_species_id'] or 0)])
dump(dict(sp=sp, genus={l: [genus[l].get(str(i), '') for i in range(1, N + 1)] for l in LANGS},
          types={l: {k: v for k, v in types[l].items() if int(k) < 20} for l in LANGS}), 'info.json')

# ---------------------------------------------------------------- lugares / places
locs = {r['id']: r for r in R('locations')}
loc = names('location_names', 'location_id')
areas = {r['id']: r for r in R('location_areas')}
def place(lid, lang):
    ident = locs[lid]['identifier']
    if lang == 'es':
        n = es_place(ident)
        if n: return n
    n = loc[lang].get(lid) or loc['en'].get(lid) or ident.replace('-', ' ').title()
    m = re.match(r'^(?:Sea )?Route (\d+)$', n)
    if m: return ('Ruta ' if lang == 'es' else 'Route ') + m.group(1)
    return n
def area(aid, lang):
    a = areas[aid]; lid = a['location_id']; base = place(lid, lang)
    li = locs[lid]['identifier']; ai = a['identifier'] or ''
    suf = ai[len(li):].strip('-') if ai.startswith(li) else ai
    if not suf or suf in ('area', 'main'): return base
    if re.fullmatch(r'b?\d+f', suf): return f'{base} {suf.upper()}'
    m = re.match(r'(north|south|east|west)-towards-', suf)
    if m: suf = m.group(1)
    m = re.match(r'max-den-(\w+)$', suf)
    if m: return f"{base} ({'guarida' if lang == 'es' else 'den'} {m.group(1).upper()})"
    if lang == 'es':
        suf = {'celadon-mansion': 'Mansión Azulona', 'prize-corner': 'zona de premios', 'game-corner': 'casino'}.get(suf, suf)
        return f"{base} ({es_suffix(suf.replace('-', ' '))})"
    return f"{base} ({suf.replace('-', ' ')})"

# ---------------------------------------------------------------- métodos y condiciones / methods & conditions
METHOD_ES = {'1': 'Hierba / cueva', '2': 'Caña vieja', '3': 'Caña buena', '4': 'Supercaña', '5': 'Surf', '6': 'Golpe roca', '7': 'Cabezazo',
 '8': 'Hierba alta oscura', '9': 'Hierba que se mueve', '10': 'Nube de polvo', '11': 'Sombra en el puente', '12': 'Pesca en zona oscura',
 '13': 'Surf en zona oscura', '14': 'Flores amarillas', '15': 'Flores moradas', '16': 'Flores rojas', '17': 'Terreno abrupto',
 '18': 'Regalo', '19': 'Huevo de regalo', '20': 'Encuentro fijo', '21': 'Tocar la Poké Flauta', '22': 'Cabezazo (árbol raro)',
 '23': 'Cabezazo', '24': 'Cabezazo (árbol frecuente)', '25': 'Regadera sobre Sudowoodo', '26': 'Regadera sobre Sudowoodo',
 '27': 'Buceo en algas', '28': 'En la hierba', '29': 'En el agua', '30': 'Usar el Detector Devon', '31': 'Pesca en la casilla de Feebas',
 '32': 'Escaneo Isla', '33': 'Combate SOS', '34': 'Pesca en burbujas', '35': 'Árbol de bayas', '36': 'Intercambio con un PNJ',
 '37': 'Combate SOS en burbujas', '38': 'Por el mapa', '39': 'Surf por el mapa', '40': 'Volando por el cielo',
 '41': 'Aparición rara (hierba, con Incienso o combo)', '42': 'Aparición rara (cielo, con Incienso o combo)', '43': 'Aparición rara (agua, con Incienso o combo)',
 '44': 'Al encontrar 5 Pokémon seguidos', '54': 'Claro oculto', '55': 'Árbol de miel', '56': 'Sale del suelo o del pantano',
 '57': 'Aparición especial fija', '58': 'Aparición especial fija en el agua', '59': 'Te persigue al entrar al agua',
 '60': 'Aventura Dinamax', '61': 'Incursión Dinamax', '62': 'Emboscada desde una papelera', '63': 'Emboscada desde un arbusto',
 '64': 'Emboscada desde el techo', '65': 'Emboscada desde el suelo', '66': 'Emboscada desde el cielo'}
METHOD_EN = {'1': 'Grass / cave', '2': 'Old Rod', '3': 'Good Rod', '4': 'Super Rod', '5': 'Surf', '6': 'Rock Smash', '7': 'Headbutt',
 '8': 'Dark tall grass', '9': 'Rustling grass', '10': 'Dust cloud', '11': 'Bridge shadow', '12': 'Fishing in dark spot',
 '13': 'Surfing in dark spot', '14': 'Yellow flowers', '15': 'Purple flowers', '16': 'Red flowers', '17': 'Rough terrain',
 '18': 'Gift', '19': 'Gift egg', '20': 'Static encounter', '21': 'Play the Poké Flute', '22': 'Headbutt (rare tree)',
 '23': 'Headbutt', '24': 'Headbutt (common tree)', '25': 'Squirt Bottle on Sudowoodo', '26': 'Wailmer Pail on Sudowoodo',
 '27': 'Diving in seaweed', '28': 'In the grass', '29': 'In the water', '30': 'Use the Devon Scope', '31': 'Fishing on a Feebas tile',
 '32': 'Island Scan', '33': 'SOS battle', '34': 'Fishing in bubbles', '35': 'Berry tree', '36': 'NPC trade',
 '37': 'SOS battle in bubbles', '38': 'Roaming the overworld', '39': 'Surfing in the overworld', '40': 'Flying in the sky',
 '41': 'Rare spawn (grass, with Incense or combo)', '42': 'Rare spawn (sky, with Incense or combo)', '43': 'Rare spawn (water, with Incense or combo)',
 '44': 'After 5 encounters in a row', '54': 'Hidden grotto', '55': 'Honey tree', '56': 'Pops out of the ground or swamp',
 '57': 'Special fixed spawn', '58': 'Special fixed spawn on water', '59': 'Chases you when you enter the water',
 '60': 'Dynamax Adventure', '61': 'Max Raid Battle', '62': 'Ambush from a trash can', '63': 'Ambush from a bush',
 '64': 'Ambush from the ceiling', '65': 'Ambush from the ground', '66': 'Ambush from the sky'}
NOPCT = {'18', '19', '20', '21', '25', '26', '30', '36'}
cvals = {r['id']: r['identifier'] for r in R('encounter_condition_values')}
cond_en = {r['encounter_condition_value_id']: r['name'] for r in R('encounter_condition_value_prose') if r['local_language_id'] == EN}
DROP = re.compile(r'(swarm-no|radar-off|radio-off|slot2-none|story-progress-before|weather-normal|max-den-rarity-common|max-den-rating|'
                  r'johto-safari-blocks-inactive|headbutt-tree-common|bug-catching-contest-no|great-marsh-daily-slot-none)')
COND_ES = {'time-morning': 'mañana', 'time-day': 'día', 'time-night': 'noche', 'season-spring': 'primavera', 'season-summer': 'verano',
  'season-autumn': 'otoño', 'season-winter': 'invierno', 'swarm-yes': 'enjambre', 'radar-on': 'con Pokéradar',
  'radio-hoenn': 'radio de Hoenn', 'radio-sinnoh': 'radio de Sinnoh', 'story-progress-hall-of-fame': 'tras la Liga',
  'story-progress-national-dex': 'con la Pokédex Nacional', 'headbutt-tree-rare': 'árbol raro', 'headbutt-tree-secret': 'árbol secreto',
  'bug-catching-contest-yes': 'Concurso de Bichos', 'weather-overcast': 'nublado', 'weather-intense-sun': 'sol intenso',
  'weather-fog': 'niebla', 'weather-thunderstorm': 'tormenta', 'weather-raining': 'lluvia', 'weather-sandstorm': 'tormenta de arena',
  'weather-snowing': 'nieve', 'weather-snowstorm': 'ventisca', 'max-den-rarity-rare': 'guarida morada', 'max-den-rarity-special': 'guarida especial',
  'other-caught-articuno': 'tras capturar a Articuno', 'other-caught-zapdos': 'tras capturar a Zapdos', 'other-caught-moltres': 'tras capturar a Moltres',
  'item-helix-fossil': 'con el Fósil Hélix', 'item-dome-fossil': 'con el Fósil Domo', 'item-old-amber': 'con el Ámbar Viejo', 'item-root-fossil': 'con el Fósil Raíz',
  'story-progress-awakened-beasts': 'tras despertar a las bestias'}
SLOT2 = {'ruby': ('Rubí', 'Ruby'), 'sapphire': ('Zafiro', 'Sapphire'), 'emerald': ('Esmeralda', 'Emerald'), 'firered': ('Rojo Fuego', 'FireRed'), 'leafgreen': ('Verde Hoja', 'LeafGreen')}
DAYS = {'monday': 'lunes', 'tuesday': 'martes', 'wednesday': 'miércoles', 'thursday': 'jueves', 'friday': 'viernes', 'saturday': 'sábado', 'sunday': 'domingo'}
def cond_text(cid, lang):
    i = cvals[cid]
    m = re.match(r'slot2-(\w+)', i)
    if m: es, en = SLOT2.get(m.group(1), (m.group(1), m.group(1))); return f'con {es} en la ranura 2' if lang == 'es' else f'with {en} in slot 2'
    tx = cond_en.get(cid, i)
    if lang == 'en': return tx[0].lower() + tx[1:]
    if i in COND_ES: return COND_ES[i]
    m = re.match(r'weekday-(\w+)', i)
    if m: return DAYS[m.group(1)]
    m = re.match(r'have at least (\d+) coins', tx.lower())
    if m: return f'por {m.group(1)} fichas del casino'
    m = re.match(r'give (.+) in a trade', tx.lower())
    if m: return 'a cambio de ' + m.group(1).title()
    m = re.match(r"have save data from (.+)", tx.lower())
    if m: return 'con datos de guardado de ' + m.group(1).title().replace("Let'S", "Let's")
    return tx.lower()
GROUPS = [re.compile(r'time-(morning|day|night)$'), re.compile(r'season-'), re.compile(r'weather-(?!normal)')]
GROUP_SIZE = [3, 4, 8]

# ---------------------------------------------------------------- evoluciones / evolutions
vg_order = {r['id']: int(r['order']) for r in R('version_groups')}
evo_rows = collections.defaultdict(list)
for r in R('pokemon_evolution'): evo_rows[int(r['evolved_species_id'])].append(r)
SPECIAL = {'4': ('Sale al evolucionar Nincada (hueco en el equipo y una Poké Ball)', 'Appears when Nincada evolves (free party slot and a Poké Ball)'),
 '5': ('Girar con un dulce equipado', 'Spin around holding a Sweet'), '6': ('Entrenar en la Torre de la Oscuridad', 'Train in the Tower of Darkness'),
 '7': ('Entrenar en la Torre del Agua', 'Train in the Tower of Waters'), '8': ('Tres golpes críticos en un combate', 'Land three critical hits in one battle'),
 '9': ('Tras recibir mucho daño y pasar bajo el arco', 'After taking heavy damage, walk under the stone arch'), '10': ('Subir de nivel en combate', 'Level up in battle'),
 '11': ('Usar un movimiento en estilo rápido', 'Use a move in agile style'), '12': ('Usar un movimiento en estilo fuerte', 'Use a move in strong style'),
 '13': ('Tras recibir daño de retroceso', 'After taking recoil damage'), '14': ('Usar un movimiento varias veces', 'Use a move several times'),
 '15': ('Derrotar a tres Bisharp líderes', 'Defeat three Bisharp leaders'), '16': ('Reunir 999 monedas de Gimmighoul', 'Collect 999 Gimmighoul Coins'),
 '17': ('Caramelos de Meltan (Pokémon GO)', 'Meltan Candy (Pokémon GO)')}
def evo_text(r, L):
    es = L == 'es'; t = r['evolution_trigger_id']; p = []
    it = lambda k: items[L].get(k, '?'); mv = lambda k: moves[L].get(k, '?'); ty = lambda k: types[L].get(k, '?'); pk = lambda k: spn[L][k]
    if t == '1':
        p.append((f"Nivel {r['minimum_level']}" if es else f"Level {r['minimum_level']}") if r['minimum_level'] else ('Subir de nivel' if es else 'Level up'))
        if r['minimum_happiness']: p.append('con mucha amistad' if es else 'with high friendship')
        if r['minimum_affection']: p.append('con mucho afecto' if es else 'with high affection')
        if r['minimum_beauty']: p.append('con belleza alta' if es else 'with high beauty')
        if r['time_of_day'] in ('day', 'night', 'dusk'):
            p.append({'day': ('de día', 'during the day'), 'night': ('de noche', 'at night'), 'dusk': ('al atardecer', 'at dusk')}[r['time_of_day']][0 if es else 1])
        if r['held_item_id']: p.append(('llevando ' if es else 'holding ') + it(r['held_item_id']))
        if r['known_move_id']: p.append(('sabiendo ' if es else 'knowing ') + mv(r['known_move_id']))
        if r['known_move_type_id']: p.append(('sabiendo un movimiento de tipo ' + ty(r['known_move_type_id'])) if es else ('knowing a ' + ty(r['known_move_type_id']) + '-type move'))
        if r['location_id']: p.append(('en ' if es else 'at ') + place(r['location_id'], L))
        if r['relative_physical_stats']:
            p.append({'1': 'si Ataque > Defensa', '-1': 'si Ataque < Defensa', '0': 'si Ataque = Defensa'}[r['relative_physical_stats']] if es else
                     {'1': 'if Attack > Defense', '-1': 'if Attack < Defense', '0': 'if Attack = Defense'}[r['relative_physical_stats']])
        if r['party_species_id']: p.append(f"con {pk(r['party_species_id'])} en el equipo" if es else f"with {pk(r['party_species_id'])} in the party")
        if r['party_type_id']: p.append(f"con un Pokémon de tipo {ty(r['party_type_id'])} en el equipo" if es else f"with a {ty(r['party_type_id'])}-type Pokémon in the party")
        if r['needs_overworld_rain'] == '1': p.append('mientras llueve' if es else 'while it rains')
        if r['turn_upside_down'] == '1': p.append('con la consola boca abajo' if es else 'holding the console upside down')
    elif t == '2':
        p.append('Intercambio' if es else 'Trade')
        if r['held_item_id']: p.append(('llevando ' if es else 'holding ') + it(r['held_item_id']))
        if r['trade_species_id']: p.append(('por ' if es else 'for ') + pk(r['trade_species_id']))
    elif t == '3':
        p.append(('Usar ' if es else 'Use ') + it(r['trigger_item_id']))
        if r['time_of_day'] in ('day', 'night'): p.append({'day': ('de día', 'during the day'), 'night': ('de noche', 'at night')}[r['time_of_day']][0 if es else 1])
    else:
        p.append(SPECIAL.get(t, ('Método especial', 'Special method'))[0 if es else 1])
    g = {'1': ('hembra', 'female'), '2': ('macho', 'male')}.get(r['gender_id'])
    if g: p.append(f'({g[0 if es else 1]})')
    return ' '.join(p)
def evo_for(sid, order, L):
    rows = [r for r in evo_rows.get(sid, []) if vg_order.get(r['version_group_id'] or '1', 0) <= order] or evo_rows.get(sid, [])
    if not rows: return ''
    best = max(vg_order.get(r['version_group_id'] or '1', 0) for r in rows)
    rows = [r for r in rows if vg_order.get(r['version_group_id'] or '1', 0) == best and not r['region_id']] or rows
    out = []
    for r in rows:
        tx = evo_text(r, L)
        if tx not in out: out.append(tx)
    return (' o ' if L == 'es' else ' or ').join(out)

# ---------------------------------------------------------------- por juego / per game
slots = {r['id']: r for r in R('encounter_slots')}
cmap = collections.defaultdict(list)
for r in R('encounter_condition_value_map'): cmap[r['encounter_id']].append(r['encounter_condition_value_id'])
by_version = collections.defaultdict(list)
for r in R('encounters'): by_version[int(r['version_id'])].append(r)
lex = {'area': {l: {} for l in LANGS}, 'cond': {l: {} for l in LANGS},
       'method': {'es': METHOD_ES, 'en': METHOD_EN}, 'nopct': sorted(NOPCT, key=int)}
for k, es, en, g, d, nat, c, vg, vers, sib in G:
    order = vg_order[vg]
    agg = collections.defaultdict(lambda: collections.defaultdict(lambda: {'lv': [999, 0], 'rate': collections.Counter(), 'conds': set()}))
    for v in vers:
        for e in by_version[v]:
            sid = int(pokemon[e['pokemon_id']]['species_id'])
            sl = slots[e['encounter_slot_id']]; m = sl['encounter_method_id']
            cs = tuple(sorted(x for x in cmap.get(e['id'], []) if not DROP.match(cvals[x])))
            a = agg[sid][(e['location_area_id'], m)]
            a['lv'][0] = min(a['lv'][0], int(e['min_level'])); a['lv'][1] = max(a['lv'][1], int(e['max_level']))
            a['rate'][cs] += int(sl['rarity'] or 0); a['conds'].update(cs)
    enc = {}
    # lugar -> área -> encuentros, sin el recorte de las fichas / location -> area -> encounters, without the entries' cut
    zones = collections.defaultdict(lambda: collections.defaultdict(list))
    for sid, dd in agg.items():
        rows = []
        for (aid, m), a in dd.items():
            conds = set(a['conds'])
            for rx, size in zip(GROUPS, GROUP_SIZE):
                grp = {x for x in conds if rx.match(cvals[x])}
                if len(grp) >= size: conds -= grp
            rate = min(100, max(a['rate'].values()))
            for l in LANGS:
                lex['area'][l][aid] = area(aid, l)
                for x in conds: lex['cond'][l][x] = cond_text(x, l)
            rows.append([int(aid), int(m), a['lv'][0], a['lv'][1], -1 if m in NOPCT else rate, sorted(int(x) for x in conds)])
        rows.sort(key=lambda x: (-(x[4] if x[4] >= 0 else 101), lex['area']['es'][str(x[0])]))
        for r in rows: zones[areas[str(r[0])]['location_id']][r[0]].append([sid] + r[1:])
        seen, out = set(), []
        for r in rows:
            key = (lex['area']['es'][str(r[0])], r[1], tuple(r[5]))
            if key not in seen: seen.add(key); out.append(r)
        enc[sid] = out[:10]
    evo = {l: {} for l in LANGS}
    for sid in range(1, N + 1):
        if species[sid]['evolves_from_species_id']:
            for l in LANGS:
                tx = evo_for(sid, order, l)
                if tx: evo[l][sid] = tx
    dump({'enc': enc, 'evo': evo, 'sib': sib, 'has': bool(vers)}, f'how/{k}.json')
    if vers: dump([[int(lid), place(lid, 'es'), place(lid, 'en'), [[a, zones[lid][a]] for a in sorted(zones[lid])]] for lid in sorted(zones, key=int)], f'zones/{k}.json')
dump(lex, 'lex.json')

# ---------------------------------------------------------------- mapas de Rojo Fuego / Verde Hoja
groups = json.load(open(FIRERED + 'data/maps/map_groups.json'))
ident = {r['identifier']: int(r['id']) for r in R('pokemon_species')}
loc_by_ident = {r['identifier']: r['id'] for r in locs.values()}
def map_name(sec, mname, lang):
    slug = sec[len('MAPSEC_'):].lower().replace('_', '-')
    n = es_place(slug) if lang == 'es' else None
    if not n:
        for cand in (slug, 'kanto-' + slug, 'sevii-isles-' + slug):
            if cand in loc_by_ident: n = place(loc_by_ident[cand], lang); break
    if not n:
        m = re.fullmatch(r'route-(\d+)', slug)
        n = (('Ruta ' if lang == 'es' else 'Route ') + m.group(1)) if m else slug.replace('-', ' ').title()
    f = re.search(r'_(B?\d+F)$', mname)
    return n + (' ' + f.group(1) if f else '')
maps, by_id = {}, {}
for gi, gname in enumerate(groups['group_order']):
    for mi, mname in enumerate(groups[gname]):
        mj = json.load(open(FIRERED + f'data/maps/{mname}/map.json'))
        maps[f'{gi}.{mi}'] = {l: map_name(mj['region_map_section'], mname, l) for l in LANGS}
        by_id[mj['id']] = f'{gi}.{mi}'
wild = json.load(open(FIRERED + 'src/data/wild_encounters.json'))['wild_encounter_groups'][0]
rates = {f['type']: f['encounter_rates'] for f in wild['fields']}
fish = next(f for f in wild['fields'] if f['type'] == 'fishing_mons')['groups']
CODE = {'land_mons': 1, 'water_mons': 5, 'rock_smash_mons': 6, 'old_rod': 2, 'good_rod': 3, 'super_rod': 4}
ORDER = [1, 5, 6, 2, 3, 4]
fr_enc = collections.defaultdict(dict)
for e in wild['encounters']:
    lab = e['base_label']
    ver = 'rojofuego' if lab.endswith('_FireRed') else 'verdehoja' if lab.endswith('_LeafGreen') else None
    if not ver or e['map'] not in by_id: continue
    agg = {}
    for typ in ('land_mons', 'water_mons', 'rock_smash_mons', 'fishing_mons'):
        if typ not in e: continue
        mons = e[typ]['mons']
        sl = [(CODE[typ], i) for i in range(len(mons))] if typ != 'fishing_mons' else [(CODE[g], i) for g, idx in fish.items() for i in idx]
        for meth, i in sl:
            m = mons[i]; sid = ident[m['species'][len('SPECIES_'):].lower().replace('_', '-')]
            a = agg.setdefault((sid, meth), [sid, meth, 999, 0, 0])
            a[2] = min(a[2], m['min_level']); a[3] = max(a[3], m['max_level']); a[4] += rates[typ][i]
    fr_enc[by_id[e['map']]][ver] = sorted(agg.values(), key=lambda a: (ORDER.index(a[1]), -a[4], a[0]))
dump({'maps': maps, 'enc': fr_enc}, 'fr_maps.json')
print('OK:', len(games), 'juegos,', len(maps), 'mapas,', sum(os.path.getsize(OUT + 'how/' + f) for f in os.listdir(OUT + 'how')) // 1024, 'KB en how/')

# ---------------------------------------------------------------- sprites de cada juego / per-game sprites
import sprites
sprites.main()

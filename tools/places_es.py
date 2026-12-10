# Nombres oficiales en español (Kanto y Archi7, Rojo Fuego/Verde Hoja). Clave: identificador en minúsculas con guiones.
import re
NAMES = {
 'pallet-town': 'Pueblo Paleta', 'viridian-city': 'Ciudad Verde', 'pewter-city': 'Ciudad Plateada', 'cerulean-city': 'Ciudad Celeste',
 'vermilion-city': 'Ciudad Carmín', 'lavender-town': 'Pueblo Lavanda', 'celadon-city': 'Ciudad Azulona', 'fuchsia-city': 'Ciudad Fucsia',
 'saffron-city': 'Ciudad Azafrán', 'cinnabar-island': 'Isla Canela', 'indigo-plateau': 'Meseta Añil', 'viridian-forest': 'Bosque Verde',
 'mt-moon': 'Mt. Moon', 'rock-tunnel': 'Túnel Roca', 'digletts-cave': 'Cueva Diglett', 'seafoam-islands': 'Islas Espuma',
 'power-plant': 'Central Energía', 'pokemon-mansion': 'Mansión Pokémon', 'pokemon-tower': 'Torre Pokémon', 'kanto-safari-zone': 'Zona Safari',
 'kanto-victory-road': 'Calle Victoria', 'kanto-victory-road-1': 'Calle Victoria', 'kanto-victory-road-2': 'Calle Victoria', 'cerulean-cave': 'Cueva Celeste',
 'roaming-kanto': 'Vagando por Kanto', 's-s-anne': 'S.S. Anne', 'ss-anne': 'S.S. Anne', 'silph-co': 'Silph S.A.', 'celadon-game-corner': 'Casino de Azulona',
 'pokemon-league': 'Liga Pokémon', 'kanto-power-plant': 'Central Energía', 'kanto-pokecenter': 'Centro Pokémon',
 'kanto-underground-path': 'Paso subterráneo', 'underground-path': 'Paso subterráneo', 'underground-path-2': 'Paso subterráneo', 'kanto-altering-cave': 'Cueva Cambiante', 'viapos-chamber': 'Cámaras Sete',
 'rocket-hideout': 'Escondite Rocket', 'special-area': 'Zona especial',
 # Archi7
 'one-island': 'Isla Prima', 'two-island': 'Isla Secunda', 'three-island': 'Isla Tera', 'four-island': 'Isla Quarta',
 'five-island': 'Isla Inta', 'six-island': 'Isla Exta', 'seven-island': 'Isla Sétima', 'navel-rock': 'Roca Ombligo', 'birth-island': 'Isla Origen',
 'treasure-beach': 'Playa Tesoro', 'kindle-road': 'Camino Candente', 'cape-brink': 'Cabo Extremo', 'three-isle-port': 'Puerto Isla Tera',
 'bond-bridge': 'Puente Unión', 'five-isle-meadow': 'Prado Isla Inta', 'memorial-pillar': 'Pilar Recuerdo', 'water-labyrinth': 'Aquarinto',
 'resort-gorgeous': 'Lugar de Recreo', 'water-path': 'Vía Acuática', 'ruin-valley': 'Valle Ruinas', 'green-path': 'Vía Verde',
 'outcast-island': 'Isla Aislada', 'canyon-entrance': 'Entrada al Cañón', 'sevault-canyon': 'Cañón Sétano', 'tanoby-ruins': 'Ruinas Sete',
 'mt-ember': 'Monte Ascuas', 'three-isle-path': 'Vía Isla Tera', 'icefall-cave': 'Cueva Glaciada', 'lost-cave': 'Cueva Perdida',
 'dotted-hole': 'Cueva Punteada', 'altering-cave': 'Cueva Cambiante', 'tanoby-key': 'Llave Sete', 'berry-forest': 'Bosque Baya',
 'pattern-bush': 'Bosquejo', 'ember-spa': 'Balneario Ascuas', 'rocket-warehouse': 'Almacén Rocket', 'trainer-tower': 'Torre Desafío',
 'trainer-tower-2': 'Torre Desafío',
 'monean-chamber': 'Cámaras Sete', 'liptoo-chamber': 'Cámaras Sete', 'weepth-chamber': 'Cámaras Sete', 'dilford-chamber': 'Cámaras Sete',
 'scufib-chamber': 'Cámaras Sete', 'rixy-chamber': 'Cámaras Sete', 'viapois-chamber': 'Cámaras Sete',
 'sevii-isle-6': 'Mar de Archi7', 'sevii-isle-7': 'Mar de Archi7', 'sevii-isle-8': 'Mar de Archi7', 'sevii-isle-9': 'Mar de Archi7',
}
def by_slug(slug):
    if slug in NAMES: return NAMES[slug]
    m = re.fullmatch(r'(?:kanto-)?(?:sea-)?route-(\d+)', slug)
    if m: return 'Ruta ' + m.group(1)
    return None

SUFFIX = {'entrance': 'entrada', 'waterfall': 'cascada', 'cinnabar lab': 'laboratorio', 'fighting dojo': 'Dojo Karate', 'silph co 7f': 'Silph S.A. 7F',
 'ss anne dock': 'muelle del S.S. Anne', 'item rooms': 'salas de objetos', 'pokemon center': 'Centro Pokémon', 'summit': 'cima', 'interior': 'interior',
 'cave': 'cueva', '1f cave behind team rocket': 'cueva tras el Team Rocket', 'area 1 east': 'zona 1, este', 'area 2 north': 'zona 2, norte',
 'area 3 west': 'zona 3, oeste', 'middle': 'centro', 'north': 'norte', 'south': 'sur', 'east': 'este', 'west': 'oeste', 'inside': 'interior',
 'outside': 'exterior', 'back': 'fondo', 'front': 'entrada'}
def suffix(s):
    if s in SUFFIX: return SUFFIX[s]
    m = re.fullmatch(r'room (\d+)', s)
    if m: return 'sala ' + m.group(1)
    if re.fullmatch(r'[a-i]', s): return 'variante ' + s.upper()
    return s

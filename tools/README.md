# tools

`build.py` regenerates everything in `data/`, `img/sprites.png` and `img/sprites/` from the original sources.
`build.py` regenera todo lo que hay en `data/`, `img/sprites.png` e `img/sprites/` a partir de las fuentes originales.

```bash
pip install pillow
mkdir -p vendor && cd vendor
git clone --depth 1 https://github.com/PokeAPI/pokeapi.git
git clone --depth 1 https://github.com/PokeAPI/sprites.git      # large / pesado
git clone --depth 1 https://github.com/pret/pokefirered.git
cd .. && python tools/build.py
```

You can also point to existing clones with the `POKEAPI`, `SPRITES` and `FIRERED` environment variables. `vendor/` is in `.gitignore`.
To rebuild only the per-game sprites: `python tools/sprites.py`.
También puedes usar clones que ya tengas con las variables de entorno `POKEAPI`, `SPRITES` y `FIRERED`. `vendor/` está en `.gitignore`.
Para regenerar solo los sprites de cada juego: `python tools/sprites.py`.

| File / Archivo | Contents / Contenido |
|---|---|
| `data/pokedex.json` | Names in ES/EN, games, regional dexes / Nombres ES/EN, juegos, Pokédex regionales |
| `data/info.json` | Types, height, weight, pre-evolution, category / Tipos, altura, peso, preevolución, categoría |
| `data/lex.json` | Place, method and condition names in ES/EN / Nombres de lugares, métodos y condiciones |
| `data/how/<game>.json` | Encounters (codes) and evolution methods per game / Encuentros (códigos) y evoluciones por juego |
| `data/zones/<game>.json` | Wild encounters grouped by place, for the view by area / Encuentros agrupados por lugar, para la vista por zonas |
| `data/fr_maps.json` | FireRed/LeafGreen maps (`bank.number`) and wild encounters / Mapas y encuentros de Rojo Fuego y Verde Hoja |
| `places_es.py` | Official Spanish place names / Nombres oficiales de lugares en castellano |

Game keys (`rojofuego`, `espada`…) are in Spanish because they are also the keys of saved progress: don't rename them.
Las claves de los juegos (`rojofuego`, `espada`…) están en castellano porque también son las claves del progreso guardado: no las cambies.

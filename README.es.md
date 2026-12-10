# Pokédex Tracker

[English](README.md) · **Español**

Tracker para completar la Pokédex de cada juego principal de Pokémon, de Rojo/Azul a Leyendas: Z-A, con el aspecto de una Pokédex de Kanto abierta. Cada juego es un álbum de pegatinas: siluetas para lo que te falta, gris para lo visto y color para lo capturado.

![Pokédex Tracker](img/screenshot.png)

## Qué hace

- **38 juegos**, cada uno con su Pokédex regional. Cuando un juego tiene varias, salen como pestañas (Kalos Centro/Costa/Montaña, Galar con sus DLC, Paldea con sus DLC…). Los juegos de la 3.ª a la 7.ª generación tienen además la pestaña Nacional, que comparte las marcas con la regional.
- **Marcas** de visto, capturado o pendiente de intercambio. Puedes buscar por nombre o número, filtrar lo que te falta y deshacer.
- **Ficha** de cada Pokémon: tipos, altura, peso, cómo conseguirlo en el juego abierto (zona, método, niveles y probabilidad) y su línea evolutiva. Si no sale en estado salvaje, la ficha explica por qué: evoluciona de otro, sale de un huevo, es exclusivo de la otra versión o es de evento.
- **Vista por zonas:** elige una ruta o una cueva y mira qué Pokémon viven ahí, cómo encontrarlos y cuáles te faltan. No está en los juegos sin datos de encuentros (mira [Datos](#datos)).
- **Resumen** de todo el reto y copia de seguridad en texto para copiar y restaurar.
- **Castellano e inglés.** La primera vez elige según el idioma del navegador y luego recuerda el que escojas.
- **Modo en directo con mGBA** (Rojo Fuego y Verde Hoja): los Pokémon se marcan solos al capturarlos, y un panel te enseña los de la zona en la que estás, con los que te faltan primero.

El progreso se guarda en tu navegador (`localStorage`), así que cada persona que abre la página tiene su propia Pokédex. No se envía nada a ningún sitio.

## Ponerlo en marcha

Es una web estática sin dependencias. No se puede abrir con doble clic (`file://`), porque el navegador no deja cargar los JSON así:

- **GitHub Pages:** activa Pages en el repositorio (rama `main`, carpeta raíz).
- **En local:** `npx serve .` dentro de la carpeta, o Live Server en VS Code.

## Modo en directo con mGBA

1. Necesitas **mGBA 0.10 o superior** y tu propia copia del juego.
2. Carga tu partida y ve a **Herramientas › Scripting… › Archivo › Cargar script**. Elige `mgba/pokedex-live.lua`. En la consola debería salir `Escuchando en http://127.0.0.1:8215/dex`.
3. En la web, pulsa **Conectar mGBA**. La primera vez sincroniza todo lo que ya tienes en la partida; a partir de ahí, cada captura salta en el momento.

El script lee de la RAM las banderas de la Pokédex del propio juego (Rojo Fuego/Verde Hoja: puntero a `SaveBlock2` en `0x0300500C`, capturados en `+0x28` y vistos en `+0x5C`) y el mapa actual (`SaveBlock1` en `0x03005008`, banco en `+0x04` y número en `+0x05`). Los sirve como JSON en `http://127.0.0.1:8215/dex`, y la web los pide cada segundo. La web solo añade marcas, nunca las quita.

| Juego | Estado |
|---|---|
| Rojo Fuego / Verde Hoja (USA) | Direcciones comprobadas, con panel de zona actual |
| Rojo Fuego / Verde Hoja (otros idiomas) | En pruebas: el script comprueba los datos y avisa si no cuadran |
| Esmeralda, Rubí, Zafiro | En pruebas, solo la Pokédex |

Los mensajes de la consola se pueden poner en inglés con `local LANG = "en"` al principio del script.

**Problemas típicos**
- *"No se pudo abrir el puerto 8215"*: el script ya estaba cargado. Reinicia mGBA, o cambia `PORT` en el script y `LIVE_URL` en `index.html`.
- *Chrome pide permiso para acceder a dispositivos de tu red local*: es normal cuando la web está en GitHub Pages y habla con tu PC. Dale a permitir.
- Solo escucha en `127.0.0.1`, así que nadie de fuera puede conectarse.

## Datos

Todo lo que hay en `data/`, `img/sprites.png` e `img/sprites/` (una hoja por juego) lo genera `tools/build.py` (mira [tools/README.md](tools/README.md)):

- Pokémon, Pokédex, encuentros y evoluciones: [PokéAPI](https://github.com/PokeAPI/pokeapi). Sprites: [PokéAPI/sprites](https://github.com/PokeAPI/sprites).
- Mapas y encuentros salvajes de Rojo Fuego/Verde Hoja: el desensamblado [pret/pokefirered](https://github.com/pret/pokefirered).
- Nombres oficiales en español de Kanto y Archi7: [WikiDex](https://www.wikidex.net/wiki/Archi7).

Fuera de Kanto y Archi7, algunos lugares aún salen en inglés en la versión en castellano. Las traducciones son bienvenidas: van en `tools/places_es.py`.

Diamante Brillante/Perla Reluciente, Leyendas: Arceus, Escarlata/Púrpura y Leyendas: Z-A todavía no tienen datos de encuentros en PokéAPI, así que sus fichas muestran evoluciones y cría, pero no dónde encontrar a cada Pokémon, y no tienen vista por zonas.

## Contribuir

Se aceptan issues y pull requests, sobre todo nombres de lugares en castellano, tablas de mapas de otros juegos para el modo en directo y pruebas del script con otras versiones de las ROM.

## Licencia

El código (`index.html`, `mgba/`, `tools/`) está bajo [licencia MIT](LICENSE). Los datos y los sprites mantienen las condiciones de sus fuentes originales.

Es un proyecto de fans sin ánimo de lucro. Pokémon y los nombres de los personajes Pokémon son marcas de Nintendo, Creatures Inc. y GAME FREAK inc., que no tienen relación con este proyecto. Este repositorio no contiene ROMs ni las contendrá.

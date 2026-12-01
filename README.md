# DJ show – audio-reaktivní projekce na průhledné plátno

Živé vizuály pro DJ set, které reagují na hudbu z mixu a promítají se na průhledné plátno (holo gauze). Běží v TouchDesigneru na MacBooku.

**Technické požadavky pro produkci** (projektor, plátno, kabely, zvuk, harmonogram): [DJ show – technické podklady pro produkci](https://claude.ai/artifact/C8WobxiSUR8veyzv2kot9a)

## Obsah

| Cesta | Co to je |
| --- | --- |
| `show/DJ_Show.toe` | show: otevřít v TouchDesigneru **2025.33230 nebo novějším** |
| `show/NÁVOD.md` | obsluha: spuštění, klávesy, mapování na místě, řešení problémů |
| `show/src/` | zdrojáky (Python + GLSL), show je čte ze souborů |
| `show/src/build.py` | postaví celou show znovu ze zdrojáků |
| `music/` | demo hudba pro test bez mixu (není v gitu) |
| `*.html`, `Krasohled.1.toe` | původní webové vizuály a první verze Krasohledu |

## Rychlý start

```bash
git clone https://github.com/pachmannj/mapping.git
```

1. Nainstaluj [TouchDesigner](https://derivative.ca/download) 2025.33230+.
2. Otevři `show/DJ_Show.toe`. Otevře se okno **DJ SHOW – ovládání**.
3. Hned po stažení hraje vlastní ukázková skladba `show/media/demo/demo_beat.wav` a vizuály na ni reagují. Vlastní hudbu nahraj do `music/`, show pak přehrává ji.
4. Výstup na projektor: klávesa **O**. Mapování: klávesa **T** a záložka Mapping (viz `show/NÁVOD.md`).

## Média
- `show/media/murmuration_3851642.mp4` — „Flock Of Birds In A Murmuration Flight“, Egor Kunovsky, [Pexels](https://www.pexels.com/video/flock-of-birds-in-a-murmuration-flight-3851642/) (Pexels License, zdarma i komerčně).

## Poznámky
- Výstup je 1280×720 (omezení licence Non-Commercial), projektor si obraz zvětší.
- Komponenta TDMCP (MCP server pro AI asistenty) se načítá z `show/tdmcp/TDMCP.tox`, který v repu není (stáhni z github.com/TouchDesigner/TDMCP/releases). Bez něj TD ukáže u `/project1/TDMCP` chybějící soubor, na show to nemá vliv.

# DJ SHOW – návod k obsluze

Audio-reaktivní projekce na průhledné plátno. Projekt: `DJ_Show.toe` (TouchDesigner 2025.33230+, kvůli komponentě TDMCP).

## Spuštění
1. Připoj projektor (HDMI) a zvukovku s linkou z mixu.
2. Otevři `DJ_Show.toe`. Otevře se okno **DJ SHOW – ovládání**, a pokud je připojený projektor, i výstup na něj.
3. Záložka **Audio**: `Zdroj zvuku` → *Živý vstup*, `Vstupní zařízení` → tvoje zvukovka. Zelený sloupec vpravo v měřácích = je signál.
4. Hotovo, scény se samy střídají podle hudby (`Scéna` = AUTO).

## Klávesy (v okně TouchDesigneru / ovládání)
| Klávesa | Akce |
| --- | --- |
| 1–8 | Krasohled / Vortex / Echoes / Heat / Křídla / Květ / Kytice / Ohňostroj |
| 0 | automatické střídání |
| B | blackout (znovu = zpět) |
| F | záblesk |
| S | stroboskop na kopák zap/vyp |
| T | testovací obrazec (mřížka → bílá → rámeček projektoru → vyp) |
| N | další demo skladba |
| O | otevřít výstup na projektor |
| Esc (v okně projektoru) | zavřít výstup |

## Mapování na místě (45 min ve tmě)
1. `T` → **rámeček projektoru**: zaostři projektor, zkontroluj, kam vůbec svítí.
2. `T` → **mřížka plátna**: barevné rohy říkají orientaci (červená = vlevo nahoře, zelená = vpravo nahoře, modrá = vlevo dole, žlutá = vpravo dole).
   - Rohy prohozené zleva doprava → `Zrcadlit vodorovně` (zadní projekce). Vzhůru nohama → `Zrcadlit svisle`.
3. Záložka **Mapping** → `Roh vlevo nahoře` … `Roh vpravo dole`: posouvej, dokud rohy mřížky nesedí na rohy plátna (0–1, 0,0 = vlevo dole).
4. `Maska vlevo/vpravo/nahoře/dole` + `Měkkost okraje`: ořízni, co by svítilo mimo plátno (oranžově vyznačené).
5. `Odříznutí černé`: zvyš, pokud je na plátně vidět šedý závoj.
6. **Uložit mapování** (uloží `mapping.json` vedle projektu; při dalším spuštění se načte samo). Pro víc míst si v `Soubor mapování` nastav třeba `mapping_lucerna.json`.

## Kontrola telefonem (iPhone jako kamera)
- iPhone u Macu se stejným Apple ID, Wi-Fi a Bluetooth zapnuté, telefon zamknutý a na šířku (Continuity Camera).
- Záložka **Camera** → `Kamera` = *Kamera zařízení … iphone*, `Kamera zapnutá`. Obraz z telefonu je v pravém horním panelu.
- **Previz**: s telefonem v publiku (nebo s fotkou místa v `Previz: fotka místa`) zapni `Previz` a rohy `Previz roh …` nastav na plátno v záběru. Uvidíš, jak bude projekce vypadat, i bez projektoru.

## Když něco nejde
| Problém | Řešení |
| --- | --- |
| „TICHO / ŽÁDNÝ SIGNÁL“ | zkontroluj kabel a zařízení v `Vstupní zařízení`; vstup se sám znovu otevírá každých 5 s |
| zvukovka není v seznamu | připoj ji a přepni `Zdroj zvuku` tam a zpět (seznam se obnoví) |
| kamera je černá | vypni a zapni `Kamera zapnutá`; první spuštění chce povolení kamery v macOS |
| výstup na špatném monitoru | `Output` → `Monitor projektoru` (0 = hlavní displej, -1 = poslední připojený) → **Otevřít výstup** |
| obraz je šedivý / „mlha“ | zvyš `Odříznutí černé`, sniž `Master jas`, vypni haze v sále |

## Spotify (nebo jakýkoli zvuk z Macu)
Spotify zvuk nikomu jinému nepustí ven přímo, takže se zachytává to, co Mac hraje, přes virtuální kabel **BlackHole** (zdarma).
1. Nainstaluj ho (jednou, zeptá se na heslo k Macu): v Terminálu `brew install blackhole-2ch`, pak Mac restartuj.
2. Otevři **Nastavení Audio MIDI** → vlevo dole **+** → **Vytvořit zařízení s více výstupy** → zaškrtni **BlackHole 2ch**
   a svoje reproduktory / sluchátka (u reproduktorů zapni *Opravu posunu*).
3. V liště nahoře (ikona zvuku) vyber jako výstup to nové **Zařízení s více výstupy** — Spotify pak hraje do reproduktorů i do TD.
4. V TD záložka **Audio** → `Zdroj zvuku` → **Zvuk z Macu (Spotify přes BlackHole)**. Zařízení BlackHole se vybere samo.
Bez instalace jde nouzově `Živý vstup` + mikrofon MacBooku (zachytí reproduktory, ale reaguje hůř).

## Scéna Křídla (klávesa 5, místo Ptáka)
Abstraktní pár křídel z peří v **barvách termokamery**: čím rychleji se část křídla pohybuje, tím je „teplejší“
(fialová → červená → oranžová → žlutá → bílá). Křídla plynule **mávají nahoru a dolů v tempu** (jedno mávnutí za 2 doby,
s energií výš), špičky se při pohybu opožďují a ohýbají jako u skutečného křídla; kopák je krátce rozžhaví, drop přinese velké mávnutí.
Za křídly zůstávají **stíny, které se rozlévají do krajů** a chladnou do fialové. V pozadí **skutečné hejno špačků** z videa
(murmurace): ptáci jsou teplé tečky, jejich stopy chladnou; nad hustým hejnem křídla září víc (nasávají jeho světlo).
Každé pero září podle svého frekvenčního pásma.
Záložka **Křídla**: rozpětí, síla mávání, teplo (barvy), jas hejna, nasávání světla z hejna, stíny do krajů, rychlost videa, jas křídel.

## Scéna Květ
Velká **lilie** ze svítících bodů (a za ní šest menších lilií ve stejném úhlu, rozmazané do hloubky; na každou dobu se rozsvítí jedna z nich, střídavě vlevo a vpravo, jako světla na DJ decku) ve stylu Kytice (znaky / písmena / body, barvy podle hudby; posuvníky v záložce Kytice
platí i tady), ale **plave plynule jako Vortex**: měkké mávnutí na rány, znaky dýchají bez cukání a nemíchají se.
- **Dlouhý tón / zpěv**: dokud tón drží (hlasité stálé středy, které vyčnívají nad průměr písničky), lilie se nafukuje, rozevírá
  a kolem ní houstne svítící atmosféra; čím déle tón trvá, tím víc (plno za ~3 s). Když tón skončí, pomalu se stáhne.
- **Bez houpání**: kamera stojí zepředu, náklon v rytmu je ve výchozím stavu vypnutý (posuvník Náklon v rytmu ho může vrátit).
- **Tempo**: lilie mávne na každou dobu a mávnutí trvá jednu dobu — rychlá písnička = rychlé mávání; na kopák se nafoukne (pumpuje).
- **Rozjezd písničky**: lilie se začne točit rychleji a zvětší se.
- Kamera zůstává zepředu a jen se mírně kolébá.
Záložka **Květ**: nafouknutí dlouhým tónem, náklon v rytmu, otáčení květu (a rychlost přepínání druhů — jen když se v
`src/sc_flower.py` do ORDER přidají další druhy).

## Scéna Kytice
(Vrácená verze bez znaků a bez rytmických hodin.) Kytice ze svítících bodů: pět růžových lilií, tři chryzantémy, dvě pivoňky,
stonky (všechny se obloukem sbíhají do jednoho svazku pod kyticí, který pokračuje dolů z obrazu), listy a pyl ve vzduchu. Kamera se pomalu kývá před kyticí s malou hloubkou ostrosti (rozmazané světelné skvrny).
Pohyb je organický a plynulý: vítr kývá květy na stoncích, po lístcích běží vlny, mlha proudí polem; květy se nezavírají.
Kopák pošle po lístcích vlnu světla od středu ke špičkám — vždy proběhne celou kytici a plynule dozní (i krátký tón), další vlna přijde, až ta předchozí doběhne; lilie se rozzáří spolu s vlnou, každá květina poslouchá své frekvenční pásmo,
lilie mění barvy podle hudby (korálová ↔ růžová ↔ fialová), rozjezd písničky kytici rozpohybuje a drop ji rozvlní; lístky zůstávají čisté (bez rozpadu do mlhy).
Záložka **Kytice**: **limit kývání** (jak daleko se smí květy ve větru vychýlit; 0 = stojí, 1 = výchozí), citlivost rozkvětu, vlna kopáku, hloubka ostrosti, pohyb kamery, velikost bodů, jas,
sytost barev, měnění barev lilií, **Styl** (ASCII znaky / Písmena / Body — platí pro Kytici a Květ), velikost znaků
(znaky rostou s hlasitostí).

## Scéna Ohňostroj (klávesa 8)
Hustý ohňostroj jako na videu: velké překrývající se výbuchy, každá jiskra je paprsek se stopou, fontány zespodu,
kouř nasvícený výbuchy, neonová spirála s duhovým rozkladem barev.
- **Kopák**: raketa letí přesně jednu dobu → **vybuchne na další úder** (sedí do rytmu); s energií víc raket naráz.
  Při hutné hudbě navíc hned vystřelí fontána zespodu (okamžitá odezva).
- **Virbl**: praskavý výbuch hned, vysoko. **Hi-haty**: dohasínající jiskry se třpytí.
- **Drop**: finále (salva 7 rachejtlí) + neonová spirála s duhovým rozkladem; při plné energii spirála projede i každých 16 dob.
- Barvy z palety ohňostroje (basy teplé, výšky studené); čtyři druhy výbuchů + fontána. V tichu občas osamělá rachejtle.
Záložka **Ohňostroj**: hustota odpalů, velikost výbuchů, velikost jisker, délka stop, kouř, neonová spirála, duhový rozklad, jas.

## Scéna Hvězdy (nabídka Scéna → Hvězdy, v AUTO se střídá)
3D objekt `media/stars.obj` v původní poloze jako **tekutý kov** (chrom / stříbro): povrch se pomalu přelévá a stéká
jako vosk v lávové lampě, kov odráží studiová světla. Bez kopií, bez kaleidoskopu, bez měnění barev.
Energie a hutnost = rychlost a síla přelévání (v klidu skoro stojí), basy = velikost boulí, kopák = kov se „nadechne“
a světla krátce rozjasní, dlouhé tóny = víc stékání.
Záložka **Hvězdy**: rychlost přelévání, síla přelévání a stékání, nadechnutí na kopák, záblesk světel, teplota kovu (stříbro → zlatavé).

## Pro úpravy
- Zdrojáky jsou ve `src/` (Python + GLSL), TouchDesigner je čte ze souborů a změny se projeví hned.
- `src/build.py` postaví celou show znovu (zachová nastavení i mapování): Textport (Option+T) → `exec(open(project.folder + '/src/build.py').read())`.
- `_dev/` je vývojový most pro Claude Code. Na show nevadí, ale produkci ho posílat nemusíš.
- `/project1/TDMCP` je oficiální MCP server od Derivative (jen localhost, port 13316, přístup se potvrzuje v TD). Claude Code ho v této složce zná jako `touchdesigner`.

## Licence
TouchDesigner je teď ve verzi **Non-Commercial**: výstup max. 1280 px (show renderuje 1280×720, projektor si obraz zvětší) a licence **nepovoluje komerční použití**. Na placenou akci je potřeba licence Commercial.

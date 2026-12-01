# Historie změn šablony projektu

Tento dokument popisuje, jak se šablona projektu pro kurz *Základy stavby a programování robotů* vyvíjela od prvního běhu kurzu po dnešek. Je určený lektorům a správcům šablony, ale i zvědavým studentům, kteří chtějí vědět, proč je projekt uspořádaný právě takhle.

Zdroj: git historie repozitáře [vsc_init_circuitPythonProject](https://github.com/JanChaloupek/vsc_init_circuitPythonProject) ve všech větvích (74 commitů, 2025-02-24 – 2026-11-29).

---

## 1. Číslování verzí

Čísla verzí jsou **navržená zpětně** (2026-11-29) a vycházejí z čísel, která nesly samotné nástroje. V gitu je každá verze označená tagem `v1.0` … `v2.15` na posledním commitu dané verze, takže se lze ke kterékoli verzi vrátit (`git checkout v1.3`) nebo ji stáhnout jako ZIP z GitHubu (*Releases / Tags*).

| Řada | Období | Podle čeho | Hlavní nástroj |
|---|---|---|---|
| **0.x** | běh 1 | – (šablona ještě neexistovala) | editor Mu |
| **1.x** | běh 2 a běh 3 | každé nové datum verze `copy.ps1` (`2025-02-22`, `2025-04-05`, `2025-04-27`, `2026-01-13`) = nová minor verze | `.vscode/copy.ps1` + Run on Save |
| **2.x** | po běhu 3 (větev `develop`) | číslo `SCRIPT_VERSION` v `.vscode/deska.py` (2.0 – 2.15) | `.vscode/deska.py` (příkazy `cpy` a `mpy`) |

Verze 1.7 a 1.8 jsou přechodné. Vznikly mezi poslední verzí `copy.ps1` a první verzí `deska.py`, kdy šablona používala sadu samostatných skriptů v PowerShellu. `deska.py` začala na 2.0, protože navázala na tyto skripty verze 1.x.

## 2. Přehled

| Verze | Datum | Běh kurzu | Kde v gitu | V kostce |
|---|---|---|---|---|
| 0 | 2024-08 – 2024-10 | **běh 1** | – | micro:bit, editor Mu, bez šablony |
| 1.0 | 2025-02-24 | před během 2 | `321ff76` – `55e1ac5` | první šablona pro VS Code a Pico:ed: `copy.ps1`, `lib/`, `lib_vsc_only/`, doporučená rozšíření |
| 1.0.1 | 2025-03-02 | **běh 2** | `7e70e53`, `d97676b` | nová verze knihovny `picoed` |
| 1.1 | 2025-04-05 | běh 2 | `51c777e` – `a21e2da` | `copy.sh` pro macOS, hlášení chyb kopírování |
| 1.2 | 2025-04-27 | běh 2 | `6416248` | nový `copy.ps1` (UTF-8, verze ve výpisu, plné cesty) |
| 1.3 | 2025-12-16 | před během 3 / **běh 3** | `22e5aba` – `1db3340` (větev `R_D-2025/2026`), `6ff60d3` (větev `code.py`) | opravená rozšíření, `settings.json` s Pico:ed, ukázkový `code.py` |
| 1.4 | 2026-01-13 | běh 3 | `4d331e5` – `038d665` | masky `**` v `.ignoreCopy`, kopírování celých složek |
| 1.5 | 2026-01-19 | běh 3 | `1655ede` – `538eb02` | prázdný `lib/`, falešný hardware pro testy na PC |
| 1.6 | 2026-04-19 | po běhu 3 | `9b968ad` (= větev **`main`**) | `lib_vsc_only/` → `_stubs/` |
| 1.7 | 2026-11-22 | po běhu 3 | `fd16068` – `473fde5` | podpora MicroPythonu (skripty PowerShell, panel 0.2.2) |
| 1.8 | 2026-11-24 | po běhu 3 | `22d5431`, `7b8e167` | jeden `setup.bat`, převzato to nejlepší z 3-SW_GIT a 3-MicroPython |
| 2.0 | 2026-11-26 | po běhu 3 | `e70d921` – `7f93a03` | **`deska.py`** nahrazuje 23 skriptů, panel 0.3.0 |
| 2.1 | 2026-11-26 | po běhu 3 | `648110f` – `cfae9dc` | `.venv`, složka `pc/`, `cpy sim`, `cpy test` |
| 2.2 | 2026-11-26 | po běhu 3 | `a7de599` | simulace a testy MicroPythonu na PC |
| 2.3 | 2026-11-26 | po běhu 3 | `94ed9cb` | příkaz `select`, panel 0.3.1 |
| 2.4 | 2026-11-26 | po běhu 3 | `6085389` – `a3d7885` | Cytron MOTION 2350 Pro, cesty pro Pylance |
| 2.5 | 2026-11-27 | po běhu 3 | `ddc054f`, `9eb9f69` | rozpoznání Pico:ed v1 / v2, opravy micro:bitu |
| 2.6 | 2026-11-27 | po běhu 3 | `4171714` – `044141a` | zmenšování souborů (minify), REPL, konflikty z gitu |
| 2.7 | 2026-11-28 | po běhu 3 | `e8e7f47` – `e45d035` | pravidla nahrávání `upload.toml`, `lib_cpy/`, `lib_mpy/` |
| 2.8 | 2026-11-28 | po běhu 3 | `3bcd059` – `1d583a8` | simulace micro:bitu, unit testy `deska.py` |
| 2.9 | 2026-11-29 | po běhu 3 | `532975c` – `efaeb3e` | pokrytí kódu testy, graf X/Y, návod `Graf.md` |
| 2.10 | 2026-11-30 | po běhu 3 | `ef8be85` – `8740f1e` | ukládání hodnot grafu do CSV, `plot --file`, `excel`, `mpy monitor` |
| 2.11 | 2026-11-30 | po běhu 3 | `c7179ba` | `monitor` ukládá záznam `.txt`, `plot --file` ho nakreslí, `Ctrl+C` bez `Terminate batch job` |
| 2.12 | 2026-11-30 | po běhu 3 | `e7f2918` | jména desek (`name`), výběr jménem, `identify` (blikání a jméno na displeji), `check` pozná disk jen pro čtení |
| 2.13 | 2026-12-01 | po běhu 3 | `c937d33` | katalog příkazů: `help <prikaz>`, návody `docs/prikazy/`, panel 0.4.0 (Další příkazy, nápověda ⓘ, kontextová menu), firmware všech desek ve `firmware/` |
| 2.14 | 2026-12-01 | po běhu 3 | `f8f8ec2` | přesný odhad místa na micro:bitu, `flash` hlásí správnou desku, měření micro:bitu na MicroPythonu 2.1.1 |
| 2.15 | 2026-12-01 | po běhu 3 | od `f8f8ec2` (= větev **`develop`**) | panel 0.4.1: Další příkazy a nápověda i po skrytí a novém zobrazení panelu |

## 3. Větve repozitáře

Historie je lineární: žádná větev se neslučovala, větve jsou jen značky na různých místech jedné řady commitů.

| Větev | Commit | Verze | Význam |
|---|---|---|---|
| `R_D-2025/2026` | `1db3340` (2025-12-16) | 1.3 | stav pro běh 3 (školní rok 2025/2026) |
| `code.py` | `6ff60d3` (2025-12-16) | 1.3 + ukázka | stav 1.3 s ukázkovým `code.py` (blikání LED) |
| `main` | `9b968ad` (2026-04-19) | 1.6 | poslední verze s `copy.ps1`, výchozí větev na GitHubu |
| `develop` | tag `v2.15` (2026-12-01) | 2.15 | současná šablona s `deska.py` |

---

## 4. Verze 0 – běh 1 (2024-08-01 – 2024-10-29)

- Platforma: **BBC micro:bit**, editor **Mu**.
- Šablona projektu ani repozitář ještě neexistovaly.
- Zkušenosti z tohoto běhu vedly k přechodu na VS Code a desku Pico:ed v dalším běhu.

## 5. Řada 1.x – VS Code a kopírovací skript (běh 2 a běh 3)

Od běhu 2 je hlavní platformou **Pico:ed s CircuitPythonem** a editorem je **VS Code**. Program se na desku dostává tak, že rozšíření *Run on Save* po každém uložení zavolá `.vscode/copy.ps1`, který soubor zkopíruje na disk `CIRCUITPY`.

### 1.0 – 2025-02-24 (copy.ps1 2025-02-22), den před během 2

- `.vscode/copy.ps1`: najde ve Windows disk `CIRCUITPY` a zkopíruje na něj uložený soubor. Soubory podle `.vscode/.ignoreCopy` přeskočí.
- `.vscode/ploter.py`: graf hodnot ze sériové linky (matplotlib, pyserial). `.vscode/zavislosti.bat` instaluje `ipympl` a `pyserial`.
- `lib/`: kopie složky `lib` z Pico:edu, aby o knihovnách věděl VS Code. Obsahovala `picoed`, `adafruit_is31fl3731`, `asyncio`, `adafruit_ticks`, `cutebot`, `ringbit` a `elecfreaks_music`.
- `lib_vsc_only/`: knihovny, které CircuitPython má vestavěné, ale VS Code je nezná (`adafruit_ticks`, `neopixel`). Na desku se nekopírují.
- `.vscode/settings.json`: Pylance a cesty k typovým definicím. Obsahovaly ještě absolutní cesty do profilu autora.
- `.vscode/extensions.json`: doporučená rozšíření (Python, CircuitPython v2, MagicPython, IntelliCode, Run on Save, GitLens, GitHub Pull Requests). 2025-02-25 přibylo *micro:bit Python* a seznam se doladil.
- `.gitignore`.

### 1.0.1 – 2025-03-02

- Nová verze knihovny `picoed` (`button`, `display`, `led`), odstraněn ukázkový `test.py`.

### 1.1 – 2025-04-05 (copy.ps1 / copy.sh 2025-04-05)

- `copy.ps1` hlásí chybu, když kopírování selže, a vrací chybový kód.
- Nový `.vscode/copy.sh` pro macOS.
- Doporučené rozšíření PlantUML.
- `settings.json` přejmenován na `settingsX.json` (vzor nastavení). 2025-04-21 se v něm a v `extensions.json` doladily drobnosti.

### 1.2 – 2025-04-27 (copy.ps1 2025-04-27)

- Výpis v UTF-8 (české znaky) a s číslem verze skriptu.
- Podpora plné (absolutní) cesty k souboru.
- Když je zdroj stejný jako cíl, kopírování se přeskočí.
- Jednotné hlášení `Error:` / `Info:` s textem výjimky.

*Běh 2 skončil 2025-05-22.*

### 1.3 – 2025-12-16, větev `R_D-2025/2026` (běh 3 od 2025-12-02)

- Opravené identifikátory rozšíření (`eamodio.gitlens`, `GitHub.vscode-pull-request-github`), přidáno `IBM.output-colorizer`.
- Rozšíření pro CircuitPython vyměněno za `wmerkens.vscode-circuitpython-v2-cursor-ai`.
- `settings.json` je zpět, tentokrát s relativními cestami `./lib` a `./lib_vsc_only` a s VID/PID desky Pico:ed (`0x1209` / `0x4203`). `settingsX.json` byl pročištěn.
- Větev `code.py`: ukázkový program, který bliká LED na Pico:edu.

### 1.4 – 2026-01-13 (copy.ps1 / copy.sh 2026-01-13)

- `.ignoreCopy` umí masky se `**` a cesty s `\` i `/`.
- Kopírují se i celé složky. Chybějící cílové složky na desce se vytvoří.
- `copy.sh` je přepsaný (bash globstar) a ve výpisu má číslo verze.
- `.gitignore` pro Python a soubory pracovního prostoru. `.ignoreCopy` vynechává testy (`tests/**`, `run_test.py`, `run_coverage.py`).

### 1.5 – 2026-01-19

- Ze šablony se odstranily kopie knihoven ve složce `lib/` (`picoed`, `asyncio`, `adafruit_is31fl3731`, `adafruit_ticks.mpy`).
- `lib_vsc_only/` dostal nové verze typových definic a **falešného hardwaru** (`board`, `busio`, `digitalio`, `analogio`, `pwmio`, `neopixel`, `picoed`, `time`, `adafruit_ticks`). Díky nim šly psát unit testy, které běží na PC bez desky.
- 2026-01-26: doporučená rozšíření Pylance, Action Buttons a PowerShell. Jako nežádoucí jsou označené formátovače autopep8 a black.

*Běh 3 skončil 2026-02-24.*

### 1.6 – 2026-04-19 (větev `main`)

- `lib_vsc_only/` přejmenován na `_stubs/`.
- Odstraněny knihovny `cutebot`, `ringbit` a `elecfreaks_music`.
- Upravené `.ignoreCopy` a `settings.json`.

### 1.7 – 2026-11-22 až 23: MicroPython

- Začátek větve `develop`: aktualizovaný README, `pyrightconfig.json`, výchozí `code.py`, prázdný `lib/`.
- `copy.sh` sám najde disk `CIRCUITPY` na Linuxu (Ubuntu, Fedora, Arch) i na macOS. Cestu lze zadat proměnnou `CIRCUITPY_PATH`.
- **Podpora MicroPythonu**:
  - skripty v PowerShellu `mpy.ps1`, `upload.ps1`, `list.ps1`, `repl.ps1`, `check.ps1`, `run_main.ps1` a `setup.ps1` 1.1;
  - spouštěč `mpy.cmd`;
  - typové definice `machine`, `rp2`, `_thread`, `os`, `time` a další;
  - výchozí `main.py` a knihovna `lib/picoed_v2_lib`;
  - rozšíření **MicroPython Panel 0.2.2** (`.vscode/dist`).
- Doporučené rozšíření CodeSnap.
- Samostatné instalátory `setup-MicroPython` a `setup-CircuitPython`.

### 1.8 – 2026-11-24

- Jeden instalátor **`setup.bat`** (`setup.ps1` 2.0) pro MicroPython i CircuitPython.
- Ze sesterských projektů 3-SW_GIT a 3-MicroPython převzato to nejlepší:
  - složka `_fake/` s falešným hardwarem;
  - vylepšený `ploter.py`;
  - `comStop.py`;
  - Run on Save nastavený automaticky.

## 6. Řada 2.x – jeden nástroj `deska.py` (po běhu 3, větev `develop`)

### 2.0 – 2026-11-26

- **`.vscode/deska.py`** nahrazuje 23 samostatných skriptů (`copy.ps1/.sh`, `upload`, `repl`, `list`, `wipe`, `check`, `ploter`, `comStop`, `utils` a další). Má dva příkazy:
  - `mpy` pro MicroPython (přes `mpremote`);
  - `cpy` pro CircuitPython (zápis na disk `CIRCUITPY`).

  K tomu přibyly `devices`, `plot` a `vscode`. Stejně funguje na Windows, Linuxu i macOS.
- Run on Save volá `cpy save` a vypisuje očíslované kroky. Příkazy pro práci se soubory nepoužívají sériový port.
- Spouštěče `cpy.cmd`, `cpy.sh`, `mpy.cmd`, `mpy.sh`.
- Instalátory:
  - `setup.sh` pro Linux a macOS;
  - `setup.ps1` 3.0, který zapisuje tlačítka panelu.
- MicroPython & CircuitPython Panel 0.3.0.
- Dokumentace pro studenty: `CircuitPython.md`, `MicroPython.md`, `Nastroje.md`.
- `.gitattributes`: skripty `.sh` s koncem řádku LF.
- Výchozí programy samy poznají desku (Pico:ed, micro:bit, Pico, simulace na PC).
- `setup.ps1` 3.1 pozná testovací sandbox (`test-infra.json`).
- cSpell nehlásí slova projektu.

### 2.1 – 2026-11-26

- Python balíčky v projektovém **`.venv`**. `setup.ps1` / `setup.sh` 3.2:
  - nainstalují Python 3.14 pro uživatele bez práv správce;
  - poznají poškozené `.venv`.
- `deska.py` najde `.venv` sama.
- `.bat`, `.cmd`, `.ps1` vždy s CRLF.
- `setup` 3.3 skryje varování příkazového řádku VS Code (`code`).
- Vypnutá automatická aktivace `.venv` v terminálu (přerušovala `setup.bat`).
- `setup` 3.4 zapíše `settings.json` dřív, než nainstaluje panel, takže není potřeba znovu načítat okno.
- Návody přesunuty do `docs/`, `pyrightconfig.json` odstraněn.
- Složka **`pc/`**: falešný hardware (`_fake`), typové definice (`_stubs`), testy a simulace. Běží jen na PC.
- **`cpy sim`** (simulace v konzoli) a **`cpy test`** (unit testy).
- V panelu je blok „Na PC bez desky“ s tlačítky Simulace a Testy.

### 2.2 – 2026-11-26

- **Simulace a testy MicroPythonu na PC** (`mpy sim`, `mpy test`).
  - Falešný `machine` pro RP2040 s modelem Pico:edu v2 a obyčejného Pica.
  - Moduly `utime` a `micropython`; knihovna `picoed_v2_lib` běží beze změn.
- `setup.sh` 3.5 nabídne instalaci Pythonu (`apt`, `dnf`, `zypper`, `pacman`, `brew`).

### 2.3 – 2026-11-26

- Příkaz `select` vybere aktivní desku a zapamatuje si ji. Panel 0.3.1.

### 2.4 – 2026-11-26 až 27

- Podpora desky **Cytron MOTION 2350 Pro**.
- Cesty pro Pylance jsou zpět v `pyrightconfig.json`. Rozšíření pro CircuitPython totiž při každém spuštění přepisovalo `extraPaths` v `settings.json` na absolutní cesty do profilu.

### 2.5 – 2026-11-27

- **Rozpoznání Pico:ed v1 / v2**: test pinů GP0/GP1 s pull-down. Výsledek se pamatuje podle UID desky mimo projekt.
- Opravy pro **BBC micro:bit** v `mpy upload`, `list`, `wipe`, `check` a `reset`: plochý souborový systém, žádné podsložky. `main.py` je napsaný bez f-stringů.

### 2.6 – 2026-11-27

- `minify` zmenšuje soubory (`off` / `simple` / `full`, u micro:bitu i `max` = sloučení do `main.py`).
- Srozumitelná příčina selhání `mpremote` a odhad zaplnění úložiště micro:bitu.
- Návod `docs/MicroBit.md`.
- REPL: micro:bit se vrací z raw REPL. `Ctrl+C` ve Windows se neptá „Terminate batch job“.
- Soubor s konfliktem z gitu (`<<<<<<<`) zastaví nahrávání.

### 2.7 – 2026-11-28

- **Pravidla nahrávání v `.vscode/upload.toml`** (povolit / zakázat pro jednotlivé platformy a desky) nahrazují `.ignoreCopy`.
- Knihovny jsou ve třech složkách:
  - `lib/` pro obě platformy;
  - **`lib_cpy/`** pro CircuitPython;
  - **`lib_mpy/`** pro MicroPython.

  Na desce skončí všechny v `/lib`.
- Příkaz `files` ukáže, co se nahraje a proč se co vynechá.
- Když je disk `CIRCUITPY` jen pro čtení, deska se jednou sama restartuje.
- Testy všech příkazů (`.vscode/tests/test_deska.py`).
- `settings.toml` jen s vysvětlujícími komentáři.
- micro:bit:
  - `max` nahraje jen moduly, které `main.py` používá;
  - `boot.py` se nenahrává;
  - při chybě přenosu až 5 opakování.

### 2.8 – 2026-11-28

- **Simulace BBC micro:bitu na PC**: displej 5×5, tlačítka, `music`, `neopixel`, `radio`, `machine`. Volby `mpy sim --picoed / --pico / --microbit`.
- Typové definice pro micro:bit a jeden společný `time.pyi`.
- `setup.ps1` 3.6: `[OK]` vždy na konci řádku.
- 56 unit testů čistých funkcí `deska.py`, úklid nepoužitého kódu.

### 2.9 – 2026-11-29

**Pokrytí kódu testy**

- `cpy test --coverage` / `mpy test --coverage` vypíšou tabulku pokrytí.
- Volba `--html` navíc vytvoří barevnou stránku a otevře ji v prohlížeči.
- Měří se to, co jde na desku. Soubory, které žádný test nenačetl, mají 0 %.
- `setup` 3.7 instaluje `coverage`.

**Falešný `time` v CircuitPythonu**

- Řídí se simulovaným časem.
- Funkce `localtime`, `mktime` a `struct_time` počítají v UTC.
- `sleep()` zaokrouhluje na milisekundy.

**Graf (`cpy plot`, `mpy plot`)**

- Volby grafu:
  - závislost X/Y (`--x=N`);
  - výběr křivek (`--y=`);
  - druhá osa Y (`--y2=`);
  - každá hodnota ve vlastním panelu (`--split`).
- Řádek `#plot:` pojmenuje hodnoty.
- Řádek s jedním číslem se kreslí podle pořadí měření od 1.
- Návod pro studenty **`docs/Graf.md`** s obrázky.
- Příklad `docs/priklady/graf_motor.py` se simulovaným motorem kola a s testy.
- Celkem 183 testů šablony.

### 2.10 – 2026-11-30

Vznikla z praktického testu grafu na desce Pico:ed (CircuitPython 9.2.7).

**Oprava: jména hodnot v grafu**

- U prvního měření po otevření portu chyběla v legendě jména z `#plot:` (místo nich `2. cislo`).
- Příčina: CircuitPython po otevření portu pošle titulek terminálu, jehož začátek se ztratí; jeho zbytek (např. `9.2.7` a `ESC \`) se přilepí před řádek `#plot:`.
- Graf teď zbytek titulku z řádku zahodí. Unit testy používají bajty ze skutečných záznamů z desky.

**Uložení hodnot grafu**

- `cpy plot` / `mpy plot` ukládá každý přijatý řádek čísel do `data/graf_<datum>_<čas>.csv` (čárka, desetinná tečka, hlavička ze `#plot:`), průběžně během měření.
- `--save=jmeno` (do `data/jmeno.csv`), `--no-save`. Jiná jména `#plot:` = nový soubor, existující soubor se nepřepíše.
- `plot --file=soubor` / `--file=last` nakreslí uložené měření bez desky, se všemi volbami grafu.
- Nový příkaz `cpy excel` / `mpy excel` převede měření pro český Excel (`…_excel.csv`: středník, desetinná čárka, UTF-8 s BOM).
- `Graf.md`: kapitola 9 (ukládání, Excel, pořadí hledání souboru), ukázky skutečných měření `docs/priklady/graf_motor_rozjezd.csv` a `graf_motor_charakteristika.csv`.

**Další**

- Nový příkaz `mpy monitor [--restart]`, stejný jako `cpy monitor`.
- Celkem 203 testů šablony.

### 2.11 – 2026-11-30

**Monitor ukládá záznam**

- `cpy monitor` / `mpy monitor` ukládá všechno, co deska vypíše, do `data/monitor_<datum>_<čas>.txt` (`--save=jmeno`, `--no-save`), stejně jako graf ukládá měření. Text je stejný jako na obrazovce (bez řídicích sekvencí a zbytků titulku), zapisuje se průběžně, takže chybová hláška před pádem desky v záznamu zůstane.
- `plot --file` čte i záznam monitoru `.txt`, stejně jako živá data: text přeskočí, `#plot:` nastaví jména. `--file=last` bere nejnovější `.csv` i `.txt` v `data/`; `excel` převádí jen `.csv`.

**Oprava: `Ctrl+C` v monitoru**

- `Ctrl+C` ukončil `monitor`, ale `cmd.exe`, ve kterém běží `cpy.cmd` / `mpy.cmd`, se pak ptal `Terminate batch job (Y/N)?`. Monitor teď čte `Ctrl+C` (i `Ctrl+]`) jako klávesu, stejně jako REPL.
- Nový hardwarový test: `monitor --restart` v nové konzoli přes `.cmd` spouštěč, `Ctrl+C`, kontrola, že se cmd neptá a že vznikl záznam.
- Celkem 209 testů šablony bez desky (+ test monitoru na desce).

### 2.12 – 2026-11-30

**Jména desek a která deska je která**

- Nový příkaz `cpy name Robot1` / `mpy name Robot1`: jméno se uloží k UID čipu do `jmena_desek.json` u uživatele (vedle `hw_desek.json`). Platí pro CircuitPython i MicroPython, po `wipe` i po přehrání firmwaru, ale jen na tomto PC. Bez jména příkaz ukáže jména, `--clear` jméno zruší.
- Jméno ukazují `devices`, nabídka `select` i panel (pole `name` v `devices --json` začíná jménem, nová pole `label` a `uid`).
- `select Robot1` vybere desku jménem a uloží jméno, ne disk ani port. Deska se pak najde podle UID i po přepojení do jiného USB. Deska jiné platformy se vybrat nedá (`mpy select` desky s CircuitPythonem poradí `cpy select`).
- Nový příkaz `cpy identify` / `mpy identify` (zkratka `blink`): ukáže, se kterou deskou nástroj pracuje. Program se zastaví, bliká LED (Pico:ed navíc displej a projede na něm jméno desky nebo port, micro:bit ukáže srdíčko a jméno) a program se spustí znovu. Na disk se nic nezapisuje.

**`cpy check` pozná disk jen pro čtení**

- Disk `CIRCUITPY`, který deska ohlásila jako chráněný proti zápisu, `check` dřív hlásil jako v pořádku. Teď ho pozná bez pokusu o zápis (příznak svazku ve Windows, `statvfs` jinde) a jednou zkusí automatický restart desky jako `upload`. Když disk zamyká `boot.py`, poradí ho smazat.
- Testy na desce: `check` na disku, který restart odemkne, i na trvale zamčeném. Nová volba testů `--board K:` (disk, port nebo jméno) pustí testy jen na vybraných deskách.
- Celkem 229 testů šablony bez desky.

### 2.13 – 2026-12-01

**Katalog příkazů: nápověda na jednom místě**

- Popis všech příkazů je v `deska.py` jen jednou – v katalogu `COMMANDS_DOC` (skupina, krátký a podrobný popis, volby, příklady, co se má zeptat, co je nebezpečné). Texty jsou česky s diakritikou, `deska.py` je proto nově v UTF-8.
- Z katalogu vzniká přehled `cpy help` / `mpy help` (podle skupin), nová **podrobná nápověda** `cpy help <příkaz>` a `cpy <příkaz> --help`, JSON pro panel `deska.py commands --json` a **návody `docs/prikazy/<příkaz>.md`** (28 souborů, generuje `deska.py docs`).
- Test `CatalogTest` hlídá, že každý příkaz i každá volba má popis, že katalog nepopisuje nic, co nástroj neumí, a že `docs/prikazy/` odpovídá katalogu.

**Panel 0.4.0**

- Pod základními tlačítky rozbalovací seznam **Další příkazy** – všechny ostatní příkazy podle skupin, s hledáním. Klik spustí; příkaz s povinným parametrem se zeptá (soubor z projektu, deska, text).
- **ⓘ** u každého příkazu: nápověda přímo v panelu a **Podrobný návod** (`docs/prikazy/`).
- **Pravé tlačítko myši** (nativní menu VS Code): u příkazu Spustit / Spustit s volbami… / Nápověda / Podrobný návod / Kopírovat příkaz, u desky Vybrat / Která to je? / Pojmenovat… / Diagnostika / Otevřít disk.
- Nebezpečné příkazy se potvrzují v dialogu – smazání dat jako dřív, `flash` a `bootloader` (firmware) důraznějším varováním.
- V paletě příkazů nově „Všechny příkazy…“ a „Návody k příkazům“. Se starším `deska.py` bez katalogu panel funguje jako 0.3.
- `flash` nabídne soubory `.uf2` z projektu a **Vybrat soubor…** (okno začne ve Stažených souborech).

**Firmware v šabloně (`firmware/`)**

- Nejnovější stabilní firmware pro všechny desky kurzu: CircuitPython 10.3.2 (Pico:ed, Pico, Pico W, Pico 2, Pico 2 W, Cytron MOTION 2350 Pro), MicroPython 1.29.0 (Pico, Pico W, Pico 2, Pico 2 W; Pico:ed s MicroPythonem používá firmware pro Pico) a MicroPython 2.1.1 pro micro:bit. K tomu mazací firmware: `flash_nuke.uf2` (Raspberry Pi, RP2040) a `rp2350_flash_nuke.uf2` (Adafruit, RP2350). Zdroje a SHA-256 v `firmware/README.md`, celkem asi 20 MB.
- `cpy flash` a `cpy bootloader` nově znají i disk bootloaderu **`RP2350`** (dřív jen `RPI-RP2`), takže fungují i s Pico 2 a Cytronem.
- `cpy flash` odmítne soubor pro jiný čip, než má deska (RP2040 / RP2350) – zjistí ho z `boot_out.txt` ještě před přepnutím do bootloaderu, nebo z `INFO_UF2.TXT` na disku bootloaderu. Bootloader by takový soubor tiše ignoroval.
- Celkem 248 testů šablony bez desky.

### 2.14 – 2026-12-01

**micro:bit: nový firmware a přesný odhad místa**

- Měření micro:bitu zopakovaná na MicroPythonu 2.1.1 (`MicroBit.md`): úložiště 160 bloků po 126 B dat, soubor zabere (velikost + délka jména + 3) / 126 bloků; volná RAM po startu 64 320 B, import knihovny asi o 1,5 kB víc než na 2.0.0; f-řetězce pořád nefungují; chyby přenosu nezmizely.
- Odhad místa v `mpy list`, `mpy check` a `mpy upload` počítal režii souboru o 1 B menší a míchal bloky po 128 B s kapacitou v datových bajtech. Teď odpovídá desce přesně (ověřeno: odhad 3 019 B volna, zápis do plna 3 019 B).
- `firmware/README.md`: tabulka souborů, u kterých deska není v názvu (MicroPython pro Pico platí i pro Pico:ed, mazací firmware podle čipu), varování, že nahrání firmwaru do micro:bitu smaže soubory.

**Oprava: `cpy flash` hlásil jinou desku**

- Po nahrání MicroPythonu do Pica `flash` napsal „Firmware nahrán: … Pico 2 W“ – čekal na jakýkoli disk CIRCUITPY a ten měla jiná připojená deska. Teď čeká na nový disk nebo port nahrávané desky a u MicroPythonu řekne, na kterém portu se ozvala.
- Ověřeno na deskách: Pico 1.27.0 → 1.29.0 a micro:bit 2.0.0 → 2.1.1 z `firmware/`, HW testy 19/19 na obou.
- Celkem 251 testů šablony bez desky.

### 2.15 – 2026-12-01 (větev `develop`)

**Oprava panelu 0.4.1**

- Po první instalaci (testovací prostředí studenta, `setup.bat`) panel ukazoval jen základní tlačítka – bez Dalších příkazů, nápovědy ⓘ a nových menu; po restartu VS Code už fungoval. Příčina: VS Code obsah skrytého postranního panelu zahodí a při dalším zobrazení ho načte znovu, ale panel posílal katalog příkazů jen při prvním načtení. Panel 0.4.1 pošle tlačítka, desky i katalog pokaždé.
- `deska.py` se nemění (jen číslo verze).

---

## 7. Verze jednotlivých nástrojů

| Nástroj | Verze (datum commitu) |
|---|---|
| `copy.ps1` | 2025-02-22 (2025-02-24) → 2025-04-05 → 2025-04-27 → 2026-01-13 → nahrazen `deska.py` (2026-11-26) |
| `copy.sh` | 2025-02-22 (2025-04-05) → 2025-04-05 → 2026-01-13 → nahrazen `deska.py` (2026-11-26) |
| `setup.ps1` | 1.1 (2026-11-22) → 2.0 (2026-11-24) → 3.0 – 3.4 (2026-11-26) → 3.5 (2026-11-28) → 3.6 (2026-11-28) → 3.7 (2026-11-29) |
| `setup.sh` | 3.0 (2026-11-26) → 3.2 – 3.5 (2026-11-26) → 3.6 (2026-11-28) → 3.7 (2026-11-29) |
| `deska.py` | 2.0 – 2.4 (2026-11-26) → 2.5 – 2.6 (2026-11-27) → 2.7 – 2.8 (2026-11-28) → 2.9 (2026-11-29) → 2.10 – 2.12 (2026-11-30) → 2.13 – 2.15 (2026-12-01) |
| MicroPython & CircuitPython Panel | 0.2.2 (2026-11-22) → 0.3.0 (2026-11-26) → 0.3.1 (2026-11-26) → 0.4.0 – 0.4.1 (2026-12-01) |

# Počáteční pracovní adresář pro projekt ve VS Code s Pico:ed (CircuitPython & MicroPython)

Podrobné návody:
- 📘 **[Návod: Práce s MicroPythonem (GUI & CLI)](docs/MicroPython.md)**
- 📙 **[Návod: Práce s CircuitPythonem (GUI & CLI)](docs/CircuitPython.md)**
- 🟦 **[MicroPython na BBC micro:bitu: jak se chová a na co si dát pozor](docs/MicroBit.md)**
- 🔧 **[Jak fungují nástroje mpy a cpy (pro zvědavé a pro správce projektu)](docs/Nastroje.md)**
- 📈 **[Graf hodnot z desky: průběh v čase, závislost X/Y, jména hodnot (cpy plot, mpy plot)](docs/Graf.md)**
- 📖 **[Návody ke všem příkazům cpy a mpy (co dělají, volby, příklady)](docs/prikazy/README.md)**
- 💾 **[Firmware pro všechny desky kurzu a mazací firmware (CircuitPython 10.3.2, MicroPython 1.29.0)](firmware/README.md)**
- 🕘 **[Historie změn šablony (verze 1.0 – 2.14, běhy kurzu)](docs/Historie.md)**

Tento repozitář obsahuje výchozí připravenou strukturu pro vývoj v **CircuitPythonu** (desky Pico:ed v1 a v2) i **MicroPythonu** (Pico:ed v2, BBC micro:bit a Raspberry Pi Pico) v editoru **Visual Studio Code**.

## Rychlý start

1. Otevřete složku projektu ve VS Code.
2. Jednou spusťte **`setup.bat`** (Windows, dvojklikem) nebo **`./setup.sh`** (Linux, macOS).

   > ⚠️ **Na Linuxu a macOS je `./setup.sh` povinný.** Nastavení v `.vscode/settings.json` je připravené pro Windows a spouští nástroje příkazem `python`. Na Linuxu a macOS se Python 3 obvykle jmenuje `python3` a příkaz `python` neexistuje. `./setup.sh` nastavení přepíše na `python3`. Bez něj **nefunguje automatické nahrávání po `Ctrl+S`** ani tlačítka panelu. V panelu *Output* → *Run On Save* pak uvidíte chybu `python: command not found` (nebo `not found`).
   >
   > Po změně v `settings.json` (vlastní úprava, `git pull`) stačí znovu spustit `./setup.sh`, případně jen `python3 .vscode/deska.py vscode`.
   >
   > Když na Linuxu chybí Python 3 nebo balíček `python3-venv`, `./setup.sh` nabídne jejich instalaci (`apt`, `dnf`, `zypper`, `pacman`, na macOS `brew`) – po odpovědi `a` ji spustí přes `sudo`.
   >
   > Když `./setup.sh` hlásí `Permission denied`, spusťte ho jako **`bash setup.sh`**. Stává se to, když se projekt rozbalil na Windows a pak zkopíroval, nebo leží na flashce či disku s FAT/NTFS. Setup pak opraví i spouštěče `cpy.sh` a `mpy.sh`.
3. Připojte desku **datovým** USB kabelem a v terminálu (`Ctrl+~`) zjistěte, co je připojené:
   ```powershell
   .\cpy devices          # Windows PowerShell (na Linuxu: ./cpy.sh devices)
   ```
4. Pracujte podle typu desky:
   - **CircuitPython:** upravte `code.py` a stiskněte `Ctrl+S` – soubor se sám nahraje a spustí.
   - **MicroPython:** upravte `main.py` a klikněte na tlačítko **`MPY ^ Upload`** (nebo `.\mpy upload`), pak `.\mpy reset`.

## Simulace a testy na PC (bez desky)

Program jde vyzkoušet i bez robota. Moduly desky se nahradí falešnými verzemi ze složky `pc/_fake` – pro CircuitPython `board`, `digitalio`, `picoed`, `time`, …, pro MicroPython `machine`, `time`, `micropython` a pro BBC micro:bit `microbit`, `music`, `neopixel`, `radio`:

| Příkaz | Co dělá |
|---|---|
| **`.\cpy sim`** | spustí `code.py` (nebo jiný soubor: `.\cpy sim muj.py`) na PC. Čas běží skutečně a konzole vypisuje, co by dělal hardware: LED, text a obrázek na displeji, bzučák, NeoPixel. Klávesy `a` / `b` stisknou tlačítko A / B, `q` nebo `Ctrl+C` simulaci ukončí. |
| **`.\cpy test`** | spustí unit testy programu `code.py` z `pc/tests` (jen některé: `.\cpy test test_code`). Čas v testu sám neplyne – `time.sleep(5)` ho jen posune o 5 s – a test na konci kontroluje, co se s hardwarem dělo (např. `picoed.led.state_history`). S volbou **`--coverage`** navíc ukáže **pokrytí kódu**: kolik řádků programu a knihoven testy spustily a které ne; **`--html`** totéž jako stránku s obarveným kódem (`htmlcov/index.html`), která se sama otevře v prohlížeči. |
| **`.\mpy sim`** | totéž pro `main.py` (MicroPython). Simuluje se deska, která je připojená: s micro:bitem **BBC micro:bit v2** (modul `microbit`: displej 5 × 5, tlačítka A / B, piny, I2C; klávesa `l` = dotyk loga), jinak **Pico:ed v2** (falešný `machine`, knihovna `lib_mpy/picoed_v2_lib` běží beze změny). Jinou desku vybere `--microbit`, `--picoed` nebo `--pico` (Raspberry Pi Pico). |
| **`.\mpy test`** | unit testy programu `main.py` ze složky `pc/tests_mpy` (falešný `machine` má pro testy pomocné funkce, např. `machine.stiskni("a")`, `machine.historie(25)`). Testy běží na Pico:ed; test pro micro:bit si desku vybere sám – ukázka je v `pc/tests_mpy/test_main_py_microbit.py`. Pokrytí kódu: `--coverage`, `--html` (jako u `cpy test`). |

Simulace i testy používají **stejný falešný hardware** – co ukazuje simulace, to ověřují testy. Na Linuxu a macOS: `./cpy.sh sim`, `./mpy.sh sim`, … Podrobnosti: [docs/Nastroje.md](docs/Nastroje.md#10-simulace-a-testy-na-pc-složka-pc).

## Obsah projektu

| Soubor / složka | K čemu je |
|---|---|
| **`code.py`** | výchozí program pro **CircuitPython** (blikání LED, nápis na displeji) |
| **`main.py`** | výchozí program pro **MicroPython** |
| **`settings.toml`** | nastavení pro **CircuitPython** (vlastní hodnoty pro program přes `os.getenv()`, Wi-Fi, …); v kurzu zatím nepoužíváme – obsahuje jen komentáře s vysvětlením |
| **`docs/`** | podrobné návody: `CircuitPython.md`, `MicroPython.md`, `MicroBit.md`, `Nastroje.md`, `Graf.md`; příklady k návodům v `docs/priklady` (na desku se nenahrávají) |
| **`lib/`** | společné knihovny pro CircuitPython i MicroPython (na desce ve složce `/lib`) – popis všech tří složek je v [lib/README.md](lib/README.md) |
| **`lib_cpy/`** | knihovny jen pro CircuitPython (na desce také `/lib`) |
| **`lib_mpy/`** | knihovny jen pro MicroPython na Picu / Pico:edu (na desce `/lib`); `picoed_v2_lib/` je knihovna pro Pico:ed v2 (displej, tlačítka, LED, bzučák, ultrazvuk). Na BBC micro:bit se knihovny ze složek nenahrávají. |
| **`setup.bat`** / **`setup.sh`** | jednorázová příprava prostředí (spustí `.vscode/setup.ps1` / `.vscode/setup.sh`) |
| **`mpy.cmd`** / **`mpy.sh`** | spouštěč nástroje **`mpy`** pro MicroPython |
| **`cpy.cmd`** / **`cpy.sh`** | spouštěč nástroje **`cpy`** pro CircuitPython |
| **`pyrightconfig.json`** | nastavení nápovědy Pylance: kde hledat knihovny (`lib/`, `lib_cpy/`, `lib_mpy/`) a typové stuby (`pc/_stubs`) |
| **`pc/`** | všechno, co běží **jen na počítači** (na desku se nenahrává): falešný hardware `pc/_fake`, nápověda pro editor `pc/_stubs`, testy `pc/tests` (CircuitPython) a `pc/tests_mpy` (MicroPython) a simulace `pc/simulace` – viz [Simulace a testy na PC](#simulace-a-testy-na-pc-bez-desky) |
| **`.gitignore`** | co se neukládá do gitu |
| **`.venv/`** | Python knihovny projektu (`mpremote`, `python-minifier`, `matplotlib`, `coverage`). Vytvoří ho `setup.bat` / `setup.sh`; neukládá se do gitu a nenahrává se na desku. |

### Složka `.vscode/`

| Soubor | K čemu je |
|---|---|
| **`deska.py`** | **všechny nástroje v jednom souboru**: příkazy `mpy` (MicroPython přes `mpremote`), `cpy` (CircuitPython – přímý zápis na disk `CIRCUITPY`), přehled desek `devices`, graf hodnot `plot` a nastavení panelu `vscode`. Funguje stejně ve Windows, Linuxu i macOS. |
| **`setup.ps1`** / **`setup.sh`** | instalace Pythonu (Windows), virtuální prostředí `.venv` s knihovnami `mpremote`, `python-minifier`, `matplotlib` a `coverage`, rozšíření VS Code; nastavení panelu a Run on Save |
| **`settings.json`** | nastavení editoru, tlačítek panelu a Run on Save (tlačítka a Run on Save zapisuje `deska.py vscode`) |
| **`extensions.json`** | doporučená rozšíření VS Code |
| **`upload.toml`** | **co se nahrává na desku** – pro CircuitPython (`Ctrl+S`, `cpy upload`) i MicroPython (`mpy upload`); přehled bez desky: `.\cpy files`, `.\mpy files` |
| **`tests/`** | testy nástroje `deska.py` pro správce šablony (studenti je nepotřebují) |
| **`dist/micropython-panel.vsix`** | rozšíření s tlačítky v postranním panelu a ve stavovém řádku |

Dřívější samostatné skripty (`copy.ps1`, `copy.sh`, `upload.ps1`, `list.ps1`, `wipe.ps1`, `repl.ps1`, `utils.ps1`, `ploter.py`, `comStop.py`, ... – celkem 23 souborů) nahradil soubor `deska.py`. Odpovídající příkazy:

| Dříve | Nyní |
|---|---|
| `copy.ps1` / `copy.sh` (Run on Save) | `cpy save <soubor>` |
| `upload.ps1`, `upload_main.ps1`, `run_main.ps1` | `mpy upload`, `mpy main`, `mpy runmain` |
| `repl.ps1`, `list.ps1`, `wipe.ps1`, `check.ps1`, `setup_project.ps1` | `mpy repl`, `mpy list`, `mpy wipe`, `mpy check`, `mpy setup` |
| `ploter.py` | `cpy plot` / `mpy plot` |
| `comStop.py` | `cpy stop` (`--wait` = počká na připojení desky) |
| `zavislosti.bat` | instaluje `setup.bat` |

## Tlačítka v editoru

Rozšíření **MicroPython & CircuitPython Panel** přidá do levého svislého pruhu ikonu čipu. Postranní panel je **rychlý přístup k základním akcím**: má blok **MicroPython** a blok **CircuitPython**. Každý ukazuje připojenou desku (obnovuje se sám) a čtyři tlačítka. Blok, pro který není připojená deska, je ztlumený.

| Blok MicroPython | Blok CircuitPython | Ve stavovém řádku |
|---|---|---|
| ⬆ Nahrát projekt | ⬆ Nahrát projekt | ano (`MPY Upload`, `CPY Upload`) |
| ▶ Spustit main.py | ↻ Restartovat program | |
| ⌨ Konzole (REPL) | ⌨ Konzole (REPL) | ano (`MPY REPL`, `CPY REPL`) |
| 🗑 Smazat desku | 🗑 Smazat desku | – (před smazáním se VS Code zeptá) |

Třetí blok **Na PC bez desky** má tlačítka **▶ Simulace code.py** (`cpy sim`), **✓ Testy code.py** (`cpy test`), **▶ Simulace main.py** (`mpy sim`) a **✓ Testy main.py** (`mpy test`). Desku nepotřebuje, a proto se nikdy neztlumí. Viz [Simulace a testy na PC](#simulace-a-testy-na-pc-bez-desky).

Všechno ostatní (výpis souborů, graf, diagnostika, …) je v terminálu: `.\mpy help`, `.\cpy help`.

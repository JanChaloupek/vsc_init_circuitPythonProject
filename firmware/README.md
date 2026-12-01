# Firmware desek kurzu

Nejnovější stabilní firmware pro všechny desky, se kterými projekt počítá, a „mazací“ firmware pro záchranu desky. Na desku se z této složky nic nenahrává automaticky – firmware se nahrává ručně, jen když je potřeba (nová deska, přechod mezi CircuitPythonem a MicroPythonem, porucha).

> [!CAUTION]
> Nahrání firmwaru **přepíše program desky**. Soubory na desce (`code.py`, `main.py`, knihovny) většinou zůstanou, ale po přechodu mezi CircuitPythonem a MicroPythonem je potřeba projekt nahrát znovu. Mazací firmware smaže **úplně všechno**.

## Který soubor pro kterou desku

| Deska | Čip | CircuitPython 10.3.2 | MicroPython 1.29.0 |
|---|---|---|---|
| **ELECFREAKS Pico:ed** v1 i v2 | RP2040 | `adafruit-circuitpython-elecfreaks_picoed-en_US-10.3.2.uf2` | `RPI_PICO-20260824-v1.29.0.uf2` (ovladače Pico:ed jsou v `lib_mpy/picoed_v2_lib`) |
| **Raspberry Pi Pico** | RP2040 | `adafruit-circuitpython-raspberry_pi_pico-en_US-10.3.2.uf2` | `RPI_PICO-20260824-v1.29.0.uf2` |
| **Raspberry Pi Pico W** | RP2040 | `adafruit-circuitpython-raspberry_pi_pico_w-en_US-10.3.2.uf2` | `RPI_PICO_W-20260824-v1.29.0.uf2` |
| **Raspberry Pi Pico 2** | RP2350 | `adafruit-circuitpython-raspberry_pi_pico2-en_US-10.3.2.uf2` | `RPI_PICO2-20260824-v1.29.0.uf2` |
| **Raspberry Pi Pico 2 W** | RP2350 | `adafruit-circuitpython-raspberry_pi_pico2_w-en_US-10.3.2.uf2` | `RPI_PICO2_W-20260824-v1.29.0.uf2` |
| **Cytron MOTION 2350 Pro** | RP2350 | `adafruit-circuitpython-cytron_motion_2350_pro-en_US-10.3.2.uf2` | – |
| **BBC micro:bit v2** | nRF52833 | – | `micropython-microbit-v2.1.1.hex` |

CircuitPython je anglická verze (`en_US`) – hlášení chyb jsou anglicky, stejně jako na webu a v návodech Adafruit.

### Soubory, u kterých deska není v názvu

| Soubor | Pro desky | Proč |
|---|---|---|
| `RPI_PICO-20260824-v1.29.0.uf2` | Raspberry Pi Pico, **ELECFREAKS Pico:ed v1 i v2** | Pico:ed má stejný čip RP2040 a vlastní MicroPython nemá; displej, tlačítka a bzučák ovládají knihovny z `lib_mpy/picoed_v2_lib` |
| `RPI_PICO_W-20260824-v1.29.0.uf2` | Raspberry Pi Pico W | jen W má Wi-Fi; na Pico bez W firmware W nedávejte |
| `RPI_PICO2-20260824-v1.29.0.uf2` | Raspberry Pi Pico 2 | čip RP2350 |
| `RPI_PICO2_W-20260824-v1.29.0.uf2` | Raspberry Pi Pico 2 W | čip RP2350, Wi-Fi |
| `micropython-microbit-v2.1.1.hex` | BBC micro:bit **v2** (s logem a mikrofonem) | pro micro:bit v1 je jiný firmware (verze 1.x) |
| `flash_nuke.uf2` | čip RP2040: Raspberry Pi Pico, Pico W, **ELECFREAKS Pico:ed v1 i v2** | soubor má bloky i pro RP2350, ale pro Pico 2 a Cytron je určený `rp2350_flash_nuke.uf2` |
| `rp2350_flash_nuke.uf2` | čip RP2350: Raspberry Pi Pico 2, Pico 2 W, **Cytron MOTION 2350 Pro** | |

Firmware pro jiný čip `cpy flash` odmítne (pozná RP2040 a RP2350 v souboru i na desce), takže omylem nahrát Pico 2 firmware do Pico:ed nejde.

## Jak nahrát firmware (Pico, Pico:ed, Cytron)

**Deska teď běží s CircuitPythonem** (je vidět disk `CIRCUITPY`):

```powershell
.\cpy flash firmware\adafruit-circuitpython-elecfreaks_picoed-en_US-10.3.2.uf2
```

`cpy flash` desku sám přepne do režimu pro nahrání firmwaru (BOOTSEL), zkopíruje soubor a počká, až se deska vrátí. V panelu VS Code: **Další příkazy → flash** (zeptá se na soubor a pak varuje).

**Deska běží s MicroPythonem, nebo nic nedělá:**

1. Odpojte USB kabel.
2. Držte tlačítko **BOOTSEL** (u některých desek označené **BOOT**) a připojte kabel. Objeví se disk **`RPI-RP2`** (RP2040) nebo **`RP2350`**.
3. Nahrajte firmware: `.\cpy flash firmware\<soubor>.uf2`, nebo soubor jen přetáhněte na ten disk.

Po nahrání MicroPythonu se deska ovládá příkazy **`mpy`**, ne `cpy` (disk `CIRCUITPY` už se neobjeví).

## micro:bit

Soubor `micropython-microbit-v2.1.1.hex` přetáhněte na disk **`MICROBIT`**. Žlutá LED chvíli bliká, pak se micro:bit restartuje s MicroPythonem. Když se nahrání nepovede, objeví se na disku `FAIL.TXT` s důvodem. (`cpy flash` je jen pro desky s čipem RP2040 / RP2350.)

> [!WARNING]
> Nahrání firmwaru do micro:bitu **smaže všechny soubory na desce** (ověřeno 1. 12. 2026 při přechodu z 2.0.0 na 2.1.1). Pak projekt nahrajte znovu: `.\mpy upload`. U desek Pico a Pico:ed soubory po nahrání firmwaru zůstaly.

## Mazací firmware („nuke“) – když deska nejde oživit

Pomůže, když se po nahrání firmwaru neobjeví disk `CIRCUITPY`, deska se pořád restartuje, nebo je souborový systém poškozený. Mazací firmware **smaže celou paměť flash** (program, knihovny, nastavení i firmware) a deska pak znovu nabídne disk pro nahrání firmwaru.

| Soubor | Pro čipy | Odkud |
|---|---|---|
| `flash_nuke.uf2` | RP2040 (Pico, Pico W, Pico:ed); soubor obsahuje i bloky pro RP2350 | Raspberry Pi – odkaz z návodu Adafruit *Getting Started with Raspberry Pi Pico and CircuitPython* |
| `rp2350_flash_nuke.uf2` | RP2350 (Pico 2, Pico 2 W, Cytron MOTION 2350 Pro) | Adafruit – návody pro desky s RP2350 |

Postup: desku přepněte do BOOTSEL (viz výše), mazací soubor přetáhněte na disk `RPI-RP2` / `RP2350`, počkejte, až se disk znovu objeví (pár sekund), a nahrajte firmware CircuitPythonu nebo MicroPythonu. Pak znovu nahrajte projekt (`.\cpy setup` / `.\mpy setup`).

Smazat jen soubory na desce (bez firmwaru) jde i bez mazacího firmwaru: `.\cpy wipe` (`--format` přeformátuje disk), `.\mpy wipe`.

## Zdroje a kontrolní součty

Staženo 2026-12-01 z oficiálních stránek. Každý soubor `.uf2` byl zkontrolován (hlavičky všech bloků, rodina čipu podle desky).

| Soubor | Zdroj | SHA-256 |
|---|---|---|
| `adafruit-circuitpython-elecfreaks_picoed-en_US-10.3.2.uf2` | [circuitpython.org/board/elecfreaks_picoed](https://circuitpython.org/board/elecfreaks_picoed/) | `76fd7e22e1cb76e574ebf3ab2ef788830dd004eb733b3151e276888126b56f22` |
| `adafruit-circuitpython-raspberry_pi_pico-en_US-10.3.2.uf2` | [circuitpython.org/board/raspberry_pi_pico](https://circuitpython.org/board/raspberry_pi_pico/) | `e62df4b66a4f2f68c5920dbca151e1a2caccb66bd1de7545e8d3fe19cfc7b913` |
| `adafruit-circuitpython-raspberry_pi_pico_w-en_US-10.3.2.uf2` | [circuitpython.org/board/raspberry_pi_pico_w](https://circuitpython.org/board/raspberry_pi_pico_w/) | `c8c117622ce73a8d9ff665b635a8a6d968c9868b51b8fed6cbf448416bafa75a` |
| `adafruit-circuitpython-raspberry_pi_pico2-en_US-10.3.2.uf2` | [circuitpython.org/board/raspberry_pi_pico2](https://circuitpython.org/board/raspberry_pi_pico2/) | `9d3372b23115977950769363390f2f97dac8b8cc3eb6853be47d5911c988e875` |
| `adafruit-circuitpython-raspberry_pi_pico2_w-en_US-10.3.2.uf2` | [circuitpython.org/board/raspberry_pi_pico2_w](https://circuitpython.org/board/raspberry_pi_pico2_w/) | `c7c733c97938f427b32da2eca2476671e0d88810a407c56bc5f858240b7a4c7e` |
| `adafruit-circuitpython-cytron_motion_2350_pro-en_US-10.3.2.uf2` | [circuitpython.org/board/cytron_motion_2350_pro](https://circuitpython.org/board/cytron_motion_2350_pro/) | `e545a3d1f5fde9e194a74080ed2f00808ff2abc6fbd6772afc4a8ba880dee19a` |
| `RPI_PICO-20260824-v1.29.0.uf2` | [micropython.org/download/RPI_PICO](https://micropython.org/download/RPI_PICO/) | `e1160e602e277d85920adb5fe741435edccba9ba6ecadc85fdab75252eeff4e9` |
| `RPI_PICO_W-20260824-v1.29.0.uf2` | [micropython.org/download/RPI_PICO_W](https://micropython.org/download/RPI_PICO_W/) | `f918c0a082c6daf53e27998b7f990ba5f065db2e298b21a34024532a20786794` |
| `RPI_PICO2-20260824-v1.29.0.uf2` | [micropython.org/download/RPI_PICO2](https://micropython.org/download/RPI_PICO2/) | `6bfc5d110f293870f60150468dfeec8aec5323b57415a0b9a86e6c334e876e93` |
| `RPI_PICO2_W-20260824-v1.29.0.uf2` | [micropython.org/download/RPI_PICO2_W](https://micropython.org/download/RPI_PICO2_W/) | `c49c7ed93eb7eeaaa78436b17bd4329e5d4ccbaebc1e79503ad75e0a29c4530e` |
| `micropython-microbit-v2.1.1.hex` | [github.com/microbit-foundation/micropython-microbit-v2/releases](https://github.com/microbit-foundation/micropython-microbit-v2/releases/tag/v2.1.1) | `5bd5d4584a5caae740a66d38f93651968569dd4b52f4bc132ebf3c6fdf3847ac` |
| `flash_nuke.uf2` | [datasheets.raspberrypi.com/soft/flash_nuke.uf2](https://datasheets.raspberrypi.com/soft/flash_nuke.uf2) | `f3c3b6a62d2d7e944f336bc2ec73393f00adfbb56b6fa7440ba7ee3d5ad5b49d` |
| `rp2350_flash_nuke.uf2` | [Adafruit (návod pro Metro RP2350)](https://learn.adafruit.com/minesweeper-on-metro-rp2350/install-circuitpython) | `9ac8469e19b6225a3c6f3f309f4c831b9ca0f2eecbc5d92fe6a5ac6187ca839f` |

Kontrola po stažení (PowerShell): `Get-FileHash firmware\<soubor>`.

**Nová verze firmwaru:** nahraďte soubor v této složce, upravte tabulky výše a starý soubor smažte (firmware je v gitu, každá verze ho zvětší asi o 2 MB). Desky ESP32, Seeed XIAO RP2040 a Adafruit Feather RP2040 projekt jen rozpozná – firmware pro ně tu není (ESP32 se nahrává nástrojem esptool, ne kopírováním).

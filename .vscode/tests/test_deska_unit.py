r"""Unit testy cistych funkci .vscode/deska.py (bez desky, bez spousteni CLI).

Pro spravce sablony. Testuji se funkce s nejvic logikou, ktere nepotrebuji
hardware: masky a pravidla nahravani (upload.toml), zmenseni zdrojaku,
slouceni programu pro mpy minify max, vyber profilu desky podle USB,
data grafu (parse_values, SeriesBuffer, PlotReader), soubory pro pokryti
kodu a otevirani prohlizece.

Spousti je i test_deska.py (cast "unit"). Samostatne z korene projektu:

    .venv\Scripts\python .vscode\tests\test_deska_unit.py
    .venv\Scripts\python .vscode\tests\test_deska_unit.py -v
    .venv\Scripts\python .vscode\tests\test_deska_unit.py UploadCheckTest

Kazdy test ma vlastni docasny projekt: deska.PROJECT, UPLOAD_RULES
a PROJECT_SETTINGS se presmeruji do nej a vnitrni cache deska.py se vymazou.
Bez jine konfigurace plati upload.toml ze sablony - testuji se tak zaroven
skutecna pravidla, ktera dostanou studenti.
"""
import contextlib
import importlib.util
import io
import json
import math
import os
import shutil
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
VSCODE = HERE.parent
TEMPLATE_RULES = VSCODE / "upload.toml"


def _load_deska():
    spec = importlib.util.spec_from_file_location("deska", VSCODE / "deska.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["deska"] = mod
    spec.loader.exec_module(mod)
    return mod


D = _load_deska()
HAS_MINIFIER = importlib.util.find_spec("python_minifier") is not None


class ProjektTest(unittest.TestCase):
    """Zaklad: docasny projekt s .vscode/upload.toml (ze sablony, nebo RULES)."""

    RULES = None                # text upload.toml; None = upload.toml sablony

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="deska_unit_"))
        self.addCleanup(shutil.rmtree, self.root, True)
        vs = self.root / ".vscode"
        vs.mkdir()
        saved = {k: getattr(D, k) for k in ("PROJECT", "HERE", "UPLOAD_RULES", "PROJECT_SETTINGS")}
        self.addCleanup(lambda: [setattr(D, k, v) for k, v in saved.items()])
        D.PROJECT, D.HERE = self.root, vs
        D.UPLOAD_RULES, D.PROJECT_SETTINGS = vs / "upload.toml", vs / "deska.json"
        if self.RULES is None:
            shutil.copyfile(TEMPLATE_RULES, D.UPLOAD_RULES)
        else:
            self.set_rules(self.RULES)
        self.clear_caches()
        self.addCleanup(self.clear_caches)

    @staticmethod
    def clear_caches():
        for cache in (D._RULES, D._MASKS, D._MINIFIED, D._MINIFY_FAILED):
            cache.clear()

    def set_rules(self, text):
        D.UPLOAD_RULES.write_text(textwrap.dedent(text), encoding="utf-8")
        D._RULES.clear()

    def set_settings(self, data):
        D.PROJECT_SETTINGS.write_text(json.dumps(data), encoding="utf-8")

    def write(self, rel, content=""):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(textwrap.dedent(content), encoding="utf-8")
        return path


def quiet():
    """Zachyti vystup (warn / say) - vraci StringIO s textem."""
    buf = io.StringIO()
    return buf, contextlib.redirect_stdout(buf)


# ------------------------------------------------------------
# Masky (upload.toml, minify_exclude)
# ------------------------------------------------------------
class MaskMatchTest(unittest.TestCase):
    def setUp(self):
        D._MASKS.clear()

    def check(self, mask, yes=(), no=()):
        for rel in yes:
            self.assertTrue(D.mask_match(mask, rel), f"{mask!r} ma sedet na {rel!r}")
        for rel in no:
            self.assertFalse(D.mask_match(mask, rel), f"{mask!r} nema sedet na {rel!r}")

    def test_jmeno_bez_lomitka_kdekoliv(self):
        self.check("main.py", yes=["main.py", "pc/main.py", "a/b/main.py"],
                   no=["xmain.py", "main.pyc", "main.py/x"])

    def test_lomitko_na_zacatku_od_korene(self):
        self.check("/main.py", yes=["main.py"], no=["pc/main.py"])

    def test_hvezdicka_v_koreni_jen_soubory_korene(self):
        self.check("/*", yes=["code.py", "settings.toml"], no=["lib/x.py", "pc/a/b.py"])

    def test_slozka_s_lomitkem_na_konci(self):
        self.check("lib/", yes=["lib/x.py", "lib/pkg/y.py"],
                   no=["lib", "lib_cpy/x.py", "pc/lib/x.py", "library/x.py"])

    def test_pripona_kdekoliv(self):
        self.check("*.md", yes=["README.md", "docs/a.md", "a/b/c.md"], no=["md", "a.mdx"])

    def test_hvezdicka_neprechazi_pres_slozky(self):
        self.check("lib/*.py", yes=["lib/x.py"], no=["lib/a/x.py"])

    def test_dve_hvezdicky_pres_slozky(self):
        self.check("lib/**/*.py", yes=["lib/x.py", "lib/a/x.py", "lib/a/b/x.py"], no=["lib/x.txt", "x.py"])
        self.check("docs/**", yes=["docs/a", "docs/a/b.png"], no=["docs"])

    def test_otaznik_jeden_znak(self):
        self.check("a?.py", yes=["ab.py", "x/a1.py"], no=["a.py", "abc.py"])
        self.check("/lib?x.py", yes=["lib_x.py"], no=["lib/x.py"])       # ? neprechazi pres slozky

    def test_bez_ohledu_na_velikost_pismen(self):
        self.check("*.MD", yes=["readme.md", "README.Md"])
        self.check("/Lib/", yes=["lib/x.py"])

    def test_specialni_znaky_doslova(self):
        self.check("a+b.py", yes=["a+b.py"], no=["aab.py"])
        self.check("a.py", yes=["a.py"], no=["aXpy"])
        self.check("(x)[1].py", yes=["(x)[1].py"], no=["x1.py"])

    def test_slozka_cela_zakazana(self):
        self.assertTrue(D._mask_covers_dir("docs/", "docs"))
        self.assertTrue(D._mask_covers_dir("**/test/", "a/b/test"))
        self.assertFalse(D._mask_covers_dir("lib/", "lib_cpy"))
        self.assertFalse(D._mask_covers_dir("*.md", "docs"))         # maska souboru slozku nezakazuje
        self.assertFalse(D._mask_covers_dir("lib/", "pc/lib"))

    def test_maska_muze_povolit_neco_ve_slozce(self):
        self.assertTrue(D._mask_may_enable("main.py", "pc"))         # bez lomitka - kdekoliv
        self.assertFalse(D._mask_may_enable("/*", "pc"))             # jen soubory v koreni
        self.assertTrue(D._mask_may_enable("lib/", "lib"))
        self.assertTrue(D._mask_may_enable("lib/", "lib/pkg"))
        self.assertFalse(D._mask_may_enable("lib/", "pc"))
        self.assertTrue(D._mask_may_enable("lib/*.py", "lib"))
        self.assertFalse(D._mask_may_enable("lib/*.py", "lib/pkg"))  # * jen v jedne casti cesty
        self.assertTrue(D._mask_may_enable("lib/**/*.py", "lib/a/b"))
        self.assertTrue(D._mask_may_enable("L*/", "lib"))


# ------------------------------------------------------------
# Nacteni upload.toml
# ------------------------------------------------------------
class LoadRulesTest(ProjektTest):
    RULES = "[all]\n"

    def test_pravidla_sablony_jdou_nacist(self):
        shutil.copyfile(TEMPLATE_RULES, D.UPLOAD_RULES)
        D._RULES.clear()
        rules = D.load_upload_rules()
        self.assertIn("/*", rules["all"]["enable"])
        self.assertIn("micropython.microbit", rules)
        self.assertIn("micropython.pico", rules)

    def test_jedna_maska_jako_retezec_a_zpetna_lomitka(self):
        self.set_rules('[all]\nenable = "lib\\\\"\ndisable = ["docs\\\\a.md", "  ", "/"]\n')
        rules = D.load_upload_rules()
        self.assertEqual(rules["all"], {"enable": ["lib/"], "disable": ["docs/a.md"]})

    def test_vysledek_se_pamatuje(self):
        first = D.load_upload_rules()
        self.set_rules('[all]\nenable = ["x"]\n')
        D._RULES["rules"] = first
        self.assertIs(D.load_upload_rules(), first)

    def assertBadRules(self, text, *parts):
        self.set_rules(text)
        with self.assertRaises(D.CpyError) as cm:
            D.load_upload_rules()
        for p in parts:
            self.assertIn(p, str(cm.exception))

    def test_neznama_sekce(self):
        self.assertBadRules("[circutpython]\nenable = []\n", "neznama sekce [circutpython]")
        self.assertBadRules("[micropython.esp32]\nenable = []\n", "[micropython.esp32]")

    def test_neznamy_klic(self):
        self.assertBadRules('[all]\nenabled = ["x"]\n', "neznamy klic 'enabled'")

    def test_spatny_typ_hodnoty(self):
        self.assertBadRules("[all]\nenable = 5\n", "musi byt seznam masek")
        self.assertBadRules("[all]\nenable = [1, 2]\n", "musi byt seznam masek")

    def test_klic_mimo_sekci(self):
        self.assertBadRules('enable = ["x"]\n', "neni v zadne sekci")

    def test_chyba_v_zapisu_toml(self):
        self.assertBadRules("[all]\nenable = [x]\n", "chyba v zapisu")

    def test_chybejici_soubor(self):
        D.UPLOAD_RULES.unlink()
        with self.assertRaises(D.CpyError) as cm:
            D.load_upload_rules()
        self.assertIn("Chybi soubor s pravidly", str(cm.exception))

    def test_stary_soubor_s_pravidly_upozorni(self):
        (D.HERE / ".ignoreCopy").write_text("x", encoding="utf-8")
        buf, ctx = quiet()
        with ctx:
            D.load_upload_rules()
        self.assertIn(".ignoreCopy se uz nepouziva", buf.getvalue())


# ------------------------------------------------------------
# Co se nahraje (pravidla sablony)
# ------------------------------------------------------------
class UploadCheckTest(ProjektTest):
    def ok(self, rel, profile, expected, why_part=""):
        res, why = D.upload_check(rel, profile)
        self.assertEqual(res, expected, f"{profile}: {rel} -> {res} ({why})")
        if why_part:
            self.assertIn(why_part, why)

    def test_circuitpython(self):
        self.ok("code.py", "cpy", True, 'enable "/*" v [all]')
        self.ok("settings.toml", "cpy", True)
        self.ok("main.py", "cpy", False, 'disable "/main.py" v [circuitpython]')
        self.ok("lib/motor.py", "cpy", True, 'enable "lib/" v [circuitpython]')
        self.ok("lib_cpy/x.py", "cpy", True)
        self.ok("lib_mpy/x.py", "cpy", False, "nepovoleno")

    def test_pico(self):
        self.ok("main.py", "pico", True)
        self.ok("boot.py", "pico", True)
        self.ok("code.py", "pico", False, 'disable "/code.py" v [micropython]')
        self.ok("settings.toml", "pico", False)
        self.ok("lib/x.py", "pico", True)
        self.ok("lib_mpy/x.py", "pico", True)
        self.ok("lib_cpy/x.py", "pico", False)

    def test_microbit(self):
        self.ok("main.py", "microbit", True)
        self.ok("robot.py", "microbit", True)
        self.ok("boot.py", "microbit", False, "[micropython.microbit]")
        self.ok("lib/x.py", "microbit", False, "nepovoleno")
        self.ok("lib_mpy/x.py", "microbit", False)

    def test_jina_micropython_deska(self):
        self.ok("main.py", "mpy", True)
        self.ok("lib/x.py", "mpy", False)

    def test_spolecne_zakazy(self):
        for profile in ("cpy", "pico", "microbit"):
            self.ok("README.md", profile, False, 'disable "*.md" v [all]')
            self.ok("setup.bat", profile, False)
            self.ok("pyrightconfig.json", profile, False)
            self.ok("pc/sim.py", profile, False, "nepovoleno")
            self.ok("docs/a.png", profile, False)

    def test_pevne_pojistky(self):
        for profile in ("cpy", "pico"):
            self.ok(".vscode/deska.py", profile, False, "skryta polozka")
            self.ok(".gitignore", profile, False, "skryta polozka")
            self.ok("lib/.hidden.py", profile, False, "skryta polozka")
            self.ok("lib/__pycache__/x.py", profile, False, "__pycache__")
            self.ok("lib/x.pyc", profile, False, "x.pyc")
            self.ok("boot_out.txt", profile, False, "boot_out.txt")

    def test_mpy_podle_platformy(self):
        self.write("lib/c.mpy", b"C\x06\x00")
        self.write("lib/m.mpy", b"M\x06\x00")
        self.write("lib/nic.mpy", b"")
        self.ok("lib/c.mpy", "cpy", True)
        self.ok("lib/m.mpy", "cpy", False, ".mpy pro MicroPython")
        self.ok("lib/m.mpy", "pico", True)
        self.ok("lib/c.mpy", "pico", False, ".mpy pro CircuitPython")
        self.ok("lib/nic.mpy", "pico", True)                        # neznamy obsah - rozhodnou pravidla
        self.ok("m.mpy", "microbit", False, "micro:bit predprelozene")

    def test_slozky(self):
        def dir_ok(rel, profile, expected, why_part=""):
            res, why = D.upload_dir_check(rel, profile)
            self.assertEqual(res, expected, f"{profile}: {rel}/ -> {res} ({why})")
            self.assertIn(why_part, why)

        dir_ok("lib", "cpy", True)
        dir_ok("lib/pkg", "cpy", True)
        dir_ok("lib_mpy", "cpy", False, "nepovoleno")
        dir_ok("lib_cpy", "pico", False, "nepovoleno")
        dir_ok("lib", "microbit", False, "nepovoleno")
        dir_ok("pc", "cpy", False, "nepovoleno")
        dir_ok(".venv", "cpy", False, "skryta polozka")
        dir_ok("lib/__pycache__", "pico", False, "__pycache__")


class UploadCustomRulesTest(ProjektTest):
    RULES = """
        [all]
        enable = ["docs/", "*.txt", "lib/"]
        disable = ["docs/", "tajne.txt", "lib/test/"]

        [micropython.pico]
        disable = ["*.txt"]
        """

    def test_zakaz_vyhrava(self):
        self.assertEqual(D.upload_check("docs/a.txt", "cpy")[0], False)
        self.assertEqual(D.upload_check("tajne.txt", "cpy"), (False, 'disable "tajne.txt" v [all]'))
        self.assertEqual(D.upload_check("data.txt", "cpy"), (True, 'enable "*.txt" v [all]'))

    def test_zakaz_v_sekci_desky(self):
        self.assertEqual(D.upload_check("data.txt", "pico"), (False, 'disable "*.txt" v [micropython.pico]'))
        self.assertTrue(D.upload_check("data.txt", "microbit")[0])

    def test_zakazana_slozka_se_neprochazi(self):
        self.assertEqual(D.upload_dir_check("docs", "cpy"), (False, 'disable "docs/" v [all]'))
        self.assertEqual(D.upload_dir_check("lib/test", "cpy")[0], False)
        self.assertEqual(D.upload_dir_check("lib", "cpy"), (True, ""))
        self.assertTrue(D.upload_dir_check("pc", "cpy")[0])       # *.txt muze byt kdekoliv


class ProjectWalkTest(ProjektTest):
    def test_poradi_knihovny_pak_ostatni_pak_program(self):
        for rel in ("code.py", "main.py", "a.py", "README.md", "lib/z.py", "lib_cpy/y.py",
                    "lib_mpy/m.py", "pc/sim.py", "lib/__pycache__/z.cpython-314.pyc"):
            self.write(rel, "x = 1\n")
        files, skipped = D.project_walk("cpy")
        self.assertEqual(files, ["lib/z.py", "lib_cpy/y.py", "a.py", "code.py"])
        names = dict(skipped)
        self.assertIn("pc/", names)
        self.assertIn("lib_mpy/", names)
        self.assertIn("lib/__pycache__/", names)
        self.assertIn("README.md", names)
        self.assertIn("main.py", names)
        self.assertEqual(D.project_walk("pico")[0], ["lib/z.py", "lib_mpy/m.py", "a.py", "main.py"])

    def test_cesty_na_desce_a_kolize(self):
        self.assertEqual(D.board_path("lib_cpy/a/b.py"), "lib/a/b.py")
        self.assertEqual(D.board_path("pc/x.py"), "pc/x.py")
        out, problems = D.board_layout(["lib/x.py", "lib_mpy/X.py", "main.py"], "pico")
        self.assertEqual(out["lib_mpy/X.py"], "lib/X.py")
        self.assertEqual(len(problems), 1)
        self.assertIn("pod stejnym jmenem", problems[0])
        _out, problems = D.board_layout(["main.py", "lib_mpy/x.py"], "microbit")
        self.assertEqual(len(problems), 1)
        self.assertIn("micro:bit nema slozky", problems[0])

    def test_pokryti_meri_jen_to_co_jde_na_desku(self):
        for rel in ("code.py", "main.py", "a.py", "settings.toml", "lib/z.py", "lib_cpy/y.py",
                    "lib_mpy/m.py", "pc/tests/test_a.py", "pc/_fake/board.py", "docs/x.py"):
            self.write(rel, "x = 1\n")
        self.assertEqual(D.pc_coverage_files("cpy"), ["a.py", "code.py", "lib/z.py", "lib_cpy/y.py"])
        # MicroPython: Pico (lib/, lib_mpy/) i micro:bit (jen koren) dohromady
        self.assertEqual(D.pc_coverage_files("mpy"), ["a.py", "lib/z.py", "lib_mpy/m.py", "main.py"])


# ------------------------------------------------------------
# Zmenseni zdrojaku (python-minifier)
# ------------------------------------------------------------
SRC = b'''"""Dokumentace modulu."""
# komentar, ktery zmizi
POCET = 3


def secti(dlouhy_nazev_promenne, druhy_dlouhy_nazev=2):
    """Dokumentace funkce."""
    vysledek_souctu = dlouhy_nazev_promenne + druhy_dlouhy_nazev   # dalsi komentar
    return vysledek_souctu * POCET
'''


def run_src(data):
    ns = {}
    exec(compile(data.decode("utf-8"), "<zmenseno>", "exec"), ns)
    return ns


@unittest.skipUnless(HAS_MINIFIER, "chybi python-minifier (setup.bat)")
class MinifyTest(ProjektTest):
    def test_simple_necha_jmena(self):
        out = D.minify_source(SRC, "m.py", "simple")
        text = out.decode("utf-8")
        self.assertLess(len(out), len(SRC))
        for gone in ("komentar", "Dokumentace"):
            self.assertNotIn(gone, text)
        for kept in ("secti", "dlouhy_nazev_promenne", "vysledek_souctu", "POCET"):
            self.assertIn(kept, text)
        self.assertEqual(run_src(out)["secti"](1), 9)

    def test_full_prejmenuje_jen_lokalni(self):
        out = D.minify_source(SRC, "m.py", "full")
        text = out.decode("utf-8")
        self.assertNotIn("vysledek_souctu", text)
        self.assertIn("secti", text)                    # vidi ho jine moduly
        self.assertIn("POCET", text)
        ns = run_src(out)
        self.assertEqual(ns["secti"](1), 9)
        self.assertEqual(ns["secti"](dlouhy_nazev_promenne=1, druhy_dlouhy_nazev=0), 3)

    def test_minify_keep(self):
        self.set_settings({"minify_keep": ["vysledek_souctu", "neni-jmeno", 5]})
        self.assertEqual(D.minify_keep(), ["vysledek_souctu"])
        out = D.minify_source(SRC, "m.py", "full").decode("utf-8")
        self.assertIn("vysledek_souctu", out)

    def test_chyba_v_syntaxi_vrati_puvodni_a_upozorni_jednou(self):
        bad = b"def f(:\n    pass\n"
        buf, ctx = quiet()
        with ctx:
            self.assertEqual(D.minify_source(bad, "spatny.py"), bad)
            self.assertEqual(D.minify_source(bad, "spatny.py", "full"), bad)
        self.assertEqual(buf.getvalue().count("spatny.py nejde zmensit"), 1)

    def test_vysledek_se_pamatuje(self):
        self.assertIs(D.minify_source(SRC, "m.py"), D.minify_source(SRC, "m.py"))

    def test_board_bytes_bom_a_vyrazene_soubory(self):
        self.write("robot.py", D.UTF8_BOM + SRC)
        self.write("main.py", SRC)
        self.write("lib/ladim.py", SRC)
        self.assertEqual(D.board_bytes(self.root / "robot.py", "mpy"), SRC)     # minify vypnute: jen bez BOM
        self.set_settings({"minify": {"mpy": "full", "cpy": True}, "minify_exclude": ["lib/ladim.py"]})
        self.assertLess(len(D.board_bytes(self.root / "robot.py", "mpy")), len(SRC))
        self.assertEqual(D.board_bytes(self.root / "main.py", "mpy"), SRC)      # NO_MINIFY
        self.assertEqual(D.board_bytes(self.root / "lib/ladim.py", "mpy"), SRC)
        self.assertEqual(D.minify_enabled("cpy"), "simple")                     # true = simple
        self.set_settings({"minify": {"mpy": "max"}})
        out = D.board_bytes(self.root / "robot.py", "mpy").decode("utf-8")
        self.assertIn("secti", out)                     # jednotlivy soubor nikdy s rename_globals

    def test_minify_enabled_nezname_hodnoty(self):
        for value, expected in ((False, ""), ("on", "simple"), ("full", "full"), ("max", "max"),
                                ("turbo", ""), (1, "")):
            self.set_settings({"minify": {"mpy": value}})
            self.assertEqual(D.minify_enabled("mpy"), expected, value)
        D.PROJECT_SETTINGS.write_text("{rozbity json", encoding="utf-8")
        self.assertEqual(D.minify_enabled("mpy"), "")


# ------------------------------------------------------------
# Slouceni programu (mpy minify max)
# ------------------------------------------------------------
class MergeTest(ProjektTest):
    def merge(self, *rels):
        files = [self.root / r for r in rels]
        return D.mp_merge_program(self.root / "main.py", files)

    def run_merged(self, src):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(compile(src, "<main.py>", "exec"), {"__name__": "__main__"})
        return buf.getvalue()

    def assertMergeError(self, part, *rels):
        with self.assertRaises(D.CpyError) as cm:
            self.merge(*rels)
        self.assertIn(part, str(cm.exception))

    def test_slouci_moduly_i_neprimo(self):
        self.write("main.py", """\
            import math
            from robot import jed, RYCHLOST as R
            print(jed(2), R, math.floor(1.5))
            """)
        self.write("robot.py", """\
            import math
            from motor import otoc
            RYCHLOST = 5
            def jed(n):
                return otoc(n) + RYCHLOST
            """)
        self.write("lib/motor.py", """\
            def otoc(n):
                return n * 10
            if __name__ == "__main__":
                print("test modulu")
            """)
        self.write("nepouzity.py", "def nic():\n    pass\n")
        src, merged = self.merge("main.py", "robot.py", "lib/motor.py", "nepouzity.py")
        self.assertEqual([p.name for p in merged], ["motor.py", "robot.py"])
        self.assertEqual(src.count("import math"), 1)
        self.assertNotIn("from robot", src)
        self.assertNotIn("from motor", src)
        self.assertNotIn("nic", src)
        self.assertNotIn("test modulu", src)
        self.assertIn("R = RYCHLOST", src)
        self.assertEqual(self.run_merged(src), "25 5 1\n")

    def test_main_guard_programu_zustane(self):
        self.write("main.py", "from a import f\nif __name__ == '__main__':\n    print(f())\n")
        self.write("a.py", "def f():\n    return 'ok'\n")
        src, _ = self.merge("main.py", "a.py")
        self.assertEqual(self.run_merged(src), "ok\n")

    def test_koren_ma_prednost_pred_knihovnou(self):
        self.write("main.py", "from a import KDO\nprint(KDO)\n")
        self.write("a.py", "KDO = 'koren'\n")
        self.write("lib_mpy/a.py", "KDO = 'knihovna'\n")
        src, merged = self.merge("main.py", "lib_mpy/a.py", "a.py")
        self.assertEqual([p.relative_to(self.root).as_posix() for p in merged], ["a.py"])
        self.assertEqual(self.run_merged(src), "koren\n")

    def test_balicek_ve_slozce_zustane_importem(self):
        self.write("main.py", "from pkg.sub import x\n")
        self.write("lib/pkg/sub.py", "x = 1\n")
        src, merged = self.merge("main.py", "lib/pkg/sub.py")
        self.assertEqual(merged, [])
        self.assertIn("from pkg.sub import x", src)

    def test_vyrazeny_modul_se_neslucuje(self):
        self.set_settings({"minify_exclude": ["ladim.py"]})
        self.write("main.py", "from ladim import x\n")
        self.write("ladim.py", "x = 1\n")
        src, merged = self.merge("main.py", "ladim.py")
        self.assertEqual(merged, [])
        self.assertIn("from ladim import x", src)

    def test_nesloucitelne_importy(self):
        self.write("a.py", "x = 1\n")
        self.write("main.py", "import a\nprint(a.x)\n")
        self.assertMergeError("'import a' nejde sloucit", "main.py", "a.py")
        self.write("main.py", "def f():\n    from a import x\n    return x\n")
        self.assertMergeError("uvnitr funkce / podminky", "main.py", "a.py")
        self.write("main.py", "from a import *\n")
        self.assertMergeError("import *", "main.py", "a.py")
        self.write("main.py", "from . import a\n")
        self.assertMergeError("relativni import", "main.py", "a.py")

    def test_kruhovy_import(self):
        self.write("main.py", "from a import x\n")
        self.write("a.py", "from b import y\nx = 1\n")
        self.write("b.py", "from a import x\ny = 2\n")
        self.assertMergeError("kruhovy import __main__ -> a -> b -> a", "main.py", "a.py", "b.py")

    def test_stejne_jmeno_ve_dvou_modulech(self):
        self.write("main.py", "from a import f\nfrom b import g\n")
        self.write("a.py", "def f():\n    pass\nPOMOC = 1\n")
        self.write("b.py", "def g():\n    pass\nPOMOC = 2\n")
        self.assertMergeError("jmeno 'POMOC' je v a.py i v b.py", "main.py", "a.py", "b.py")

    def test_chyba_v_syntaxi_a_konflikt_z_gitu(self):
        self.write("main.py", "from a import x\n")
        self.write("a.py", "x = (\n")
        self.assertMergeError("a.py:", "main.py", "a.py")
        self.write("a.py", "<<<<<<< HEAD\nx = 1\n=======\nx = 2\n>>>>>>> vetev\n")
        self.assertMergeError("na radku 1 je neukonceny konflikt z gitu", "main.py", "a.py")


class MaxUnusedTest(ProjektTest):
    def test_nepouzite_moduly(self):
        self.write("main.py", "def start():\n    import robot\n")       # import kdekoliv v kodu
        self.write("robot.py", "try:\n    from motor import otoc\nexcept ImportError:\n    pass\n")
        self.write("lib/motor.py", "x = 1\n")
        self.write("lib_mpy/senzor.py", "x = 1\n")
        self.write("stary.py", "x = 1\n")
        self.write("lib/pkg/__init__.py", "x = 1\n")
        files = ["main.py", "robot.py", "lib/motor.py", "lib_mpy/senzor.py", "stary.py",
                 "lib/pkg/__init__.py", "boot.py", "code.py", "data.txt"]
        self.assertEqual(D.mp_max_unused(files), ["lib_mpy/senzor.py", "stary.py"])

    def test_vyrazene_ze_zmenseni_zustanou(self):
        self.set_settings({"minify_exclude": ["stary.py"]})
        self.write("main.py", "pass\n")
        self.write("stary.py", "x = 1\n")
        self.write("jiny.py", "x = 1\n")
        self.assertEqual(D.mp_max_unused(["main.py", "stary.py", "jiny.py"]), ["jiny.py"])

    def test_bez_programu_nebo_s_chybou_nic_nevynecha(self):
        self.write("a.py", "x = 1\n")
        self.assertEqual(D.mp_max_unused(["a.py"]), [])
        self.write("main.py", "def (\n")
        self.assertEqual(D.mp_max_unused(["main.py", "a.py"]), [])

    def test_max_files_jen_pri_urovni_max(self):
        self.write("main.py", "pass\n")
        self.write("a.py", "x = 1\n")
        files = ["main.py", "a.py"]
        self.set_settings({"minify": {"mpy": "full"}})
        self.assertEqual(D.mp_max_files(files), (files, []))
        self.set_settings({"minify": {"mpy": "max"}})
        self.assertEqual(D.mp_max_files(files), (["main.py"], ["a.py"]))


# ------------------------------------------------------------
# Profil desky podle USB (port se neotevira)
# ------------------------------------------------------------
class ProfileTest(unittest.TestCase):
    PORTS = [SimpleNamespace(device="COM6", vid=0x0D28, pid=0x0204),     # micro:bit (DAPLink)
             SimpleNamespace(device="COM4", vid=0x2E8A, pid=0x0005),     # Raspberry Pi Pico
             SimpleNamespace(device="COM7", vid=0x10C4, pid=0xEA60)]     # ESP32 (CP210x)

    def setUp(self):
        saved = D.list_ports
        self.addCleanup(setattr, D, "list_ports", saved)
        D.list_ports = lambda: self.PORTS

    def test_profil_podle_vid_pid(self):
        self.assertEqual(D.mp_profile("COM6"), "microbit")
        self.assertEqual(D.mp_profile("com4"), "pico")
        self.assertEqual(D.mp_profile("COM7"), "mpy")
        self.assertEqual(D.mp_profile("COM99"), "mpy")
        self.assertEqual(D.mp_profile(None), "mpy")


# ------------------------------------------------------------
# Graf (cpy plot / mpy plot): radky z desky -> cisla -> krivky
# ------------------------------------------------------------
class ParseValuesTest(unittest.TestCase):
    def test_cisla_oddelena_carkou_strednikem_mezerou(self):
        self.assertEqual(D.parse_values("1.5, 20, 30"), [1.5, 20.0, 30.0])
        self.assertEqual(D.parse_values("1;2 3"), [1.0, 2.0, 3.0])
        self.assertEqual(D.parse_values("1,,2"), [1.0, 2.0])
        self.assertEqual(D.parse_values("-1e3, 0.5"), [-1000.0, 0.5])

    def test_ntice_a_seznam_z_print(self):
        self.assertEqual(D.parse_values("(1, 2)"), [1.0, 2.0])         # print((a, b))
        self.assertEqual(D.parse_values("[3, 4]"), [3.0, 4.0])         # print([a, b])

    def test_konec_radku_z_desky(self):
        self.assertEqual(D.parse_values("  7\r"), [7.0])

    def test_text_neni_bod_grafu(self):
        for radek in ("", "   ", "Ahoj svete", "teplota: 20", "1, abc", "code.py output:"):
            with self.subTest(radek=radek):
                self.assertIsNone(D.parse_values(radek))


class SeriesBufferTest(unittest.TestCase):
    def test_jedno_cislo_osa_x_je_poradi(self):
        b = D.SeriesBuffer()
        for v in ([10.0], [20.0], [30.0]):
            b.add(v)
        self.assertEqual(list(b.x), [1.0, 2.0, 3.0])          # 1., 2., 3. mereni
        self.assertEqual([list(s) for s in b.ys], [[10.0, 20.0, 30.0]])

    def test_prvni_cislo_je_osa_x(self):
        b = D.SeriesBuffer()
        b.add([0.5, 1.0, 2.0])
        b.add([1.0, 3.0, 4.0])
        self.assertEqual(list(b.x), [0.5, 1.0])
        self.assertEqual([list(s) for s in b.ys], [[1.0, 3.0], [2.0, 4.0]])

    def test_nova_krivka_a_chybejici_hodnota(self):
        b = D.SeriesBuffer()
        b.add([0.0, 1.0])
        b.add([1.0, 2.0, 5.0])          # nova krivka - drive body nemela
        b.add([2.0, 3.0])               # druha krivka tentokrat chybi
        prvni, druha = (list(s) for s in b.ys)
        self.assertEqual(prvni, [1.0, 2.0, 3.0])
        self.assertTrue(math.isnan(druha[0]) and math.isnan(druha[2]))
        self.assertEqual(druha[1], 5.0)

    def test_jen_poslednich_max_points(self):
        b = D.SeriesBuffer(max_points=3)
        for i in range(5):
            b.add([float(i), float(i * 10)])
        self.assertEqual(list(b.x), [2.0, 3.0, 4.0])
        self.assertEqual(list(b.ys[0]), [20.0, 30.0, 40.0])

    def test_legenda_podle_poradi_cisla_na_radku(self):
        b = D.SeriesBuffer()
        b.add([0.0, 1.0, 2.0])
        self.assertEqual(b.cols, [2, 3])                 # cas je 1. cislo, krivky 2. a 3.
        b = D.SeriesBuffer()
        b.add([7.0])
        self.assertEqual(b.cols, [1])                    # jedno cislo: osa X = poradi


class SeriesBufferXTest(unittest.TestCase):
    """plot --x=N: zavislost jedne hodnoty na druhe (napr. rychlost podle PWM)."""

    def test_osa_x_je_druhe_cislo(self):
        b = D.SeriesBuffer(x_col=2)
        b.add([0.05, 100.0, 46.0])      # cas, PWM, rychlost
        b.add([0.10, 120.0, 61.0])
        self.assertEqual(list(b.x), [100.0, 120.0])     # PWM
        self.assertEqual(b.cols, [1, 3])                # krivky: cas a rychlost
        self.assertEqual(list(b.ys[1]), [46.0, 61.0])

    def test_osa_x_je_posledni_cislo(self):
        b = D.SeriesBuffer(x_col=3)
        self.assertTrue(b.add([1.0, 2.0, 3.0]))
        self.assertEqual((list(b.x), b.cols), ([3.0], [1, 2]))

    def test_kratky_radek_se_preskoci(self):
        b = D.SeriesBuffer(x_col=2)
        self.assertFalse(b.add([5.0]))                  # neni 2. cislo
        self.assertEqual((b.count, list(b.x)), (0, []))

    def test_x_1_je_vychozi_chovani(self):
        b = D.SeriesBuffer(x_col=1)
        b.add([0.0, 5.0])
        b.add([9.0])                                    # jedno cislo: osa X = poradi (2. mereni)
        self.assertEqual(list(b.x), [0.0, 2.0])

    def test_plot_reader_pocita_jen_body(self):
        r = D.PlotReader(D.SeriesBuffer(x_col=2))
        self.assertEqual(r.feed(b"1\r\n0.05, 100, 46\r\nAhoj\r\n"), 1)

    def test_jen_vybrana_cisla(self):
        b = D.SeriesBuffer(x_col=2, y_cols=[3])         # --x=2 --y=3: rychlost podle PWM
        b.add([0.05, 100.0, 46.0])
        self.assertEqual((list(b.x), b.cols, list(b.ys[0])), ([100.0], [3], [46.0]))
        self.assertFalse(b.add([0.10, 120.0]))           # radek bez 3. cisla - neni bod

    def test_vyber_cisel_v_case(self):
        b = D.SeriesBuffer(y_cols=[3])                  # osa X cas, jen 3. cislo
        b.add([0.0, 100.0, 46.0, 7.0])
        self.assertEqual(b.cols, [3])


class PlotNamesTest(unittest.TestCase):
    """Nepovinna jmena hodnot: radek '#plot: cas, PWM, rychlost'."""

    def test_radek_se_jmeny(self):
        self.assertEqual(D.parse_names("#plot: cas [s], PWM, rychlost [mm/s]"),
                         ["cas [s]", "PWM", "rychlost [mm/s]"])
        self.assertEqual(D.parse_names("  # PLOT :a;b\r"), ["a", "b"])     # velikost, mezery, strednik
        self.assertIsNone(D.parse_names("#graf: a, b"))                     # ceska znacka neni
        self.assertEqual(D.parse_names("#plot: cas, , rychlost"), ["cas", "", "rychlost"])

    def test_jiny_radek_neni_jmena(self):
        for radek in ("plot: a, b", "# komentar", "Stiskni A", "1, 2, 3", "#ploty: a"):
            with self.subTest(radek=radek):
                self.assertIsNone(D.parse_names(radek))

    def test_dlouhe_jmeno_se_zkrati(self):
        self.assertEqual(len(D.parse_names("#plot: " + "x" * 100)[0]), D.PLOT_NAME_MAX)

    def test_popisek(self):
        jmena = ["cas", "", "rychlost"]
        self.assertEqual(D.plot_label(jmena, 1, "1. cislo"), "cas")
        self.assertEqual(D.plot_label(jmena, 2, "2. cislo"), "2. cislo")   # prazdne jmeno
        self.assertEqual(D.plot_label(jmena, 4, "4. cislo"), "4. cislo")   # jmeno chybi
        self.assertEqual(D.plot_label([], 3, "3. cislo"), "3. cislo")

    def test_jmena_kdykoliv_a_znovu(self):
        r = D.PlotReader()
        self.assertEqual(r.feed(b"0.0, 1, 2\r\n"), 1)                      # nejdriv bez jmen
        self.assertEqual((r.names, r.names_version), ([], 0))
        self.assertEqual(r.feed(b"#plot: cas, PWM, rychlost\r\n0.1, 3, 4\r\n"), 1)
        self.assertEqual((r.label(3, "3. cislo"), r.names_version), ("rychlost", 1))
        r.feed(b"#plot: cas, PWM, rychlost\r\n")                          # stejna jmena
        self.assertEqual(r.names_version, 1)
        r.feed(b"#plot: t, pwm, v [mm/s]\r\n")                            # prepsani
        self.assertEqual((r.label(3, "3. cislo"), r.names_version), ("v [mm/s]", 2))
        self.assertEqual(r.buf.count, 2)                                   # jmena nejsou body

    def test_jmena_rozdelena_mezi_cteni(self):
        r = D.PlotReader()
        r.feed(b"#plot: ca")
        r.feed(b"s, PWM\r\n")
        self.assertEqual(r.names, ["cas", "PWM"])


class PlotXOptionTest(unittest.TestCase):
    def opts(self, *argv):
        return D.parse_args("cpy", ["plot", *argv])

    def test_volba_x(self):
        self.assertIsNone(D.plot_x_col(self.opts()))
        self.assertEqual(D.plot_x_col(self.opts("--x=2")), 2)
        self.assertEqual(D.plot_x_col(self.opts("--x=1")), 1)

    def test_chybna_volba_x(self):
        for arg in ("--x", "--x=0", "--x=1.5", "--x=-2", "--x=PWM"):
            with self.subTest(arg=arg), self.assertRaises(D.CpyError) as ctx:
                D.plot_x_col(self.opts(arg))
            self.assertIn("--x", str(ctx.exception))

    def test_volba_y(self):
        self.assertIsNone(D.plot_y_cols(self.opts()))
        self.assertEqual(D.plot_y_cols(self.opts("--y=3"), 2), [3])
        self.assertEqual(D.plot_y_cols(self.opts("--y=1,3"), 2), [1, 3])
        self.assertEqual(D.plot_y_cols(self.opts("--y=2")), [2])

    def test_chybna_volba_y(self):
        for arg, x in (("--y", None), ("--y=0", None), ("--y=a", None), ("--y=,", None),
                       ("--y=1", None), ("--y=2", 2)):         # osa X nemuze byt krivkou
            with self.subTest(arg=arg, x=x), self.assertRaises(D.CpyError) as ctx:
                D.plot_y_cols(self.opts(arg), x)
            self.assertIn("--y", str(ctx.exception))

    def test_volby_y2_a_split(self):
        self.assertEqual(D.plot_options(self.opts()), (None, None, None, False))
        self.assertEqual(D.plot_options(self.opts("--y2=3")), (None, None, [3], False))
        self.assertEqual(D.plot_options(self.opts("--x=2", "--y=1", "--y2=3")), (2, [1], [3], False))
        self.assertEqual(D.plot_options(self.opts("--split")), (None, None, None, True))

    def test_chybne_kombinace(self):
        for argv, text in ((("--y2",), "--y2"), (("--y2=1",), "osa X"),
                           (("--y2=3", "--split"), "--split"),
                           (("--y=2,3", "--y2=3"), "jen na jedne ose")):
            with self.subTest(argv=argv), self.assertRaises(D.CpyError) as ctx:
                D.plot_options(self.opts(*argv))
            self.assertIn(text, str(ctx.exception))


try:
    import matplotlib
    matplotlib.use("Agg")                       # bez okna
    from matplotlib.figure import Figure
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


@unittest.skipUnless(HAS_MPL, "chybi matplotlib (setup.bat)")
class PlotViewTest(unittest.TestCase):
    """Kresleni grafu (PlotView) bez okna a bez desky: osy, panely, popisky."""

    DATA = b"#plot: cas [s], PWM, rychlost [m/s]\r\n0.0, 0, 0.0\r\n0.05, 200, 0.12\r\n"

    def view(self, data=DATA, **kw):
        r = D.PlotReader(D.SeriesBuffer(x_col=kw.get("x_col")))
        v = D.PlotView(Figure(), r, **kw)
        r.feed(data)
        v.refresh()
        return v

    def test_jedna_osa_se_jmeny(self):
        v = self.view()
        self.assertEqual(len(v.panels), 1)
        self.assertIsNone(v.ax2)
        self.assertEqual([ln.get_label() for ln in v.lines], ["PWM", "rychlost [m/s]"])
        self.assertEqual(v.panels[0].get_xlabel(), "cas [s]")

    def test_prava_osa_y2(self):
        v = self.view(y2_cols=[3])
        self.assertIsNotNone(v.ax2)
        self.assertIs(v.lines[0].axes, v.panels[0])               # PWM vlevo
        self.assertIs(v.lines[1].axes, v.ax2)                      # rychlost vpravo
        self.assertEqual(v.lines[1].get_label(), "rychlost [m/s] (prava osa)")
        self.assertEqual(v.lines[1].get_linestyle(), "--")
        self.assertNotEqual(v.lines[0].get_color(), v.lines[1].get_color())
        self.assertEqual((v.panels[0].get_ylabel(), v.ax2.get_ylabel()), ("PWM", "rychlost [m/s]"))
        self.assertAlmostEqual(v.ax2.get_ylim()[1], 0.12, delta=0.02)  # vlastni meritko
        self.assertGreater(v.panels[0].get_ylim()[1], 150)

    def test_panely_split(self):
        v = self.view(split=True)
        self.assertEqual(len(v.panels), 2)
        self.assertEqual([p.get_ylabel() for p in v.panels], ["PWM", "rychlost [m/s]"])
        self.assertEqual(v.panels[-1].get_xlabel(), "cas [s]")
        self.assertEqual([ln.axes for ln in v.lines], v.panels)

    def test_nova_krivka_a_prejmenovani_za_behu(self):
        v = self.view(data=b"0.0, 1\r\n", split=True)
        self.assertEqual(len(v.panels), 1)
        v.reader.feed(b"0.1, 2, 3\r\n#plot: t, a, b\r\n")         # pribyla krivka, prisla jmena
        v.refresh()
        self.assertEqual([p.get_ylabel() for p in v.panels], ["a", "b"])
        self.assertEqual(len(v.lines[0].get_xdata()), 2)

    def test_jedno_cislo_osa_x_poradi_mereni(self):
        v = self.view(data=b"42\r\n43\r\n")
        self.assertEqual(v.panels[0].get_xlabel(), "poradi mereni")    # ne "1. cislo ... (cas)"
        self.assertEqual(list(v.lines[0].get_xdata()), [1.0, 2.0])
        v.reader.feed(b"#plot: teplota [C]\r\n")
        v.refresh()
        self.assertEqual(v.panels[0].get_xlabel(), "poradi mereni")    # jmeno patri krivce
        self.assertEqual(v.lines[0].get_label(), "teplota [C]")

    def test_zavislost_tecky(self):
        v = self.view(x_col=2)
        self.assertEqual(v.lines[0].get_linestyle(), "None")
        self.assertEqual(v.panels[0].get_xlabel(), "PWM")


class PlotReaderTest(unittest.TestCase):
    def body(self, r):
        return list(zip(r.buf.x, *r.buf.ys))

    def test_radek_rozdeleny_mezi_dve_cteni(self):
        r = D.PlotReader()
        self.assertEqual(r.feed(b"1, 2"), 0)            # radek jeste neni cely
        self.assertEqual(r.feed(b"0\r\n3, 4\r\n5,"), 2)
        self.assertEqual(self.body(r), [(1.0, 20.0), (3.0, 4.0)])
        self.assertEqual(r.feed(b" 6\r\n"), 1)
        self.assertEqual(self.body(r)[-1], (5.0, 6.0))

    def test_text_mezi_cisly_se_preskoci(self):
        r = D.PlotReader()
        self.assertEqual(r.feed(b"code.py output:\r\nAhoj\r\n1, 2\r\n>>> \r\n"), 1)

    def test_titulek_terminalu_rozdeleny_mezi_cteni(self):
        r = D.PlotReader()
        r.feed(b"\x1b]0;\xf0\x9f\x90\x8dcode.py | 9.2")
        self.assertEqual(r.feed(b".7\x1b\\1, 2\r\n"), 1)
        self.assertEqual(self.body(r), [(1.0, 2.0)])

    def test_osirely_konec_titulku_pred_hlavickou(self):
        # skutecny zachyt z Pico:ed (CircuitPython 9.2.7): ESC \ bez zacatku
        # titulku pred radkem #plot: - jmena se drive nenacetla
        r = D.PlotReader()
        r.feed(b"\x1b\\#plot: cas [s], PWM, rychlost [m/s]\r\n2830.19, 0, 0.000\r\n")
        self.assertEqual(r.names, ["cas [s]", "PWM", "rychlost [m/s]"])
        self.assertEqual(self.body(r), [(2830.19, 0.0, 0.0)])
        self.assertEqual(r.feed(b"\x1b\\1, 2\r\n"), 1)  # i pred cisly

    def test_zbytek_titulku_s_textem_pred_hlavickou(self):
        # skutecny zachyt po otevreni portu: "9.2.7 ESC \ soft reboot" - z titulku
        # prisel i kus textu; stejne tak pred hlavickou -> hlavicka se ztratila
        r = D.PlotReader()
        r.feed(b"9.2.7\x1b\\soft reboot\r\n")
        r.feed(b"code.py | 9.2.7\x1b\\#plot: cas [s], PWM, rychlost [m/s]\r\n12.99, 0, 0.000\r\n")
        self.assertEqual(r.names, ["cas [s]", "PWM", "rychlost [m/s]"])
        self.assertEqual(self.body(r), [(12.99, 0.0, 0.0)])
        r = D.PlotReader()                                          # cely titulek se nemaze spatne
        r.feed(b"\x1b]0;\xf0\x9f\x90\x8dcode.py | 9.2.7\x1b\\Graf: spust\r\n1, 2\r\n")
        self.assertEqual(self.body(r), [(1.0, 2.0)])

    def test_sekvence_kurzoru_rozdelena_mezi_cteni(self):
        # ESC [ 2 K (smaz radek) rozdeleny mezi dve cteni - drive se bod ztratil
        r = D.PlotReader()
        r.feed(b"\x1b[2")
        self.assertEqual(r.feed(b"K5, 6\r\n"), 1)
        self.assertEqual(self.body(r), [(5.0, 6.0)])

    def test_radek_bez_konce_se_zahodi(self):
        r = D.PlotReader()
        r.feed(b"x" * (D.PlotReader.MAX_PENDING + 1))
        self.assertEqual(r.pending, b"")
        self.assertEqual(r.feed(b"7\n"), 1)
        self.assertEqual(self.body(r), [(1.0, 7.0)])


# ------------------------------------------------------------
# Ulozeni hodnot grafu do CSV, plot --file, excel
# ------------------------------------------------------------
class PlotDataTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="deska_data_"))
        self.addCleanup(shutil.rmtree, self.root, True)
        saved = {k: getattr(D, k) for k in ("PROJECT", "PLOT_DATA_DIR")}
        self.addCleanup(lambda: [setattr(D, k, v) for k, v in saved.items()])
        D.PROJECT, D.PLOT_DATA_DIR = self.root, self.root / "data"

    def read(self, p, encoding="utf-8"):
        return Path(p).read_text(encoding=encoding)

    def opts(self, *argv):
        return D.parse_args("cpy", ["plot", *argv])

    def test_parse_tokens_zachova_zapis(self):
        self.assertEqual(D.parse_tokens("402.15, 200, 0.155\r"), ["402.15", "200", "0.155"])
        self.assertEqual(D.parse_tokens("(1, -2e-3)"), ["1", "-2e-3"])
        self.assertIsNone(D.parse_tokens("Konec mereni (402 radku)."))

    def test_soubor_az_s_prvnim_radkem_a_hlavicka(self):
        s = D.PlotSaver(D.PLOT_DATA_DIR / "m.csv")
        s.set_names(["cas [s]", "PWM", "rychlost [m/s]"])
        self.assertFalse(D.PLOT_DATA_DIR.exists())          # zatim nic neprislo
        s.row(["0.05", "0", "0.000"])
        s.row(["0.10", "10", "0.002"])
        s.close()
        self.assertEqual(self.read(D.PLOT_DATA_DIR / "m.csv"),
                         "cas [s],PWM,rychlost [m/s]\n0.05,0,0.000\n0.10,10,0.002\n")
        self.assertEqual(s.files, [[D.PLOT_DATA_DIR / "m.csv", 2]])

    def test_vychozi_jmena_a_chybejici_jmeno(self):
        s = D.PlotSaver(self.root / "a.csv")
        s.set_names(["cas", "", "rychlost"])
        s.row(["1", "2", "3", "4"])
        s.close()
        self.assertEqual(self.read(self.root / "a.csv").splitlines()[0], "cas,2. cislo,rychlost,4. cislo")

    def test_nova_jmena_novy_soubor_a_neprepise_existujici(self):
        (self.root / "b.csv").write_text("stary\n", encoding="utf-8")
        s = D.PlotSaver(self.root / "b.csv")
        s.row(["1", "2"])
        s.set_names(["t", "x"])
        s.set_names(["t", "x"])                             # stejna jmena - stejny soubor
        s.row(["3", "4"])
        s.close()
        self.assertEqual(self.read(self.root / "b.csv"), "stary\n")
        self.assertEqual(self.read(self.root / "b_2.csv"), "1. cislo,2. cislo\n1,2\n")
        self.assertEqual(self.read(self.root / "b_3.csv"), "t,x\n3,4\n")

    def test_reader_uklada_vsechna_cisla(self):
        s = D.PlotSaver(self.root / "c.csv")
        r = D.PlotReader(D.SeriesBuffer(x_col=2, y_cols=[3]), saver=s)
        r.feed(b"\x1b\\#plot: cas, PWM, rychlost\r\nAhoj\r\n0.05, 0, 0.000\r\n0.10, 10")
        self.assertEqual(self.read(self.root / "c.csv"), "cas,PWM,rychlost\n0.05,0,0.000\n")  # flush
        r.feed(b", 0.002\r\n")
        s.close()
        self.assertEqual(self.read(self.root / "c.csv").splitlines()[-1], "0.10,10,0.002")

    def test_volby_save(self):
        self.assertIsNone(D.plot_save_path(self.opts("--no-save")))
        self.assertEqual(D.plot_save_path(self.opts("--save=rozjezd")), D.PLOT_DATA_DIR / "rozjezd.csv")
        self.assertEqual(D.plot_save_path(self.opts("--save=rozjezd.CSV")), D.PLOT_DATA_DIR / "rozjezd.CSV")
        self.assertEqual(D.plot_save_path(self.opts("--save=mereni/a")), self.root / "mereni" / "a.csv")
        p = D.plot_save_path(self.opts())
        self.assertEqual(p.parent, D.PLOT_DATA_DIR)
        self.assertRegex(p.name, r"^graf_\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d\.csv$")
        for argv in (("--save",), ("--save=a", "--no-save")):
            with self.subTest(argv=argv), self.assertRaises(D.CpyError):
                D.plot_save_path(self.opts(*argv))

    def test_file_a_last(self):
        D.PLOT_DATA_DIR.mkdir()
        stary, novy = D.PLOT_DATA_DIR / "stary.csv", D.PLOT_DATA_DIR / "novy.csv"
        for p, t in ((stary, 1000), (novy, 2000), (D.PLOT_DATA_DIR / "novy_excel.csv", 3000)):
            p.write_text("1,2\n", encoding="utf-8")
            os.utime(p, (t, t))
        self.assertEqual(D.plot_file_option(self.opts("--file=last")), novy)    # _excel se preskoci
        self.assertEqual(D.plot_file_option(self.opts("--file=stary")), stary)  # bez .csv, z data/
        self.assertIsNone(D.plot_file_option(self.opts()))
        for argv in (("--file",), ("--file=last", "--no-save"), ("--file=neni",)):
            with self.subTest(argv=argv), self.assertRaises(D.CpyError):
                D.plot_file_option(self.opts(*argv))

    def test_nacteni_ulozeneho_mereni(self):
        p = self.root / "m.csv"
        p.write_text("cas [s],2. cislo,rychlost\n0.05,0,0.000\n\n0.10,10,0.002\n", encoding="utf-8")
        r = D.PlotReader(D.SeriesBuffer(max_points=None))
        self.assertEqual(D.load_plot_file(r, p), 2)
        self.assertEqual(r.names, ["cas [s]", "", "rychlost"])   # vychozi jmeno = bez jmena
        self.assertEqual(list(zip(r.buf.x, *r.buf.ys)), [(0.05, 0.0, 0.0), (0.10, 10.0, 0.002)])
        bez = self.root / "bez.csv"
        bez.write_text("1. cislo,2. cislo\n1,2\n", encoding="utf-8")
        r = D.PlotReader()
        self.assertEqual(D.load_plot_file(r, bez), 1)
        self.assertEqual(r.names, [])

    def test_excel(self):
        src = self.root / "m.csv"
        src.write_text("čas [s],PWM,rychlost\n0.05,0,0.000\n12.5,-3,1e-05\n", encoding="utf-8")
        dst, n = D.csv_to_excel(src)
        self.assertEqual((dst, n), (self.root / "m_excel.csv", 2))
        self.assertEqual(dst.read_bytes()[:3], b"\xef\xbb\xbf")                 # BOM pro Excel
        self.assertEqual(dst.read_bytes().decode("utf-8-sig"),                 # konce radku \r\n
                         "čas [s];PWM;rychlost\r\n0,05;0;0,000\r\n12,5;-3;1e-05\r\n")
        r = D.PlotReader()
        with self.assertRaises(D.CpyError):                     # excel soubor graf nekresli
            D.load_plot_file(r, dst)
        with self.assertRaises(D.CpyError):                     # ani se znovu neprevadi
            D.csv_to_excel(dst)

    # --- zaznam monitoru (.txt) ---
    def test_monitor_log(self):
        log = D.MonitorLog(D.PLOT_DATA_DIR / "m.txt")
        self.assertFalse(D.PLOT_DATA_DIR.exists())              # deska mlci = zadny soubor
        log.feed(b"9.2.7\x1b\\soft reboot\r\n\x1b[2K\x1b[0GAuto-reload is on.\r\n")
        log.feed(b"\x1b]0;\xf0\x9f\x90\x8dcode.py | 9.2.7\x1b\\Graf: spust\r\n1.5, 2")
        self.assertEqual(log.lines, 3)                          # nedokonceny radek ceka
        log.feed(b"0\r\nTraceback (most recent call last):")
        log.close()                                             # posledni radek bez konce se zapise
        self.assertEqual(log.path, D.PLOT_DATA_DIR / "m.txt")
        self.assertEqual(log.lines, 5)
        self.assertEqual(self.read(log.path),
                         "soft reboot\nAuto-reload is on.\nGraf: spust\n1.5, 20\nTraceback (most recent call last):\n")
        log2 = D.MonitorLog(D.PLOT_DATA_DIR / "m.txt")          # existujici se neprepise
        log2.feed(b"x\n")
        log2.close()
        self.assertEqual(log2.path, D.PLOT_DATA_DIR / "m_2.txt")
        log3 = D.MonitorLog(D.PLOT_DATA_DIR / "ticho.txt")
        log3.close()
        self.assertIsNone(log3.path)

    def test_volby_save_monitoru(self):
        self.assertEqual(D.monitor_save_path(self.opts("--save=ladeni")), D.PLOT_DATA_DIR / "ladeni.txt")
        self.assertEqual(D.monitor_save_path(self.opts("--save=ladeni.txt")), D.PLOT_DATA_DIR / "ladeni.txt")
        self.assertIsNone(D.monitor_save_path(self.opts("--no-save")))
        self.assertRegex(D.monitor_save_path(self.opts()).name,
                         r"^monitor_\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d\.txt$")

    def test_graf_ze_zaznamu_monitoru(self):
        p = self.root / "m.txt"
        p.write_bytes(b"Graf: spust .\\cpy plot\n#plot: cas [s], PWM, rychlost\n"
                      b"0.05, 0, 0.000\nKonec mereni (2 radku).\n9.2.7\x1b\\0.10, 10, 0.002\n"
                      b"Traceback (most recent call last):\n")
        r = D.PlotReader(D.SeriesBuffer(max_points=None))
        self.assertEqual(D.load_plot_file(r, p), 2)
        self.assertEqual(r.names, ["cas [s]", "PWM", "rychlost"])
        self.assertEqual(list(zip(r.buf.x, *r.buf.ys)), [(0.05, 0.0, 0.0), (0.10, 10.0, 0.002)])

    def test_last_bere_i_zaznam_monitoru_excel_ne(self):
        D.PLOT_DATA_DIR.mkdir()
        csv_, txt = D.PLOT_DATA_DIR / "graf.csv", D.PLOT_DATA_DIR / "monitor.txt"
        for p, t in ((csv_, 1000), (txt, 2000)):
            p.write_text("1,2\n", encoding="utf-8")
            os.utime(p, (t, t))
        self.assertEqual(D.find_plot_file(None), txt)
        self.assertEqual(D.find_plot_file("monitor"), txt)                  # pripona .txt se doplni
        self.assertEqual(D.find_plot_file(None, kinds=(".csv",)), csv_)    # excel bez jmena
        with self.assertRaises(D.CpyError):
            D.plot_excel(D.parse_args("cpy", ["excel", "monitor.txt"]))


# ------------------------------------------------------------
# cpy check: disk jen pro cteni -> automaticky restart desky
# ------------------------------------------------------------
class CheckWritableTest(unittest.TestCase):
    """cp_check_writable: zjisteni bez zapisu (drive_read_only) a jeden
    automaticky restart desky (cp_auto_restart) jako pri nahravani."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.F, self.G = Path(tmp.name) / "F", Path(tmp.name) / "G"     # disky desky pred a po restartu
        self.F.mkdir()
        self.G.mkdir()
        self.ro = {}                                # disk -> jen pro cteni?
        self.restarty = []
        self.restart_vrati = None
        for jmeno in ("drive_read_only", "cp_auto_restart"):
            self.addCleanup(setattr, D, jmeno, getattr(D, jmeno))
        self.addCleanup(D._AUTO_RESTART.update, dict(D._AUTO_RESTART))
        D._AUTO_RESTART.update(tried=False, restarted=False)
        D.drive_read_only = lambda d: self.ro.get(str(d), False)

        def restart(board, drive, report):
            self.restarty.append(str(drive))
            report("restartuji", "warn")
            if self.restart_vrati:
                D._AUTO_RESTART["restarted"] = True
            return self.restart_vrati
        D.cp_auto_restart = restart

    def check(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            vysledek = D.cp_check_writable(SimpleNamespace(), self.F)
        return vysledek, buf.getvalue()

    def test_zapisovatelny_bez_restartu(self):
        (disk, ok), out = self.check()
        self.assertEqual((disk, ok, self.restarty, out), (self.F, True, [], ""))

    def test_nejde_zjistit_bez_restartu(self):
        D.drive_read_only = lambda d: None
        (_, ok), _ = self.check()
        self.assertTrue(ok)
        self.assertEqual(self.restarty, [])

    def test_jen_pro_cteni_restart_pomohl(self):
        self.ro[str(self.F)] = True
        self.restart_vrati = self.G                 # po restartu jine pismeno
        (disk, ok), out = self.check()
        self.assertEqual((disk, ok, self.restarty), (self.G, True, [str(self.F)]))
        self.assertIn("jen pro cteni", out)
        self.assertIn("zase zapisovatelny", out)

    def test_restart_se_nezkusil(self):
        """Napr. port obsazeny nebo restart pred chvili."""
        self.ro[str(self.F)] = True
        (disk, ok), out = self.check()
        self.assertEqual((disk, ok), (self.F, False))
        self.assertIn("ERROR", out)
        self.assertIn("cpy reset --hard", out)       # rady CP_WRITE_TIPS
        self.assertIn("odpoj USB kabel", out)

    def test_zamyka_boot_py(self):
        """boot.py se storage.remount: jen rada smazat boot.py, ne 'restartuj'."""
        self.ro[str(self.F)] = True
        (self.F / "boot.py").write_text('import storage\nstorage.remount("/", readonly=False)\n', encoding="utf-8")
        (disk, ok), out = self.check()
        self.assertFalse(ok)
        self.assertIn("os.remove('/boot.py')", out)
        self.assertNotIn("odpoj USB kabel", out)

    def test_restart_nepomohl(self):
        self.ro[str(self.F)] = self.ro[str(self.G)] = True
        self.restart_vrati = self.G
        (disk, ok), out = self.check()
        self.assertEqual((disk, ok), (self.G, False))
        self.assertIn("automaticky restart desky nepomohl", out)
        self.assertNotIn("restartuj desku", out)


class DriveReadOnlyTest(unittest.TestCase):
    def test_neexistujici_disk(self):
        if D.IS_WIN:
            import string
            import ctypes
            mask = ctypes.windll.kernel32.GetLogicalDrives()
            volne = [p for i, p in enumerate(string.ascii_uppercase) if not (mask >> i) & 1]
            self.assertIsNone(D.drive_read_only(Path(volne[-1] + ":\\")))
        else:
            self.assertIsNone(D.drive_read_only(Path("/neexistujici/cesta/deska")))

    def test_temp_je_zapisovatelny(self):
        self.assertFalse(D.drive_read_only(Path(tempfile.gettempdir()).anchor if D.IS_WIN
                                           else Path(tempfile.gettempdir())))


# ------------------------------------------------------------
# Jmena desek (cpy name / mpy name, select podle jmena)
# ------------------------------------------------------------
class BoardNameTest(unittest.TestCase):
    """Jmena se ukladaji k UID; NAMES_FILE a ACTIVE_FILE jsou v docasne slozce,
    pripojene desky (disky a porty) jsou falesne."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.drives = {}                            # disk -> UID z boot_out.txt
        self.ports = []                             # falesne porty
        self.devices = []                           # co vrati collect_devices
        for jmeno in ("NAMES_FILE", "ACTIVE_FILE", "find_drives", "read_boot_out", "list_ports",
                      "collect_devices", "is_micropython_port"):
            self.addCleanup(setattr, D, jmeno, getattr(D, jmeno))
        D.NAMES_FILE = self.tmp / "jmena_desek.json"
        D.ACTIVE_FILE = self.tmp / ".active_device.json"
        D.find_drives = lambda label: [Path(d) for d in self.drives] if label == D.DRIVE_LABEL else []
        D.read_boot_out = lambda d: {"line": "", "board_id": "", "uid": self.drives.get(str(d), "")}
        D.list_ports = lambda: list(self.ports)
        D.collect_devices = lambda: list(self.devices)
        D.is_micropython_port = lambda p: p.mp

    def port(self, device, serial, mp=True):
        self.ports.append(SimpleNamespace(device=device, serial_number=serial, mp=mp))

    def cmd(self, tool, uid, *args, clear=False):
        opts = SimpleNamespace(args=list(args), has=lambda f: clear and f == "clear")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            D.board_name_cmd(tool, uid, "X", opts)
        return buf.getvalue()

    def test_ulozeni_a_cteni(self):
        D.save_name("abc1", "Robot 1")
        self.assertEqual(D.name_of("ABC1"), "Robot 1")
        self.assertEqual(D.uid_of_name("robot 1"), "ABC1")     # bez ohledu na velikost pismen
        self.assertEqual(D.with_board_name("Pico:ed", "abc1"), "Robot 1 - Pico:ed")
        self.assertEqual(D.with_board_name("Pico:ed", "jine"), "Pico:ed")
        D.save_name("ABC1", None)
        self.assertIsNone(D.name_of("ABC1"))

    def test_jmeno_ma_jen_jedna_deska(self):
        D.save_name("A", "Robot1")
        with self.assertRaises(D.CpyError):
            D.save_name("B", "robot1")
        D.save_name("A", "Robot1")                  # stejna deska znovu - v poradku

    def test_kontrola_jmena(self):
        self.assertEqual(D.check_board_name("  Žlutý robot_2 "), "Žlutý robot_2")
        for spatne in ("", " ", "x" * 25, "COM5", "f:", "F:\\", "auto", "-robot", "a/b", "a:b"):
            with self.subTest(jmeno=spatne), self.assertRaises(D.CpyError):
                D.check_board_name(spatne)

    def test_resolve_cpy_disk_podle_uid(self):
        D.save_name("UID1", "Robot1")
        self.drives = {"G:\\": "uid1"}              # deska dostala jine pismeno disku
        self.assertEqual(D.resolve_board_name("robot1", "cpy"), "G:\\")
        self.assertEqual(D.resolve_board_name("F:\\", "cpy"), "F:\\")     # neni jmeno -> beze zmeny

    def test_resolve_mpy_port_podle_uid(self):
        D.save_name("UID2", "Mikro")
        self.port("COM12", "uid2")
        self.assertEqual(D.resolve_board_name("Mikro", "mpy"), "COM12")
        self.ports.clear()
        self.assertEqual(D.resolve_board_name("Mikro", "mpy"), "Mikro")    # neni pripojena

    def test_resolve_jen_port_te_platformy(self):
        """Deska s CircuitPythonem (port bez disku) neni vyber pro mpy a naopak."""
        D.save_name("UID3", "PE1")
        self.port("COM9", "UID3", mp=False)
        self.assertEqual(D.resolve_board_name("PE1", "mpy"), "PE1")       # pro mpy neni pripojena
        self.assertEqual(D.resolve_board_name("PE1", "cpy"), "COM9")

    def test_select_desky_jine_platformy_chyba(self):
        D.save_name("UID3", "PE1")
        self.devices = [{"platform": "circuitpython", "tool": "cpy", "uid": "UID3"}]
        with self.assertRaises(D.CpyError) as e, contextlib.redirect_stdout(io.StringIO()):
            D.select_by_name("mpy", "PE1")
        self.assertIn("cpy select PE1", str(e.exception))
        self.assertIsNone(D.load_active_raw("mpy"))                      # nic se neulozilo
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(D.select_by_name("cpy", "pe1"))
        self.assertEqual(D.load_active_raw("cpy"), "PE1")

    def test_select_podle_jmena_uklada_jmeno(self):
        D.save_name("UID1", "Robot1")
        self.drives = {"G:\\": "UID1"}
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(D.select_by_name("cpy", "ROBOT1"))
            self.assertFalse(D.select_by_name("cpy", "nikdo"))
        self.assertEqual(D.load_active_raw("cpy"), "Robot1")
        self.assertEqual(D.load_active_target("cpy"), "G:\\")
        self.drives = {"H:\\": "UID1"}              # po pripojeni jinam
        self.assertEqual(D.load_active_target("cpy"), "H:\\")

    def test_prikaz_name_prejmenuje_i_vyber(self):
        out = self.cmd("cpy", "UID1", "Robot1")
        self.assertIn("se jmenuje 'Robot1'", out)
        D.save_active_target("cpy", "Robot1")
        self.cmd("cpy", "UID1", "Modry", "robot")    # vic slov = jedno jmeno
        self.assertEqual(D.name_of("UID1"), "Modry robot")
        self.assertEqual(D.load_active_raw("cpy"), "Modry robot")
        out = self.cmd("cpy", "UID1")
        self.assertIn("jmeno 'Modry robot'", out)
        self.cmd("cpy", "UID1", clear=True)
        self.assertIsNone(D.name_of("UID1"))
        self.assertIsNone(D.load_active_raw("cpy"))  # vyber podle zruseneho jmena zrusen

    def test_bez_uid_chyba(self):
        with self.assertRaises(D.CpyError):
            self.cmd("mpy", "", "Robot1")


class CatalogTest(unittest.TestCase):
    """Katalog prikazu (COMMANDS_DOC): odpovida tabulkam prikazu a voleb, z nej
    vznika napoveda v terminalu, JSON pro panel a navody docs/prikazy/."""

    TABLES = {"cpy": D.CPY_COMMANDS, "mpy": D.MPY_COMMANDS}
    IN_MAIN = {"help", "devices"}           # zpracuje main(), nejsou v tabulkach

    def test_kazdy_prikaz_ma_popis(self):
        for tool, table in self.TABLES.items():
            for name in table:
                with self.subTest(tool=tool, prikaz=name):
                    self.assertIsNotNone(D.catalog_entry(name, tool), "chybi v COMMANDS_DOC")

    def test_katalog_jen_existujici_prikazy(self):
        for c in D.COMMANDS_DOC:
            for tool in c["tools"]:
                names = [c["name"], *(D.per_tool(c.get("aliases", {}), tool) or [])]
                for n in names:
                    with self.subTest(tool=tool, prikaz=n):
                        self.assertTrue(n in self.TABLES[tool] or n in self.IN_MAIN)

    def test_volby_popsane_a_povolene(self):
        for tool, table in self.TABLES.items():
            for name, (_fn, allowed) in table.items():
                c = D.catalog_entry(name, tool)
                documented = {o["flag"].lstrip("-") for o in D.cmd_options(c, tool)}
                with self.subTest(tool=tool, prikaz=name):
                    self.assertEqual(set(allowed) - documented, set(), "volba bez popisu")
                    self.assertEqual(documented - set(allowed), set(), "popsana volba, kterou prikaz nebere")

    def test_nebezpecne_prikazy_maji_otazku(self):
        for c in D.COMMANDS_DOC:
            if c.get("danger"):
                for tool in c["tools"]:
                    with self.subTest(prikaz=c["name"], tool=tool):
                        self.assertIn(c["danger"], ("data", "firmware"))
                        self.assertTrue(D.per_tool(c.get("confirm"), tool))

    def test_napoveda_v_terminalu_bez_diakritiky(self):
        for tool in ("cpy", "mpy"):
            texty = [D.help_overview(tool)] + [D.help_command(c, tool) for c in D.COMMANDS_DOC if tool in c["tools"]]
            for t in texty:
                with self.subTest(tool=tool, zacatek=t[:30]):
                    t.encode("ascii")
                    self.assertNotIn("**", t)
                    self.assertNotIn("`", t)

    def test_json_pro_panel(self):
        data = json.loads(json.dumps(D.commands_json()))
        self.assertEqual({g["id"] for g in data["groups"]}, {c["group"] for c in D.COMMANDS_DOC})
        basic = {c["basic"] for c in data["commands"] if c["basic"]}
        self.assertEqual(basic, {b[0] for b in D.PANEL_BUTTONS}, "kazde tlacitko panelu ma prikaz v katalogu")
        for c in data["commands"]:
            with self.subTest(tool=c["tool"], prikaz=c["name"]):
                self.assertTrue(c["short"] and c["text"] and c["doc"].endswith(c["name"] + ".md"))
                if c["param"] and c["param"].get("choices") not in (None, "devices"):
                    self.assertIsInstance(c["param"]["choices"], list)

    def test_navody_odpovidaji_katalogu(self):
        """docs/prikazy/ v sablone = vystup deska.py docs (jinak: python .vscode/deska.py docs)."""
        folder = VSCODE.parent / D.DOCS_DIR_REL
        want = D.docs_files()
        have = {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.md")}
        self.assertEqual(sorted(have), sorted(want))
        for name, text in want.items():
            with self.subTest(soubor=name):
                self.assertEqual(have[name], text, "spust: python .vscode/deska.py docs")


class FirmwareTest(unittest.TestCase):
    """cpy flash: soubor UF2 musi byt pro cip desky (RP2040 / RP2350). Overuje se na
    skutecnych souborech ve firmware/ sablony a na umele vyrobenych blocich."""

    FW = VSCODE.parent / "firmware"

    @staticmethod
    def blok(family=None, end=0x0AB16F30):
        import struct
        flags = 0x2000 if family else 0
        b = struct.pack("<8I", 0x0A324655, 0x9E5D5157, flags, 0, 256, 0, 1, family or 0)
        return b + bytes(476) + struct.pack("<I", end)

    def soubor(self, data):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        p = Path(d.name) / "x.uf2"
        p.write_bytes(data)
        return p

    def test_rodiny_cipu(self):
        self.assertEqual(D.uf2_chips(self.soubor(self.blok(0xE48BFF56) * 2)), {"RP2040"})
        self.assertEqual(D.uf2_chips(self.soubor(self.blok(0xE48BFF59))), {"RP2350"})
        self.assertEqual(D.uf2_chips(self.soubor(self.blok(0xE48BFF56) + self.blok(0xE48BFF57))),
                         {"RP2040", "RP2350"})              # univerzalni (absolute bloky bere RP2350)
        self.assertEqual(D.uf2_chips(self.soubor(self.blok(0x12345678))), set())

    def test_neni_uf2(self):
        self.assertIsNone(D.uf2_chips(self.soubor(b"x" * 100)))
        self.assertIsNone(D.uf2_chips(self.soubor(self.blok(0xE48BFF56, end=0))))
        with self.assertRaises(D.CpyError):
            D.check_uf2_for(self.soubor(b"x" * 512), "RP2040")

    def test_spatny_cip_odmitne(self):
        p = self.soubor(self.blok(0xE48BFF56))
        D.check_uf2_for(p, "RP2040")
        D.check_uf2_for(p, None)                            # cip nevime - nekontroluje se
        with self.assertRaises(D.CpyError) as e:
            D.check_uf2_for(p, "RP2350")
        self.assertIn("firmware/README.md", str(e.exception))

    def test_cip_z_desky(self):
        self.assertEqual(D.board_line_chip("Adafruit CircuitPython 10.0.3; Raspberry Pi Pico 2 W with rp2350a"), "RP2350")
        self.assertEqual(D.board_line_chip("...; ELECFREAKS PICO:ED with rp2040"), "RP2040")
        self.assertIsNone(D.board_line_chip(""))
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        (Path(d.name) / "INFO_UF2.TXT").write_text("UF2 Bootloader v1.0\nModel: Raspberry Pi RP2350\nBoard-ID: RP2350\n")
        self.assertEqual(D.boot_drive_chip(Path(d.name)), "RP2350")
        (Path(d.name) / "INFO_UF2.TXT").write_text("UF2 Bootloader v3.0\nModel: Raspberry Pi RP2\nBoard-ID: RPI-RP2\n")
        self.assertEqual(D.boot_drive_chip(Path(d.name)), "RP2040")

    def test_po_nahrani_ceka_na_tuto_desku(self):
        """Po flash se nesmi ohlasit disk JINE pripojene desky (chyba z 2026-12-01: po nahrani
        MicroPythonu do Pica hlasil 'Firmware nahran: ... Pico 2 W' podle disku K:)."""
        for jmeno in ("find_drives", "list_ports", "is_micropython_port"):
            self.addCleanup(setattr, D, jmeno, getattr(D, jmeno))
        drives, ports = [Path("K:/")], []
        D.find_drives = lambda label: list(drives) if label == D.DRIVE_LABEL else []
        D.list_ports = lambda: list(ports)
        D.is_micropython_port = lambda p: p.mp
        others, other_ports = {str(Path("K:/"))}, {"COM8"}
        ports[:] = [SimpleNamespace(device="COM8", mp=False), SimpleNamespace(device="COM4", mp=True)]
        self.assertEqual(D.flash_wait_back(others, other_ports, 1), (None, ports[1]))   # MicroPython
        ports[:] = [SimpleNamespace(device="COM8", mp=False)]
        drives.append(Path("I:/"))
        self.assertEqual(D.flash_wait_back(others, other_ports, 1), (Path("I:/"), None))  # novy CIRCUITPY
        drives.pop()
        self.assertEqual(D.flash_wait_back(others, other_ports, 0.6), (None, None))      # nic noveho

    def test_firmware_sablony(self):
        """Kazdy .uf2 ve firmware/ je platny a pro cip podle jmena desky; README ho uvadi."""
        if not self.FW.is_dir():
            self.skipTest("sablona nema slozku firmware/")
        readme = (self.FW / "README.md").read_text(encoding="utf-8")
        rp2350 = ("pico2", "PICO2", "2350")
        for p in sorted(self.FW.glob("*.uf2")):
            with self.subTest(soubor=p.name):
                chips = D.uf2_chips(p)
                self.assertIsNotNone(chips)
                if p.name == "flash_nuke.uf2":
                    self.assertEqual(chips, {"RP2040", "RP2350"})
                elif any(k in p.name for k in rp2350):
                    self.assertEqual(chips, {"RP2350"})
                else:
                    self.assertEqual(chips, {"RP2040"})
                self.assertIn(p.name, readme)
        for p in self.FW.glob("*.hex"):
            self.assertIn(p.name, readme)


class MicrobitSpaceTest(unittest.TestCase):
    """Odhad mista na micro:bitu = hodnoty namerene zapisem do plna (MicroPython 2.1.1, 2026-12-01)."""

    def test_hranice_bloku(self):
        for size, bloky in ((1, 1), (118, 1), (119, 1), (120, 2), (244, 2), (245, 2), (246, 3),
                            (370, 3), (371, 3), (372, 4)):
            with self.subTest(velikost=size):
                self.assertEqual(D.microbit_blocks("a.py", size), bloky)

    def test_kapacita(self):
        self.assertEqual(D.microbit_used([("_f", 20155)]), D.MICROBIT_V2_FS_SIZE)    # prazdna deska do plna
        self.assertEqual(D.microbit_used([("main.py", 3174)]), 3276)               # 26 bloku
        self.assertEqual(D.MICROBIT_V2_FS_SIZE - D.microbit_used([("main.py", 3174)]), 16884)  # namereno 16 879 + jmeno '_f' (5 B)


class IdentifyTest(unittest.TestCase):
    """cpy/mpy identify: text pro displej a kod, ktery se posle na desku."""

    def test_text_bez_diakritiky(self):
        self.assertEqual(D.display_text("Žlutý robot"), "Zluty robot")
        self.assertEqual(D.display_text("COM9"), "COM9")
        self.assertEqual(D.display_text("ěščř"), "escr")
        self.assertEqual(D.display_text("😀"), "?")

    def test_kod_pro_desku_jde_prelozit(self):
        for snippet in (D.CP_IDENTIFY_SNIPPET, D.MP_IDENTIFY_SNIPPET):
            code = snippet % {"n": 20, "seconds": 5, "text": "Robot 'A'"}
            compile(code, "identify", "exec")
            self.assertIn(repr("Robot 'A'"), code)        # text jako retezec Pythonu (i s uvozovkou)


# ------------------------------------------------------------
# Prohlizec pro test --html (otevira se jen pri spusteni clovekem)
# ------------------------------------------------------------
class OpenBrowserTest(unittest.TestCase):
    def setUp(self):
        import webbrowser
        self.otevrene = []
        for obj, jmeno in ((sys, "stdout"), (sys, "platform"), (webbrowser, "open")):
            self.addCleanup(setattr, obj, jmeno, getattr(obj, jmeno))
        webbrowser.open = lambda uri: self.otevrene.append(uri) or True
        env = dict(D.os.environ)
        self.addCleanup(lambda: (D.os.environ.clear(), D.os.environ.update(env)))

    def terminal(self, tty):
        sys.stdout = SimpleNamespace(isatty=lambda: tty, write=lambda s: None, flush=lambda: None)

    def test_v_terminalu_otevre(self):
        self.terminal(True)
        sys.platform = "win32"
        self.assertTrue(D.pc_open_browser("file:///x/index.html"))
        self.assertEqual(self.otevrene, ["file:///x/index.html"])

    def test_presmerovany_vystup_neotevre(self):
        self.terminal(False)            # testy, panel s pipe, > soubor
        self.assertFalse(D.pc_open_browser("file:///x"))
        self.assertEqual(self.otevrene, [])

    def test_linux_bez_grafiky_neotevre(self):
        self.terminal(True)
        sys.platform = "linux"
        for k in ("DISPLAY", "WAYLAND_DISPLAY"):
            D.os.environ.pop(k, None)
        self.assertFalse(D.pc_open_browser("file:///x"))
        D.os.environ["DISPLAY"] = ":0"
        self.assertTrue(D.pc_open_browser("file:///x"))


if __name__ == "__main__":
    unittest.main()

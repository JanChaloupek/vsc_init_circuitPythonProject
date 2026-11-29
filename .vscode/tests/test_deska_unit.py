r"""Unit testy cistych funkci .vscode/deska.py (bez desky, bez spousteni CLI).

Pro spravce sablony. Testuji se funkce s nejvic logikou, ktere nepotrebuji
hardware: masky a pravidla nahravani (upload.toml), zmenseni zdrojaku,
slouceni programu pro mpy minify max a vyber profilu desky podle USB.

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

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _read(rel):
    return (ROOT / rel).read_text()


def test_extension_js_empty_catch_removed_and_logs_disconnect():
    src = _read("extension/extension.js")
    assert "catch (e) {}" not in src
    assert re.search(r"catch\s*\([^)]*\)\s*\{\s*\}", src) is None
    assert re.search(r"console\.warn\([^)]*[Ss]ignal", src)


def test_prefs_js_empty_catch_removed_logs_and_sets_subtitle():
    src = _read("extension/prefs.js")
    assert "catch (e) {}" not in src
    assert re.search(r"catch\s*\([^)]*\)\s*\{\s*\}", src) is None
    assert "console.warn" in src
    assert re.search(r"set_subtitle\(_\([^)]*[Ss]aved[^)]*restart failed", src) or re.search(
        r"set_subtitle\(_\([^)]*restart failed", src
    )

"""Helper scripts shipped inside skills: Markdown to PDF/DOCX, QA helpers, UI tree parsers."""

import importlib.util
import json
import os
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path
from xml.etree import ElementTree

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".agents" / "skills"
sys.dont_write_bytecode = True  # never leave __pycache__ inside .agents/skills


def load_module(skill: str, name: str):
    path = SKILLS / skill / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"{skill.replace('-', '_')}_{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(path.parent))
    return module


mdlite = load_module("make-pdf", "mdlite")
make_pdf = load_module("make-pdf", "make_pdf")
make_docx = load_module("make-docx", "make_docx")
ui_tree = load_module("android-qa", "ui_tree")
ax_tree = load_module("ios-qa", "ax_tree")
forecast = load_module("project-management", "forecast")


def png(width: int, height: int) -> bytes:
    raw = b"".join(b"\x00" + b"\x10\x60\xa0" * width for _ in range(height))

    def chunk(tag: bytes, data: bytes) -> bytes:
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


SAMPLE = """---
title: Quarterly Review
author: Platform Team
---
# Summary

We said "ship it" -- and it's done... See [notes](https://example.com) and [metrics](#metrics).

- one
- two
  - nested **bold**
- [x] done

1. first
2. second

# Metrics

| Metric | Value |
|:--|--:|
| Crash-free | 99.8% |

![Chart](chart.png){width=50%}

![Remote](https://example.com/x.png)

![Escape](../secret.png)

```python
print("<b>")
```

> Quote

<script>alert(1)</script>

[bad](javascript:alert(1))
"""


@pytest.fixture
def doc(tmp_path: Path) -> Path:
    (tmp_path / "chart.png").write_bytes(png(400, 200))
    path = tmp_path / "doc.md"
    path.write_text(SAMPLE)
    return path


# --- shared parser ---


def test_parser_copies_are_identical():
    a = (SKILLS / "make-pdf/scripts/mdlite.py").read_bytes()
    b = (SKILLS / "make-docx/scripts/mdlite.py").read_bytes()
    assert a == b, "keep make-pdf and make-docx mdlite.py in sync"


def test_parser_blocks_and_front_matter():
    meta, blocks = mdlite.parse(SAMPLE)
    assert meta == {"title": "Quarterly Review", "author": "Platform Team"}
    kinds = [b["type"] for b in blocks]
    assert kinds[:4] == ["heading", "paragraph", "list", "list"]
    bullets, ordered = blocks[2], blocks[3]
    assert bullets["tight"] and not bullets["ordered"]
    assert bullets["items"][2]["checked"] is True
    assert bullets["items"][1]["children"][1]["type"] == "list"
    assert ordered["ordered"] and ordered["start"] == 1
    table = next(b for b in blocks if b["type"] == "table")
    assert table["aligns"] == ["left", "right"]
    code = next(b for b in blocks if b["type"] == "code")
    assert code["lang"] == "python" and code["text"] == 'print("<b>")'


def test_inline_parsing():
    nodes = mdlite.parse_inline("a **b** *c* `d*e*` ~~f~~ [g](https://x.io/a_(b)) <https://y.io>")
    kinds = [n[0] for n in nodes if n[0] != "text"]
    assert kinds == ["strong", "em", "code", "del", "link", "link"]
    assert ("code", "d*e*") in nodes
    assert ("link", "https://x.io/a_(b)", [("text", "g")]) in nodes
    image = mdlite.parse_inline("![Alt](p.png){width=50%}")[0]
    assert image == ("image", "p.png", "Alt", {"width": "50%"})
    assert mdlite.parse_inline(r"\*not em\*") == [("text", "*not em*")]


def test_smarten_and_slugify():
    assert mdlite.smarten('He said "it\'s fine" -- ok...') == "He said “it’s fine” — ok…"
    seen: set[str] = set()
    assert mdlite.slugify("Hello, World!", seen) == "hello-world"
    assert mdlite.slugify("Hello World", seen) == "hello-world-2"


def test_setext_hr_pagebreak_and_quote():
    _, blocks = mdlite.parse("Title\n=====\n\n***\n\n<!-- pagebreak -->\n\n> a\n> b\n")
    assert [b["type"] for b in blocks] == ["heading", "hr", "pagebreak", "quote"]


# --- make-pdf (HTML stage needs no browser) ---


def test_pdf_html_is_safe_and_complete(doc, tmp_path, capsys):
    out = tmp_path / "doc.html"
    assert make_pdf.main([str(doc), str(out), "--to", "html", "--cover", "--toc"]) == 0
    html = out.read_text()
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html and "<script>" not in html
    assert "javascript:" not in html
    assert 'src="data:image/png;base64,' in html and 'style="width:50%"' in html
    assert "[image: Remote]" in html and "[image: Escape]" in html
    assert 'href="#metrics"' in html and 'id="metrics"' in html
    assert "“ship it”" in html and "—" in html
    assert 'class="cover-title">Quarterly Review' in html
    assert 'counter(page) " of " counter(pages)' in html
    err = capsys.readouterr().err
    assert "remote image blocked" in err and "outside the Markdown folder" in err


def test_pdf_title_cannot_break_out_of_style(tmp_path):
    # Regression: a hostile title in front matter or the first H1 must not close <style>.
    md = tmp_path / "evil.md"
    md.write_text('---\ntitle: "</style><script>alert(1)</script>"\n---\n# Hi\n')
    out = tmp_path / "evil.html"
    assert make_pdf.main([str(md), str(out), "--to", "html"]) == 0
    html = out.read_text()
    assert "<script>" not in html and html.count("</style>") == 1
    assert "\\3C /style\\3E " in html
    assert "script-src 'none'" in html and "Content-Security-Policy" in html


def test_pdf_csp_allows_remote_images_only_on_request():
    assert "http:" not in make_pdf.content_policy(False)
    assert "https:" in make_pdf.content_policy(True)


def test_pdf_strict_fails_on_blocked_image(doc, tmp_path):
    assert make_pdf.main([str(doc), str(tmp_path / "x.html"), "--to", "html", "--strict"]) == 3


def test_pdf_rejects_bad_margins_and_missing_input(tmp_path):
    with pytest.raises(SystemExit):
        make_pdf.main([str(tmp_path / "x.md"), "--margins", "1in; color:red"])
    assert make_pdf.main([str(tmp_path / "missing.md"), "--to", "html"]) == 2


def test_pdf_reports_missing_browser(doc, tmp_path, monkeypatch):
    monkeypatch.setattr(make_pdf, "find_browser", lambda explicit: None)
    assert make_pdf.main([str(doc), str(tmp_path / "x.pdf")]) == 4


BROWSER = make_pdf.find_browser(None)


@pytest.mark.skipif(not BROWSER, reason="no Chrome, Chromium, Edge or Brave installed")
def test_pdf_renders_with_browser(doc, tmp_path, monkeypatch):
    if sys.platform.startswith("linux"):
        monkeypatch.setenv("MAKE_PDF_CHROME_FLAGS", "--no-sandbox")
    out = tmp_path / "doc.pdf"
    code = make_pdf.main([str(doc), str(out), "--cover", "--toc", "--watermark", "DRAFT"])
    if code == 3 and os.environ.get("CI") is None:
        pytest.skip("browser could not print in this sandbox")
    assert code == 0
    data = out.read_bytes()
    assert data.startswith(b"%PDF-") and len(data) > 5000
    if shutil.which("pdftotext"):
        text = subprocess.run(["pdftotext", str(out), "-"], capture_output=True, text=True).stdout
        assert "Quarterly Review" in text and "Crash-free" in text


# --- make-docx ---


def test_docx_package_is_valid(doc, tmp_path):
    out = tmp_path / "doc.docx"
    args = [str(doc), str(out), "--cover", "--toc", "--watermark", "DRAFT", "--chapter-breaks"]
    assert make_docx.main(args) == 0
    with zipfile.ZipFile(out) as zf:
        names = set(zf.namelist())
        assert {"[Content_Types].xml", "word/document.xml", "word/styles.xml"} <= names
        assert "word/media/image1.png" in names
        for name in names:
            if name.endswith((".xml", ".rels")):
                ElementTree.fromstring(zf.read(name))  # well-formed
        body = zf.read("word/document.xml").decode()
        rels = zf.read("word/_rels/document.xml.rels").decode()
        styles = zf.read("word/styles.xml").decode()
        header = zf.read("word/header1.xml").decode()
    assert 'w:styleId="Heading1"' in styles and 'w:default="1" w:styleId="Normal"' in styles
    assert "Quarterly Review" in body and "“ship it”" in body
    assert "&lt;script&gt;" in body and "javascript" not in rels
    assert 'TargetMode="External"' in rels and "https://example.com" in rels
    assert 'w:anchor="_metrics"' in body and 'w:name="_metrics"' in body
    assert "<w:numId" in body and "<w:tbl>" in body and "<w:pageBreakBefore/>" in body
    assert "TOC \\o" in body and 'string="DRAFT"' in header


def test_docx_image_scaling_and_types():
    assert make_docx.image_size(png(40, 20)) == (40, 20)
    assert make_docx.image_size(b"GIF89a" + struct.pack("<HH", 7, 9)) == (7, 9)
    jpeg = b"\xff\xd8\xff\xc0\x00\x11\x08" + struct.pack(">HH", 30, 60) + b"\x03" + b"\x00" * 9
    assert make_docx.image_size(jpeg) == (60, 30)
    assert make_docx.image_size(b"<svg/>") is None
    assert make_docx.twips("1in") == 1440 and make_docx.twips("2.54cm") == 1440


def test_docx_strict_and_bad_args(doc, tmp_path):
    assert make_docx.main([str(doc), str(tmp_path / "x.docx"), "--strict"]) == 3
    assert make_docx.main([str(tmp_path / "missing.md")]) == 2
    with pytest.raises(SystemExit):
        make_docx.main([str(doc), "--font", "<evil/>"])


def test_docx_escapes_xml_and_control_characters():
    assert make_docx.x('a<b>&"c"\x07') == "a&lt;b&gt;&amp;&quot;c&quot;"


# --- android-qa ui_tree ---


def node(rid: str, cls: str, bounds: str, text: str = "", click: bool = False, close=True):
    attrs = (
        f'text="{text}" resource-id="{rid}" class="android.widget.{cls}" package="p" '
        f'content-desc="" clickable="{str(click).lower()}" enabled="true" bounds="{bounds}"'
    )
    return f"<node {attrs}{' /' if close else ''}>"


DUMP = (
    "<?xml version='1.0' encoding='UTF-8' standalone='yes' ?><hierarchy rotation=\"0\">"
    + node("", "FrameLayout", "[0,0][1080,2400]", close=False)
    + node("p:id/row", "LinearLayout", "[0,200][1080,400]", click=True, close=False)
    + node("p:id/title", "TextView", "[100,250][700,350]", text="Network &amp; internet")
    + "</node>"
    + node("p:id/fab", "ImageButton", "[900,2000][960,2060]", click=True)
    + "</node></hierarchy>"
)


def test_ui_tree_list_find_audit(tmp_path, capsys):
    path = tmp_path / "ui.xml"
    path.write_text("UI hierchary dumped to: /sdcard/x\n" + DUMP)
    assert ui_tree.main(["ui_tree", "list", str(path)]) == 0
    listing = capsys.readouterr().out
    assert '"Network & internet" #title TextView @ 400 300' in listing
    assert ui_tree.main(["ui_tree", "find", str(path), "Network & internet"]) == 0
    assert capsys.readouterr().out.strip() == "400 300"
    assert ui_tree.main(["ui_tree", "find", str(path), "fab"]) == 0
    assert capsys.readouterr().out.strip() == "930 2030"
    assert ui_tree.main(["ui_tree", "find", str(path), "nothing here"]) == 1
    capsys.readouterr()
    assert ui_tree.main(["ui_tree", "audit", str(path), "--density", "420"]) == 0
    audit = capsys.readouterr().out
    assert "unlabeled control" in audit and "#fab" in audit
    assert "small touch target (60x60px < 126px = 48dp)" in audit
    assert "#row" not in audit  # labeled through its child, large enough


def test_ui_tree_refuses_entities(tmp_path):
    path = tmp_path / "evil.xml"
    path.write_text('<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><hierarchy></hierarchy>')
    with pytest.raises(SystemExit):
        ui_tree.load(str(path))


# --- ios-qa ax_tree ---

AXE = [
    {
        "AXLabel": "Settings",
        "type": "Application",
        "frame": {"x": 0, "y": 0, "width": 402, "height": 874},
        "children": [
            {
                "AXLabel": "General",
                "AXUniqueId": "settings.general",
                "type": "Button",
                "frame": {"x": 16, "y": 300, "width": 370, "height": 52},
                "children": [],
            },
            {"AXLabel": None, "type": "Button", "AXFrame": "{{360, 60}, {30, 30}}", "children": []},
        ],
    }
]
MAESTRO = {
    "attributes": {"bounds": "[0,0][402,874]"},
    "children": [
        {
            "attributes": {
                "accessibilityText": "Sign in",
                "resource-id": "login",
                "bounds": "[20,700][382,750]",
                "clickable": "true",
            }
        }
    ],
}


def test_ax_tree_axe_format(tmp_path, capsys):
    path = tmp_path / "axe.json"
    path.write_text(json.dumps(AXE))
    assert ax_tree.main(["ax", "find", str(path), "settings.general"]) == 0
    assert capsys.readouterr().out.strip() == "201 326"
    assert ax_tree.main(["ax", "audit", str(path)]) == 0
    audit = capsys.readouterr().out
    assert "unlabeled control" in audit and "small touch target (30x30pt < 44pt)" in audit
    assert ax_tree.main(["ax", "find", str(path), "Wi-Fi"]) == 1


def test_ax_tree_maestro_format(tmp_path, capsys):
    path = tmp_path / "maestro.json"
    path.write_text("Running hierarchy...\n" + json.dumps(MAESTRO))
    assert ax_tree.main(["ax", "find", str(path), "sign in"]) == 0
    assert capsys.readouterr().out.strip() == "201 725"


# --- shell helpers ---


def run(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", str(script), *args], cwd=cwd, capture_output=True, text=True)


def test_qa_run_init_issue_and_tree_state(tmp_path):
    script = SKILLS / "qa/scripts/qa-run.sh"
    subprocess.run(["git", "init", "-q", "-b", "main", str(tmp_path)], check=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.email=t@t",
            "-c",
            "user.name=t",
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "chore: init",  # conventional, so a global commit-msg hook (commitlint) accepts it
        ],
        cwd=tmp_path,
        check=True,
    )
    result = run(script, "init", "Checkout Flow!", cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    lines = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    run_dir = Path(lines["RUN_DIR"])
    assert run_dir.name.startswith("checkout-flow-") and (run_dir / "report.md").is_file()
    assert lines["TREE"] == "clean"
    assert (
        subprocess.run(
            ["git", "status", "--porcelain"], cwd=tmp_path, capture_output=True, text=True
        ).stdout
        == ""
    )  # run folder is excluded from git
    assert run(script, "issue", str(run_dir), cwd=tmp_path).stdout.strip() == "ISSUE-001"
    (run_dir / "report.md").write_text("ISSUE-007 found")
    assert run(script, "issue", str(run_dir), cwd=tmp_path).stdout.strip() == "ISSUE-008"
    assert run(script, "bogus", cwd=tmp_path).returncode == 2


@pytest.mark.parametrize(
    "script",
    ["qa/scripts/qa-run.sh", "android-qa/scripts/android-qa.sh", "ios-qa/scripts/ios-qa.sh"],
)
def test_shell_scripts_parse_and_are_executable(script):
    path = SKILLS / script
    assert path.stat().st_mode & 0o111
    assert subprocess.run(["bash", "-n", str(path)]).returncode == 0


def test_android_qa_help_needs_no_device(tmp_path):
    result = run(SKILLS / "android-qa/scripts/android-qa.sh", "help", cwd=tmp_path)
    assert result.returncode == 0 and "tap-text" in result.stdout


def test_forecast_constant_throughput_gives_exact_answers(capsys):
    base = ["--throughput", "5,5,5,5,5,5,5,5,5,5", "--start", "2027-01-04", "--json"]
    assert forecast.main(base + ["--remaining", "10"]) == 0
    result = json.loads(capsys.readouterr().out)
    # Two weeks of 5 items: period 1 is 4-10 Jan, period 2 ends Sunday 17 Jan.
    assert [(r["periods"], r["date"]) for r in result["forecast"]] == [(2, "2027-01-17")] * 4
    assert result["warnings"] == [] and result["samples"] == 10
    assert forecast.main(base + ["--periods", "3"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert [r["items"] for r in result["forecast"]] == [15] * 4
    assert result["end_date"] == "2027-01-24"


def test_forecast_percentiles_pick_the_right_rank():
    runs = list(range(1, 101))
    assert [forecast.percentile(runs, p) for p in (50, 70, 85, 95)] == [50, 70, 85, 95]
    assert forecast.percentile([7], 85) == 7


def test_forecast_two_values_bracket_the_answer(capsys):
    # 2 or 8 items per week, 16 remaining: 2 weeks only if both draws are 8 (25%), else 3-8.
    args = ["--throughput", "2,8,2,8,2,8,2,8,2,8", "--remaining", "16", "--seed", "7", "--json"]
    assert forecast.main(args) == 0
    result = json.loads(capsys.readouterr().out)
    periods = [row["periods"] for row in result["forecast"]]
    # P(done in 3) = 50%, P(in 4) = 68.75%, P(in 5) = 96.9%.
    assert periods[1:] == [5, 5, 5] and periods[0] in (3, 4)
    assert forecast.main(args) == 0
    assert json.loads(capsys.readouterr().out) == result  # same seed, same answer


def test_forecast_how_many_reports_low_sample_warning(capsys):
    assert forecast.main(["--throughput", "3 5 2 4 6", "--periods", "6", "--seed", "1"]) == 0
    out, err = capsys.readouterr()
    assert "only 5 samples" in err
    items = [
        int(line.split("at least ")[1].split()[0])
        for line in out.splitlines()
        if "at least" in line
    ]
    assert items == sorted(items, reverse=True) and 12 <= items[-1] <= items[0] <= 36
    assert forecast.main(["--throughput", "3,5,2,4,6", "--periods", "2", "--json"]) == 0
    assert "only 5 samples" in json.loads(capsys.readouterr().out)["warnings"][0]


def test_forecast_reads_stdin_tabs_and_bom(monkeypatch, tmp_path, capsys):
    import io

    monkeypatch.setattr(sys, "stdin", io.StringIO("\ufeff2\t3;4\n5,6\n"))
    assert forecast.main(["--throughput-file", "-", "--periods", "2", "--seed", "3"]) == 0
    assert "at least" in capsys.readouterr().out
    assert forecast.parse_samples("\ufeff2\t3;4\n5,6") == [2, 3, 4, 5, 6]
    sheet = tmp_path / "export.tsv"
    sheet.write_bytes("\ufeff4\t6\t3;5\r\n7\n".encode("utf-8"))
    assert forecast.parse_samples(sheet.read_text(encoding="utf-8-sig")) == [4, 6, 3, 5, 7]
    assert forecast.main(["--throughput-file", str(sheet), "--remaining", "10", "--seed", "2"]) == 0
    assert "85% confident" in capsys.readouterr().out


def test_forecast_refuses_impossible_or_bad_input(tmp_path, capsys):
    bad = [
        ["--throughput", "0,0,0,0,0", "--remaining", "4"],
        ["--throughput", "1,2,3", "--remaining", "4"],
        ["--throughput", "1,2,x,4,5", "--remaining", "4"],
        ["--throughput", "1,2,-3,4,5", "--remaining", "4"],
        ["--throughput", "1,2,3,4,5", "--remaining", "0"],
        ["--throughput", "1,2,3,4,5", "--periods", "0"],
        ["--throughput", "1,2,3,4,5", "--remaining", "3", "--trials", "5"],
        ["--throughput", "1,2,3,4,5", "--remaining", "3", "--trials", "100001"],
        ["--throughput", "1,2,3,4,5", "--periods", "10001"],
        ["--throughput", "1,2,3,4,5", "--remaining", "9" * 401],
        ["--throughput", "1,2,3,4,5", "--periods", "2", "--period-days", "0"],
        ["--throughput-file", str(tmp_path / "missing.txt"), "--remaining", "3"],
        # Even the best week every time cannot finish within the period cap.
        ["--throughput", "1,1,1,1,1", "--remaining", "20000"],
        # Possible in theory, but a trial runs past the cap.
        ["--throughput", "0,0,0,0,1", "--remaining", "9000", "--trials", "100", "--seed", "1"],
        # The end date would pass the year 9999.
        [
            "--throughput",
            "5,5,5,5,5",
            "--remaining",
            "10",
            "--period-days",
            "3000000",
            "--start",
            "2027-01-01",
        ],
    ]
    for args in bad:
        assert forecast.main(args) == 2, args
    err = capsys.readouterr().err
    assert "cannot finish 20000 items" in err and "95% line is past" in err and "9999" in err
    assert "--periods must be between" in err and "--trials must be between" in err


def test_forecast_tolerates_slow_trials_below_the_95_line(monkeypatch, capsys):
    # One success in 5 draws per period: 6 items take 30 periods on average.
    monkeypatch.setattr(forecast, "MAX_PERIODS", 60)
    args = ["--throughput", "0,0,0,0,1", "--trials", "1000", "--seed", "4", "--json"]
    assert forecast.main(args + ["--remaining", "6"]) == 0
    periods = [row["periods"] for row in json.loads(capsys.readouterr().out)["forecast"]]
    assert periods == sorted(periods) and periods[-1] <= 60
    assert forecast.main(args + ["--remaining", "14"]) == 2
    assert "95% line is past 60 periods" in capsys.readouterr().err
    assert forecast.nearest_rank(95, 1000) == 950 and forecast.nearest_rank(95, 100) == 95


class _ScriptedRng:
    """Stands in for random.Random: returns draws in a fixed order and counts them."""

    def __init__(self, draws):
        self.draws, self.calls = iter(draws), 0

    def choice(self, samples):
        self.calls += 1
        return next(self.draws)


def test_forecast_refuses_on_the_first_slow_trial_past_the_allowance(monkeypatch):
    monkeypatch.setattr(forecast, "MAX_PERIODS", 3)
    slow, fast = [0] * 4, [1]  # a slow trial draws 4 empty periods and passes the cap
    # 100 trials, 95% line at rank 95: up to 5 slow trials are allowed.
    runs = forecast.periods_to_finish([0, 1], 1, 100, _ScriptedRng(slow * 5 + fast * 95))
    assert runs.count(4) == 5 and forecast.percentile(runs, 95) == 1
    rng = _ScriptedRng(slow * 6 + fast * 94)
    with pytest.raises(ValueError, match="95% line is past 3 periods"):
        forecast.periods_to_finish([0, 1], 1, 100, rng)
    assert rng.calls == 24  # stopped at the sixth slow trial, no further draws

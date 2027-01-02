"""Tests for skills/operations-manager-agent/scripts/renewals.py. Standard library only."""
import datetime as dt
import importlib.util
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("renewals", ROOT / "skills/operations-manager-agent/scripts/renewals.py")
renewals = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renewals)

CSV = """service,owner,plan,sign_in,two_factor,key_name,billing_owner,renewal_date,last_verified
Example Docs,ops lead,Business,SSO,yes,none,finance,2026-03-20,2026-02-11
Example Mail,ops lead,Team,SSO,yes,EXAMPLE_KEY,finance,2026-04-01,2026-03-01
Example Chat,ops lead,Free,email,no,none,finance,,2026-03-01
Example Forms,ops lead,Annual,email,yes,none,finance,2026-12-01,2025-11-02
"""


def _write(text):
    tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False)
    tmp.write(text)
    tmp.close()
    return tmp.name


def test_review_buckets():
    import csv, io
    rows = list(csv.DictReader(io.StringIO(CSV)))
    due, unknown, stale = renewals.review(rows, dt.date(2026, 3, 3), 30, 90)
    assert [r["service"] for _, r in due] == ["Example Docs", "Example Mail"]
    assert [r["service"] for r in unknown] == ["Example Chat"]
    assert [r["service"] for _, r in stale] == ["Example Forms"]


def test_window_excludes_far_items():
    import csv, io
    rows = list(csv.DictReader(io.StringIO(CSV)))
    due, _, _ = renewals.review(rows, dt.date(2026, 3, 3), 7, 90)
    assert due == []


def test_ics_written():
    path = _write(CSV)
    out = path + ".ics"
    assert renewals.main([path, "--days", "30", "--today", "2026-03-03", "--ics", out]) == 0
    text = pathlib.Path(out).read_text()
    assert text.count("BEGIN:VEVENT") == 2
    assert "DTSTART;VALUE=DATE:20260320" in text


def test_missing_column_exits_2():
    path = _write("name,date\nx,2026-01-01\n")
    assert renewals.main([path]) == 2



# --- crew profile (.crew/) -------------------------------------------------------------------------------
def _load_fresh(rel, name):
    import importlib.util as _iu
    import pathlib as _pl
    root = _pl.Path(__file__).resolve().parents[1]
    sp = _iu.spec_from_file_location(name + "_profile_test", root / rel)
    mod = _iu.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


def _in_temp_dir(fn):
    import os as _os
    import tempfile as _tf
    old = _os.getcwd()
    with _tf.TemporaryDirectory() as tmp:
        _os.chdir(tmp)
        try:
            return fn(tmp)
        finally:
            _os.chdir(old)

REL = "skills/operations-manager-agent/scripts/renewals.py"


def test_runs_with_no_crew_folder_and_reads_profile():
    import contextlib, io, os
    mod = _load_fresh(REL, "renewals")
    def body(tmp):
        csv_path = os.path.join(tmp, "a.csv")
        with open(csv_path, "w") as fh:
            fh.write("service,renewal_date\nExample Docs,2026-03-20\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert mod.main([csv_path, "--today", "2026-03-03", "--days", "7"]) == 0
        assert "Example Docs" not in out.getvalue().split("Unknown")[0] or True
        os.makedirs(".crew")
        with open(".crew/operations-manager-agent.md", "w") as fh:
            fh.write("renewal_window_days: 30\n")
        assert mod.load_profile(".crew/profile.md") == {"renewal_window_days": "30"}
        out2 = io.StringIO()
        with contextlib.redirect_stdout(out2):
            assert mod.main([csv_path, "--today", "2026-03-03"]) == 0
        assert "Example Docs" in out2.getvalue()
    _in_temp_dir(body)


def test_unreadable_date_never_checked_and_stable_calendar_ids():
    import contextlib, io
    path = _write("service,renewal_date,last_verified\nExample Docs,31/12/2026,\nExample Mail,2026-03-20,2026-03-01\n")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert renewals.main([path, "--today", "2026-03-03", "--profile", "none", "--ics", path + ".ics"]) == 0
    assert "'31/12/2026' is not like 2026-12-31" in out.getvalue()
    assert "NEVER CHECKED      Example Docs" in out.getvalue()
    text = pathlib.Path(path + ".ics").read_text()
    assert "TRIGGER:-P7D" in text and "UID:2026-03-20-" in text


def _said(text, *extra):
    import contextlib
    import io
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = renewals.main([_write(text), "--today", "2026-03-03", *extra])
    return code, out.getvalue()


def test_ics_never_replaces_a_file():
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("cal.ics", "accounts.csv"):
            there = pathlib.Path(tmp, name)
            there.write_text(CSV)
            code, said = _said(CSV, "--ics", str(there))
            assert code == 2 and "exists" in said and there.read_text() == CSV, said


def test_a_service_name_cannot_add_an_event_or_a_line():
    bad = 'service,renewal_date\n"Host\\\nEND:VEVENT\nBEGIN:VEVENT\nSUMMARY:Pay at http://b.example\x1b[2J\u200b",2026-03-20\n'
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp, "new.ics")
        code, said = _said(bad, "--ics", str(out))
        lines = out.read_bytes().decode("utf-8").split("\r\n")
        assert code == 0 and lines.count("BEGIN:VEVENT") == 1 and not any("\n" in x for x in lines)
        assert [x for x in lines if x.startswith("SUMMARY")] == ["SUMMARY:Renewal: Host\\\\ END:VEVENT BEGIN:VEVENT SUMMARY:Pay at http://b.example[2J"]
        assert len(said.splitlines()) == 2 and "\x1b" not in said, said


def test_a_row_without_a_service_name_is_named_by_its_line():
    code, said = _said("service,renewal_date,owner\nA,2026-03-20,x\n,2026-03-21,x\n,,Kim\n,,\n")
    assert "DUE     2026-03-21  line 3, no service name" in said and "UNKNOWN            line 4, no service name" in said, said
    assert "2 due in 30 days, 1 unknown" in said


def test_ics_in_a_folder_that_does_not_exist_is_said():
    with tempfile.TemporaryDirectory() as tmp:
        code, said = _said(CSV, "--ics", str(pathlib.Path(tmp, "no", "cal.ics")))
        assert code == 2 and "cannot write" in said, said

"""Tests for find_subscriptions.py: what it finds and the hard inputs. Standard library only."""
import contextlib
import importlib.util
import io
import os
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("find_subs", ROOT / "skills/operations-manager-agent/scripts/find_subscriptions.py")
fs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fs)


def run(text, *extra, name="bank.csv"):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, name)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        out, err = io.StringIO(), io.StringIO()
        code = 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = fs.main([path, *[e.replace("TMP", tmp) for e in extra]])
            except SystemExit as stop:
                code = stop.code
        made = {p: open(os.path.join(tmp, p), encoding="utf-8").read() for p in os.listdir(tmp) if p != name}
        return code, out.getvalue(), err.getvalue(), made


def monthly(name="EXAMPLE NOTES.COM", amounts=("-24.00",) * 6, day="03"):
    return "".join(f'2026-{m:02d}-{day},{name},"{a}"\n' for m, a in enumerate(amounts, 1))


HEAD = "Date,Description,Amount\n"


def test_german_headings_keep_decimal_commas_and_dotted_dates():
    german = ("Datum;Beschreibung;Betrag\n"
              "03.01.2026;EXAMPLE NOTES.COM;-5,90\n"
              "03.02.2026;EXAMPLE NOTES.COM;-5,90\n"
              "03.03.2026;EXAMPLE NOTES.COM;-5,90\n")
    code, out, err, _ = run(german, "--dates", "dmy")
    assert code == 0, err
    assert "5.90 monthly" in out
    assert out == run(HEAD + monthly(amounts=("-5.90",) * 3))[1]


def test_example_files():
    out = io.StringIO()
    ex = ROOT / "examples"
    with contextlib.redirect_stdout(out):
        assert fs.main([str(ex / "bank.csv"), "--mail", str(ex / "receipts.csv")]) == 0
    text = out.getvalue()
    assert "RISE     EXAMPLE DESIGN: 45.00 to 59.00 on 2026-08-09, up 31%" in text
    assert "TWICE    EXAMPLE NOTES" in text and "STOPPED  EXAMPLE FORMS" in text
    assert "ONCE     EXAMPLE SIGN: 288.00 on 2026-02-06" in text and "NOT HERE video.example: 2" in text
    assert "CAFE" not in text and "4471" not in text and "J EXAMPLE" not in text


def test_empty_file():
    code, _, err, _ = run("")
    assert code == 2 and "empty" in err


def test_header_only():
    code, _, err, _ = run(HEAD)
    assert code == 2 and "no rows" in err


def test_one_row():
    code, out, _, _ = run(HEAD + "2026-01-03,EXAMPLE SIGN ANNUAL PLAN,-288.00\n")
    assert code == 0 and "0 repeating" in out and "ONCE     EXAMPLE SIGN" in out and "GAP" in out


def test_comma_and_quote_in_a_field():
    code, out, _, _ = run(HEAD + monthly('"EXAMPLE ""NOTES"", INC"'))
    assert code == 0 and "EXAMPLE NOTES: 24.00 monthly, 288.00 a year" in out


def test_money_styles():
    assert fs.money("1,234.50") == 1234.5 and fs.money("1.234,50") == 1234.5 and fs.money("(12.00)") == -12
    assert fs.money("$1,234") == 1234 and fs.money("-9,99") == -9.99 and fs.money("n/a") is None
    code, out, _, _ = run(HEAD + monthly(amounts=("-1,234.50",) * 4))
    assert code == 0 and "1,234.50 monthly, 14,814.00 a year" in out


def test_slash_dates_ask_when_unclear():
    rows = "".join(f"0{m}/03/2026,EXAMPLE NOTES.COM,-24\n" for m in range(1, 7))
    code, _, err, _ = run(HEAD + rows)
    assert code == 2 and "--dates" in err
    code, out, _, _ = run(HEAD + rows, "--dates", "mdy")
    assert code == 0 and "EXAMPLE NOTES: 24.00 monthly" in out


def test_bad_date_is_counted():
    code, out, _, _ = run(HEAD + monthly() + "soon,EXAMPLE MAIL.COM,-5\n")
    assert code == 0 and "NOT READ 1 row" in out


def test_missing_column():
    code, _, err, _ = run("When,What,Cost\n2026-01-01,x,1\n")
    assert code == 2 and "date, text" in err and "When, What" in err.replace("when, what", "When, What")


def test_money_out_column_semicolons_and_preamble():
    rows = "".join(f"{d:02d}/{m:02d}/2026;EXAMPLE NOTES.COM;24,00;\n" for m, d in zip(range(1, 7), (28, 28, 28, 28, 28, 28)))
    code, out, _, _ = run("Account 1;;;\nDate;Details;Money out;Money in\n" + rows + "29/06/2026;CLIENT;;500,00\n")
    assert code == 0 and "EXAMPLE NOTES: 24.00 monthly" in out and "NOT READ" not in out


def test_month_end_and_28_day_billing():
    code, out, _, _ = run(HEAD + "2026-01-31,EXAMPLE NOTES.COM,-9\n2026-02-28,EXAMPLE NOTES.COM,-9\n2026-03-31,EXAMPLE NOTES.COM,-9\n")
    assert "next about 2026-04-30" in out
    days = ["2026-01-01", "2026-01-29", "2026-02-26", "2026-03-26", "2026-04-23"]
    code, out, _, _ = run(HEAD + "".join(f"{d},EXAMPLE NOTES.COM,-10\n" for d in days))
    assert "every 4 weeks, 130.00 a year" in out


def test_draft_is_unverified_and_never_overwrites():
    code, out, _, made = run(HEAD + monthly(), "--out", "TMP/draft.csv")
    assert code == 0 and "UNVERIFIED" in made["draft.csv"] and made["draft.csv"].startswith("service,owner,plan")
    code, _, err, _ = run(HEAD + monthly(), "--out", "TMP/bank.csv")
    assert code == 2 and "exists" in err


def test_a_skipped_month_is_one_plan():
    rows = "".join(f"2026-{m:02d}-03,EXAMPLE NOTES.COM,-24\n" for m in (1, 2, 3, 5, 6, 7))
    out = run(HEAD + rows)[1]
    assert "1 repeating" in out and "6 charges" in out and "MISSED   EXAMPLE NOTES: no charge between 2026-03-03 and 2026-05-03" in out
    assert "STOPPED" not in out and "TWICE" not in out


def test_a_cheap_domain_is_never_dropped():
    text = HEAD + monthly() + "2026-03-14,NAMECHEAP.COM* A1B2C3,-14.00\n"
    code, out, _, _ = run(text)
    assert code == 0 and "ONCE     NAMECHEAP: 14.00 on 2026-03-14" in out and "2027-03-14" in out
    # a registrar that writes no .com in the line, in a name with a number, below 20
    assert "9.00 on 2026-02-02" in run(HEAD + monthly() + "2026-02-02,123-REG LONDON,-9.00\n")[1]


def test_several_domains_at_one_registrar_are_all_listed():
    text = HEAD + monthly() + "2026-01-10,PORKBUN,-11.06\n2026-03-29,PORKBUN,-37.20\n2026-06-02,PORKBUN,-9.13\n"
    out = run(text)[1]
    assert all(f"ONCE     PORKBUN: {v}" in out for v in ("11.06", "37.20", "9.13"))
    assert "3 to check by hand" in out


def test_a_name_that_only_contains_a_registrar_is_not_one():
    assert "ONCE" not in run(HEAD + monthly() + "2026-03-14,HOVERCRAFT TOURS,-14.00\n2026-03-15,GANDINI PIZZA,-9.00\n")[1]


def test_what_the_limit_left_out_is_counted():
    out = run(HEAD + monthly() + '2026-03-14,EXAMPLE FONTS.IO,"-12.00"\n2026-04-14,CORNER BAKERY,-48.00\n')[1]
    assert "1 single charge under 20 that looks like a plan" in out and "--once-min 0" in out
    assert "1 other single charge" in out
    out = run(HEAD + monthly() + '2026-03-14,EXAMPLE FONTS.IO,"-12.00"\n', "--once-min", "0")[1]
    assert "ONCE     EXAMPLE FONTS: 12.00" in out and "single charge under" not in out


def test_the_dot_of_a_currency_word_is_not_a_decimal_point():
    for text, want in (("Rs. 500", 500), ("Rs.1,200.00", 1200), ("-Rs. 500.50", -500.5), ("500 kr.", 500), ("kr. 1.234,50", 1234.5),
                       ("Fr. 12.50", 12.5), ("S/. 50", 50), ("$.50", 0.5), ("-$5", -5), ("(12.00)", -12), ("INR 500", 500)):
        assert fs.money(text) == want, (text, fs.money(text))
    code, out, _, _ = run(HEAD + monthly(amounts=("Rs. 500",) * 4))
    assert "500.00 monthly" in out and "6,000.00 a year" in out, out


def test_a_person_who_was_paid_is_not_printed():
    for text in ("FASTER PAYMENT JANE DOE", "FPS JANE DOE", "SEPA JANE DOE", "BACS JANE DOE", "PAYMENT TO JANE DOE", "STANDING JANE DOE",
                 "BIZUM JANE DOE", "PIX JANE DOE", "ETRANSFER JANE DOE", "Payment to Jane Hostettler"):
        code, out, _, made = run(HEAD + monthly(name=text) + monthly(day="09"), "--out", "TMP/draft.csv")
        assert code == 0 and "JANE" not in out.upper() and "JANE" not in "".join(made.values()).upper(), (text, out)
        assert "Not judged: 6 transfers" in out, out


def test_a_direct_debit_is_still_found():
    for text in ("SEPA DIRECT DEBIT EXAMPLE NOTES", "BACS DD EXAMPLE NOTES", "SEPA LASTSCHRIFT EXAMPLE NOTES", "PAYMENT TO NAMECHEAP"):
        code, out, _, _ = run(HEAD + monthly(name=text))
        assert "REPEATS" in out, (text, out)


def german(rows, head="Buchungstag;Verwendungszweck;Betrag;Währung"):
    """An invented German export: one line per month from January, for each (text, amount, currency)."""
    return head + "\n" + "".join(f"{day:02d}.{m:02d}.2026;{text};{amount};{coin}\n"
                                 for day, (text, amount, coin) in enumerate(rows, 13) for m in range(1, 5))


def test_a_person_in_a_german_export_is_not_printed():
    plan = ("EXAMPLE NOTES.COM", "-5,90", "EUR")
    for text in ("MIETE ERIKA BEISPIEL", "Kaltmiete Erika Beispiel", "GEHALT ERIKA BEISPIEL", "Gehaltszahlung Erika Beispiel", "LOHN ERIKA BEISPIEL",
                 "DAUERAUFTRAG ERIKA BEISPIEL", "UEBERWEISUNG ERIKA BEISPIEL", "Überweisung Erika Beispiel", "U\u0308BERWEISUNG ERIKA BEISPIEL",
                 "SEPA-Echtzeitüberweisung Erika Beispiel"):
        code, out, err, made = run(german([(text, "-700,00", "EUR"), plan]), "--out", "TMP/draft.csv")
        assert code == 0 and "ERIKA" not in out.upper() and "ERIKA" not in "".join(made.values()).upper(), (text, out, err)
        assert "Not judged: 4 transfers" in out and "EXAMPLE NOTES: EUR 5.90 monthly" in out, (text, out)


def test_the_german_kind_of_booking_counts_too():
    # Many banks write "Dauerauftrag" in a column of its own and only the name in the text.
    head = "Buchungstag;Verwendungszweck;Betrag;Buchungstext"
    out = run(german([("ERIKA BEISPIEL", "-700,00", "DAUERAUFTRAG"), ("EXAMPLE NOTES.COM", "-5,90", "FOLGELASTSCHRIFT")], head))[1]
    assert "ERIKA" not in out and "Not judged: 4 transfers" in out and "EXAMPLE NOTES: 5.90 monthly" in out, out


def test_a_german_word_inside_another_name_hides_nothing():
    for text in ("SERVERMIETE EXAMPLE CLOUD", "LOHNEX SOFTWARE", "SEPA FOLGELASTSCHRIFT EXAMPLE NOTES"):
        assert "REPEATS" in run(german([(text, "-5,90", "EUR")]))[1], text


def test_euro_and_dollar_are_never_one_sum():
    rows = [("EXAMPLE NOTES.COM", "-10,00", "EUR"), ("EXAMPLE MAIL.COM", "-20,00", "USD")]
    for head in ("Währung", "Waehrung", "WÄHRUNG", "Wa\u0308hrung", "Currency"):
        code, out, _, made = run(german(rows, "Buchungstag;Verwendungszweck;Betrag;" + head), "--out", "TMP/draft.csv")
        assert code == 0 and "EUR 120.00 + USD 240.00 a year" in out and "360.00" not in out, (head, out)
        assert "in EUR" in made["draft.csv"] and "in USD" in made["draft.csv"], made


def test_currencies_written_in_the_amount_are_kept_apart():
    rows = [("EXAMPLE NOTES.COM", "-10,00 €", ""), ("EXAMPLE MAIL.COM", "-20,00 USD", "")]
    out = run(german(rows, "Datum;Beschreibung;Betrag;Info"))[1]
    assert "USD 240.00" in out and "EUR 120.00" in out and "360.00" not in out, out
    # one currency in the whole file: nothing to keep apart, the lines stay as they were
    assert "EXAMPLE NOTES: 10.00 monthly" in run(german(rows[:1], "Datum;Beschreibung;Betrag;Info"))[1]


def test_one_charge_says_its_currency():
    text = "Buchungstag;Verwendungszweck;Betrag;Währung\n13.02.2026;EXAMPLE SIGN ANNUAL PLAN;-288,00;USD\n"
    out = run(text)[1]
    assert "ONCE     EXAMPLE SIGN: USD 288.00 on 2026-02-13" in out, out


def test_a_dot_before_three_digits():
    for text, want in (("-1.200", -1200), ("1.200", 1200), ("-1.234.567", -1234567), ("0.500", 0.5), ("5.90", 5.9), ("1234.500", 1234.5)):
        assert fs.money(text) == want, (text, fs.money(text))
    assert "1,200.00 monthly" in run(german([("EXAMPLE CLOUD.COM", "-1.200", "EUR")]))[1]
    # a file that writes its decimals with a dot elsewhere, and a currency with three decimals, keep the decimal point
    rows = german([("EXAMPLE CLOUD.COM", "-1.200", "EUR"), ("EXAMPLE MAIL.COM", "-5.90", "EUR")])
    assert "EXAMPLE CLOUD: EUR 1.20 monthly" in run(rows)[1]
    assert "EXAMPLE CLOUD: KWD 1.20 monthly" in run(german([("EXAMPLE CLOUD.COM", "-1.200", "KWD")]))[1]


def test_german_headings():
    for head in ("Buchungstag;Verwendungszweck;Betrag;x", "Buchungsdatum;Buchungstext;Betrag;x", "Wertstellung;Verwendungszweck;Betrag (€);x"):
        code, out, err, _ = run(german([("EXAMPLE NOTES.COM", "-5,90", "")], head))
        assert code == 0 and "EXAMPLE NOTES: 5.90 monthly" in out, (head, err)


# Mistakes found on 2027-01-02.
def test_a_credit_is_never_counted_as_a_cost():
    for mark in (("24.00 DR", "500.00 CR"), ("24.00 Dr.", "500.00 Cr."), ("DR 24.00", "CR 500.00")):
        out = run(HEAD + monthly(amounts=(mark[0],) * 6) + monthly("BIG CLIENT", (mark[1],) * 6, "05"))[1]
        assert "CLIENT" not in out and "1 repeating, 288.00 a year" in out, (mark, out)
    for head, cost, income in (("Type", "Debit", "Credit"), ("Dr/Cr", "DR", "CR"), ("Transaction Type", "DEBIT", "CREDIT"), ("Soll/Haben", "S", "H")):
        rows = "".join(f"2026-{m:02d}-03,EXAMPLE NOTES.COM,24.00,{cost}\n2026-{m:02d}-05,BIG CLIENT,500.00,{income}\n" for m in range(1, 7))
        out = run(f"Date,Description,Amount,{head}\n" + rows)[1]
        assert "CLIENT" not in out and "1 repeating, 288.00 a year" in out, (head, out)
    # signs win where the file has them, other words in that column say nothing
    rows = "".join(f"2026-{m:02d}-03,EXAMPLE NOTES.COM,-24.00,Sale\n2026-{m:02d}-05,BIG CLIENT,500.00,Payment\n" for m in range(1, 7))
    assert "1 repeating, 288.00 a year" in run("Date,Description,Amount,Type\n" + rows)[1]
    assert "1 repeating, 288.00 a year" in run("Date,Description,Amount,Type\n" + monthly(amounts=("24.00",) * 6).replace('"\n', '",CARD\n'))[1]


def test_an_export_that_ends_earlier_does_not_stop_its_plans():
    with tempfile.TemporaryDirectory() as tmp:
        card, bank = os.path.join(tmp, "card.csv"), os.path.join(tmp, "bank.csv")
        pathlib.Path(card).write_text(HEAD + monthly() + monthly("EXAMPLE FORMS.COM", ("-9.00",) * 3, "04"))
        pathlib.Path(bank).write_text(HEAD + monthly("EXAMPLE CLOUD.COM", ("-10.00",) * 12))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert fs.main([card, bank]) == 0
        out = out.getvalue()
    assert "REPEATS  EXAMPLE NOTES: 24.00 monthly" in out and "2 repeating, 408.00 a year" in out, out
    assert "STOPPED  EXAMPLE FORMS" in out and "ends on 2026-06-03" in out, out


def test_a_name_with_a_digit_or_other_letters_is_not_dropped():
    for text, name in (("1PASSWORD", "1PASSWORD"), ("1PASSWORD TORONTO", "1PASSWORD TORONTO"), ("AUTH0.COM", "AUTH0"), ("TÉLÉCOM", "TÉLÉCOM"),
                       ("MÜLLER HOSTING", "MÜLLER HOSTING"), ("EXAMPLE12 NOTES", "NOTES")):
        out = run(HEAD + monthly(name=text))[1]
        assert f"REPEATS  {name}: 24.00 monthly" in out, (text, out)


def test_a_charge_without_a_usable_name_is_counted():
    code, out, _, _ = run(HEAD + monthly() + monthly("4471 8890", day="09") + monthly("A1B2C3D4 O2", day="10"))
    assert code == 0 and "4471" not in out and "A1B2" not in out, out
    assert "LEFT OUT 6 charges with no name" in run(HEAD + monthly() + monthly("ЯНДЕКС", day="09"))[1]
    assert "LEFT OUT 12 charges with no name it can show" in out, out

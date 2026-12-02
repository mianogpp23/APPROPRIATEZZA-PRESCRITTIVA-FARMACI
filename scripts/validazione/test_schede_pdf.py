#!/usr/bin/env python3
"""Test browser per le schede DPC "Insuline non DPC" e "Ricetta medica".

Le schede devono riportare il contenuto del DPC in HTML (tabelle e testo),
non incorporare il PDF: il test fallisce se compare un iframe verso il PDF.
"""
from __future__ import annotations

import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def main() -> int:
    port = free_port()
    server = subprocess.Popen(
        ["bash", "serve.sh", str(port)], cwd=ROOT,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    base_url = f"http://127.0.0.1:{port}"
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        checks.append((name, bool(condition), detail))

    try:
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.5).close()
                break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("server locale non raggiungibile")

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, args=["--no-sandbox"])
            page = browser.new_page(viewport={"width": 1400, "height": 1000})
            errors: list[str] = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on(
                "console",
                lambda msg: errors.append(f"console.{msg.type}: {msg.text}")
                if msg.type == "error" and "favicon" not in msg.text
                else None,
            )
            page.add_init_script(
                "try { localStorage.setItem('dpc-consenso', '1'); } catch (e) {}"
            )

            # ---------- Insuline non DPC ----------
            response = page.goto(f"{base_url}/insuline_non_dpc.html", wait_until="domcontentloaded")
            check(
                "pagina Insuline non DPC raggiungibile",
                response is not None and response.status == 200,
                str(response.status if response else "nessuna risposta"),
            )
            check(
                "titolo Insuline non DPC",
                (page.locator("h1").text_content() or "").strip() == "Insuline non DPC",
            )
            pdf_frames = page.locator('iframe[src*=".pdf"]')
            check("nessun PDF incorporato", pdf_frames.count() == 0, f"{pdf_frames.count()} iframe PDF")
            tables = page.locator("table.data-table")
            check("tabella del DPC riportata in HTML", tables.count() == 2, f"{tables.count()} tabelle")

            body_text = page.locator("body").inner_text().lower()
            for needle in (
                "045481052",       # INSULIN LISPRO SANOFI*SOLOS 5P
                "033637190",       # HUMALOG*KWIKPEN 100U/ML BORDEA
                "048857041",       # INSULINA ASPART SAN*SC 5CAR
                "034498093",       # NOVORAPID*FLEXSPEN 3ML 100U/ML
                "1,273",
                "1,325",
                "0,995",
                "INSULINA LISPRO",
                "INSULINA ASPART",
                "A10AB04",
                "A10AB05",
                "a maggior costo",
                "prescrizione di terapia a maggior costo",
                "continuità terapeutica",
                "minor costo",
                "biosimilare",
            ):
                check(f"contenuto p. 64: «{needle}»", needle.lower() in body_text)

            # ---------- Ricetta medica ----------
            response = page.goto(f"{base_url}/ricetta_medica.html", wait_until="domcontentloaded")
            check(
                "pagina Ricetta medica raggiungibile",
                response is not None and response.status == 200,
                str(response.status if response else "nessuna risposta"),
            )
            check(
                "titolo Ricetta medica",
                (page.locator("h1").text_content() or "").strip() == "Ricetta medica",
            )
            check(
                "nessun PDF incorporato (ricetta)",
                page.locator('iframe[src*=".pdf"]').count() == 0,
            )

            body_text = page.locator("body").inner_text().lower()
            for needle in (
                "DPR 371/98",
                "La ricetta medica ripetibile",
                "La Ricetta medica non ripetibile",
                "NORLEVO",
                "ISOTRETINOINA",
                "ACITRETINA",
                "La ricetta medica limitativa",
                "Kayexalate",
                "Teglutik",
                "CAVERJECT",
                "LA RICETTA VETERINARIA",
                "Ricetta Elettronica Veterinaria",
                "27 settembre 2022",
                "vetinfo.it",
                "Sostituzione del farmaco",
                "Obbligo di conservazione",
                "Modalità in caso di emergenze",
            ):
                check(f"contenuto pp. 68-70: «{needle}»", needle.lower() in body_text)

            # ---------- Navigazione ----------
            page.goto(f"{base_url}/index_list.html", wait_until="domcontentloaded")
            insuline_item = page.locator('.side .item[data-href="insuline_non_dpc.html"]')
            ricetta_item = page.locator('.side .item[data-href="ricetta_medica.html"]')
            check("voce Insuline non DPC nel menu", insuline_item.count() == 1)
            check("voce Ricetta medica nel menu", ricetta_item.count() == 1)
            if insuline_item.count() == 1:
                insuline_item.click()
                page.wait_for_function(
                    "document.querySelector('#viewer').getAttribute('src') === 'insuline_non_dpc.html'"
                )
                check(
                    "menu apre Insuline non DPC",
                    page.locator("#viewer").get_attribute("src") == "insuline_non_dpc.html",
                )
            if ricetta_item.count() == 1:
                ricetta_item.click()
                page.wait_for_function(
                    "document.querySelector('#viewer').getAttribute('src') === 'ricetta_medica.html'"
                )
                check(
                    "menu apre Ricetta medica",
                    page.locator("#viewer").get_attribute("src") == "ricetta_medica.html",
                )

            page.goto(f"{base_url}/home.html", wait_until="domcontentloaded")
            page.wait_for_selector("a.sphere")
            check(
                "sfera Insuline non DPC",
                page.locator('a.sphere[href="insuline_non_dpc.html"]').count() == 1,
            )
            check(
                "sfera Ricetta medica",
                page.locator('a.sphere[href="ricetta_medica.html"]').count() == 1,
            )
            check("nessun errore JavaScript", not errors, "; ".join(errors[:3]))
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    passed = sum(1 for _, ok, _ in checks if ok)
    for name, ok, detail in checks:
        suffix = f"  [{detail}]" if detail and not ok else ""
        print(("  OK  " if ok else "  KO  ") + name + suffix)
    print(f"\n{passed}/{len(checks)} controlli superati")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())

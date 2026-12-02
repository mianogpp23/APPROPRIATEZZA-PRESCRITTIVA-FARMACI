#!/usr/bin/env python3
"""Test browser per le schede PDF del portale DPC."""
from __future__ import annotations

import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PDF = "docs/dpc-controllo-appropriatezza.pdf"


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
            insuline_frame = page.locator('iframe.pdf-frame[src$="#page=64"]')
            check("PDF pagina 64 incorporato", insuline_frame.count() == 1)
            check(
                "titolo accessibile PDF pagina 64",
                bool((insuline_frame.get_attribute("title") or "").strip())
                if insuline_frame.count() == 1 else False,
            )
            check(
                "link diretto alla pagina 64",
                page.locator(f'a.pdf-source[href="{PDF}#page=64"]').count() == 1,
            )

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
            ricetta_frames = page.locator("iframe.pdf-frame")
            check("due PDF incorporati", ricetta_frames.count() == 2)
            if ricetta_frames.count() == 2:
                srcs = [ricetta_frames.nth(i).get_attribute("src") or "" for i in range(2)]
                titles = [ricetta_frames.nth(i).get_attribute("title") or "" for i in range(2)]
                check("PDF pagina 68 incorporato", any(src.endswith("#page=68") for src in srcs), str(srcs))
                check("PDF pagina 70 incorporato", any(src.endswith("#page=70") for src in srcs), str(srcs))
                check("titoli accessibili dei PDF", all(title.strip() for title in titles), str(titles))
            else:
                check("PDF pagina 68 incorporato", False)
                check("PDF pagina 70 incorporato", False)
                check("titoli accessibili dei PDF", False)
            check(
                "link diretti alle pagine 68 e 70",
                page.locator(f'a.pdf-source[href="{PDF}#page=68"]').count() == 1
                and page.locator(f'a.pdf-source[href="{PDF}#page=70"]').count() == 1,
            )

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

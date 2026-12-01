"""Terminal de Montería: read https://www.terminaldemonteria.com/viajar for every destination.

The page only shows operators after a destination is picked in the dropdown (loaded by JavaScript),
so this uses a headless browser (Playwright). Output: raw/departures/CO002236.csv

    pip install playwright && playwright install chromium
    python scripts/scrapers/monteria.py
"""
import csv
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "https://www.terminaldemonteria.com/viajar"
OUT = Path(__file__).resolve().parents[2] / "raw" / "departures" / "CO002236.csv"
FIELDS = ["destination", "source_name", "phone", "vehicle", "horario", "via", "duration", "website"]
LABELS = {"telefono": "phone", "clase vehiculo": "vehicle", "horario": "horario", "via/ruta": "via",
          "duracion recorrido": "duration", "web": "website"}

EXTRACT = """
() => {
  const h3 = [...document.querySelectorAll('h3')].find(h => /DESDE MONTERIA HASTA/i.test(h.textContent));
  if (!h3) return null;
  const box = h3.parentElement;
  return {heading: h3.textContent.trim(), cards: [...box.querySelectorAll('h5')].map(h5 => {
    const card = h5.parentElement;
    const fields = {};
    card.querySelectorAll('em').forEach(em => {
      const st = em.querySelector('strong');
      if (!st) return;
      const label = st.textContent.replace(':', '').trim().toLowerCase();
      const a = em.querySelector('a');
      let value = em.textContent.replace(st.textContent, '').trim();
      if (a && a.getAttribute('href')) value = a.getAttribute('href').trim();
      fields[label] = value.replace(/\\s+/g, ' ');
    });
    return {name: h5.textContent.trim(), fields};
  })};
}
"""


def main():
    rows = []
    with sync_playwright() as p:
        page = p.chromium.launch().new_page()
        page.goto(URL, wait_until="networkidle", timeout=120000)
        sel = page.locator("select").first
        options = [(o.get_attribute("value"), o.inner_text().strip()) for o in sel.locator("option").all()]
        options = [(v, t) for v, t in options if v and not t.lower().startswith("seleccione")]
        print(f"{len(options)} destinations")
        prev = None
        for value, dest in options:
            sel.select_option(value=value)
            try:
                page.wait_for_function(
                    """([d, prev]) => {
                      const n = s => s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toUpperCase().replace(/\\s+/g, ' ').trim();
                      const h = [...document.querySelectorAll('h3')].find(h => /HASTA/i.test(h.textContent));
                      return h && h.textContent !== prev && n(h.textContent).endsWith(n(d));
                    }""", arg=[dest, prev], timeout=30000)
            except Exception:
                data = page.evaluate(EXTRACT) or {}
                print(f"  {dest}: SKIPPED, page shows {data.get('heading')!r}")
                continue
            page.wait_for_timeout(800)
            data = page.evaluate(EXTRACT) or {"cards": []}
            prev = data.get("heading")
            for c in data["cards"]:
                r = {"destination": dest, "source_name": c["name"]}
                for k, v in c["fields"].items():
                    if k in LABELS:
                        r[LABELS[k]] = v
                rows.append(r)
            print(f"  {dest}: {len(data['cards'])} operators")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: re.sub(r"\s+", " ", r.get(k, "") or "").strip() for k in FIELDS})
    print(f"{len(rows)} rows -> {OUT}")


if __name__ == "__main__":
    main()

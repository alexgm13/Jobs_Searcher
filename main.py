import asyncio
import json
import random
from playwright.async_api import async_playwright


BASE_URL = "https://pe.computrabajo.com"
START_URL = f"{BASE_URL}/trabajo-de-analista-de-datos-en-lima"
OUTPUT_FILE = "empleos.json"


async def scrape_page(page, url):
    """Scrapea una página y retorna los empleos + la siguiente URL."""
    await page.goto(url, timeout=30000)
    await page.wait_for_selector(".box_offer", timeout=10000)

    return await page.evaluate("""() => {
        const elementos = document.querySelectorAll('.box_offer, .tc.mbB.pt30.pb30, .b_primary.w48.cp');
        const empleos = [];
        let next_url = "";

        for (const elemento of elementos) {

            if (elemento.classList.contains('tc')) {
                break;
            }

            if (elemento.classList.contains('box_offer')) {
                const titulo = elemento.querySelector('.js-o-link.fc_base')?.innerText.trim() || "";
                const empresa = elemento.querySelector('.fc_base.t_ellipsis')?.innerText.trim() || "";
                const url = elemento.querySelector('.js-o-link.fc_base')?.href || "";
                const fecha = elemento.querySelector('.fs13.fc_aux.mt15')?.innerText.trim() || "";
                empleos.push({
                    "titulo": titulo,
                    "empresa": empresa,
                    "url": url,
                    "fecha": fecha
                });
            }

            if (elemento.classList.contains('b_primary')) {
                next_url = elemento?.getAttribute('data-path') || "";
            }
        }

        return { empleos, next_url };
    }""")


def save_results(empleos, filepath):
    """Guarda los resultados en un archivo JSON."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(empleos, f, ensure_ascii=False, indent=2)
    print(f"💾 Guardados {len(empleos)} empleos en {filepath}")


async def main():
    url = START_URL
    todos_los_empleos = []

    async with async_playwright() as p:
        browser = await p.firefox.launch()
        page = await browser.new_page()

        try:
            while url:
                print(f"🔍 Scrapeando: {url}")

                try:
                    data = await scrape_page(page, url)
                except Exception as e:
                    print(f"❌ Error en {url}: {e}")
                    break

                resultados = data.get("resultados", [])
                next_path = data.get("next_url", "")

                todos_los_empleos.extend(resultados)
                print(f"   ✅ {len(resultados)} empleos encontrados (total: {len(todos_los_empleos)})")

                # Guardar progresivamente
                save_results(todos_los_empleos, OUTPUT_FILE)

                # Construir siguiente URL o terminar
                if next_path:
                    url = next_path
                else:
                    print("🏁 No hay más páginas.")
                    url = ""

                # Delay para evitar bloqueo
                if url:
                    delay = random.uniform(1.5, 3.5)
                    print(f"   ⏳ Esperando {delay:.1f}s...")
                    await asyncio.sleep(delay)

        finally:
            await page.close()
            await browser.close()
            print("🔒 Browser cerrado.")

    print(f"\n✅ Scraping finalizado. Total: {len(todos_los_empleos)} empleos.")


asyncio.run(main())
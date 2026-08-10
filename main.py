import asyncio
import random
import json
from playwright.async_api import async_playwright, Page


BASE_URL = "https://pe.computrabajo.com"
START_URL = f"{BASE_URL}/trabajo-de-programador-web-en-lima"
OUTPUT_FILE = "jobs.json"


async def scrape_description(page : Page, url :str):
    await page.goto(url, timeout = 30000)
    await page.wait_for_selector(".mb40.pb40.bb1", timeout=10000)
    return await page.evaluate("""() => {
        let descripcion = ""
        try{
            const contenedor = document.querySelector('.mb40.pb40.bb1');
            const elemento = contenedor.querySelector('p.mbB')?.innerText.trim() || "";
            if(descripcion){
                descripcion = elemento
            }
        }
        catch(e){
            
        }
        return descripcion
    }""")
    

async def scrape_page(page: Page, url : str):
    """Scrapea una página y retorna los jobs + la siguiente URL."""
    await page.goto(url, timeout=30000)
    await page.wait_for_selector(".box_offer", timeout=10000)

    return await page.evaluate("""() => {
        let jobs = [];
        let next_url = "";
        let message = "";
        try{
            const elementos = document.querySelectorAll('.box_offer, .tc.mbB.pt30.pb30, .b_primary.w48.cp');
            for (const elemento of elementos) {
                if (elemento.classList.contains('tc')) {
                    break;
                }
                if (elemento.classList.contains('box_offer')) {
                    const id_empleo = elemento.getAttribute('data-id') || "";
                    const cargo = elemento.querySelector('.js-o-link.fc_base')?.innerText.trim() || "";
                    const empresa = elemento.querySelector('.fc_base.t_ellipsis')?.innerText.trim() || "";
                    const url = elemento.querySelector('.js-o-link.fc_base')?.href || "";
                    const fecha = elemento.querySelector('.fs13.fc_aux.mt15')?.innerText.trim() || "";
                    const ubicacion = elemento.querySelectorAll('.fs16.fc_base.mt5')[1]?.innerText.trim() || "";
                    jobs.push({
                        "id_empleo": id_empleo,
                        "cargo": cargo,
                        "empresa": empresa,
                        "url": url,
                        "fecha": fecha,
                        "ubicacion":ubicacion
                    });
                }
    
                if (elemento.classList.contains('b_primary')) {
                    next_url = elemento?.getAttribute('data-path') || "";
                }
            }
        }
        catch(e){
            message = e.message;
        }

        return { 
            jobs, 
            next_url, 
            message
        };
    }""")


def save_results(jobs, filepath):
    """Guarda los resultados en un archivo JSON."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=2)
    print(f"💾 Guardados {len(jobs)} jobs en {filepath}")

def get_jobs(filepath):
    with open(filepath, mode="r", encoding="utf-8") as f:
        f.read()


async def main():
    url = START_URL
    all_jobs = []

    async with async_playwright() as p:
        browser = await p.firefox.launch()
        page = await browser.new_page()
        while url:
            try:
                data = await scrape_page(page, url)
            except Exception as e:
                print(f"❌ Error en {url}: {e}")
                break

            jobs = data.get("jobs", [])
            next_path = data.get("next_url", "")
            message = data.get("message", "")
            print(f"mensaje : {message}")

            all_jobs.extend(jobs)
            save_results(all_jobs, OUTPUT_FILE)
            if next_path:
                url = next_path
            else:
                url = ""
            wait_time = random.uniform(2.0, 3.0)
            await asyncio.sleep(wait_time)  
            print(f"Tiempo esperado:{wait_time}")
        
        await browser.close()
        print("🔒 Browser cerrado.")

    print(f"\n✅ Scraping finalizado. Total: {len(all_jobs)} jobs.")



asyncio.run(main())
import asyncio
from playwright.async_api import async_playwright


url = "https://pe.computrabajo.com/trabajo-de-programador-web-en-lima?p=2"

async def main():
    async with async_playwright() as p:
        browser  = await p.firefox.launch() 
        page = await browser.new_page()
        await page.goto(url)
        await page.wait_for_selector(".box_offer")
        elementos = await page.evaluate("""() => {
            const elementos = document.querySelectorAll('.box_offer, .tc.mbB.pt30.pb30');
            const resultados = [];

            for (const elemento of elementos) {
                
                if (elemento.classList.contains('tc')) {
                    break;
                }
                
                if (elemento.classList.contains('box_offer')) {
                    const titulo = elemento.querySelector('.js-o-link.fc_base')?.innerText.trim() || "";
                    const empresa = elemento.querySelector('.js-o-link.fc_base')?.innerText.trim() || "";
                    const url = elemento.querySelector('.js-o-link.fc_base')?.innerText.trim() || "";
                    const fecha = elemento.querySelector('.fs13 fc_aux mt15')?.innerText.trim() || "";
                    resultados.push({
                        "titulo" : titulo,
                        "empresa" : empresa,
                        "url" : url,
                        "fecha" : fecha
                    });
                }
            }
            
            return resultados; // Se envía de vuelta a Python como una lista
        }""")
        print(elementos)
        await browser.close()

asyncio.run(main())
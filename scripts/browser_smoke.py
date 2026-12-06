"""Isolated browser tests on a local fixture, without external browsing."""
import asyncio,json,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from importlib.metadata import version
from pathlib import Path
from playwright.async_api import async_playwright
from crawl4ai import AsyncWebCrawler,BrowserConfig,CrawlerRunConfig

class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        body=b'<html><head><title>AgroEngine fixture</title></head><body><main><h1>Farm research fixture</h1><p>Local synthetic research data for browser integration testing.</p><div id="dynamic"></div><script>document.getElementById("dynamic").textContent="Dynamic fixture ready";</script></main></body></html>'
        self.send_response(200);self.send_header("Content-Type","text/html");self.end_headers();self.wfile.write(body)

async def run(url,report):
    async with async_playwright() as p:
        browser=await p.chromium.launch(headless=True)
        try:
            page=await browser.new_page()
            await page.goto(url,timeout=15000)
            assert await page.locator("#dynamic").inner_text()=="Dynamic fixture ready"
            report["playwright"]={"status":"passed","version":version("playwright")}
        finally:await browser.close()
    async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
        result=await crawler.arun(url=url,config=CrawlerRunConfig())
        assert result.success and "Farm research fixture" in str(result.markdown),str(result.error_message)
        report["crawl4ai"]={"status":"passed","version":version("crawl4ai")}

if __name__=="__main__":
    server=ThreadingHTTPServer(("127.0.0.1",0),Fixture)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    report={"fixture_only":True,"production_approved":False}
    try:asyncio.run(run("http://127.0.0.1:"+str(server.server_port)+"/",report))
    except Exception as e:
        report["error"]=str(e)[:500]
        raise
    finally:
        Path("browser-smoke.json").write_text(json.dumps(report,indent=2))
        server.shutdown();server.server_close()

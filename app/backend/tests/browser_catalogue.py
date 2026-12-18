"""Manual browser check: start Vite on 5173, then run this from app/backend.

Uses real API routes with a temporary in-memory database and test identity.
Never connects to MongoDB or modifies shared data. Screenshots use synthetic
image fixtures, not production/demo photographs. Requires playwright chromium.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def serve():
    from contextlib import asynccontextmanager
    from tempfile import TemporaryDirectory
    import uvicorn
    from mongomock_motor import AsyncMongoMockClient
    from amaply_api import db
    from amaply_api.main import app
    from amaply_api.deps import current_user
    from amaply_api.routers import catalogue
    from amaply_api.schemas import UserPublic

    @asynccontextmanager
    async def lifespan(app):
        db._client = AsyncMongoMockClient()
        with TemporaryDirectory() as images:
            catalogue.IMAGES = Path(images)
            yield

    app.router.lifespan_context = lifespan
    app.dependency_overrides[current_user] = lambda: UserPublic(
        id="browser-producer", name="Test Producer", email="test@example.com",
        role="producer", amap_id="browser-amap")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")


def check():
    import subprocess
    import time
    from io import BytesIO
    from urllib.request import urlopen
    from PIL import Image
    from playwright.sync_api import sync_playwright, expect

    # Refuse to interfere with an existing backend on this port.
    import socket
    with socket.socket() as sock:
        if sock.connect_ex(("127.0.0.1", 8000)) == 0:
            raise RuntimeError("Port 8000 is in use; stop that server before this isolated check.")
    server = subprocess.Popen([sys.executable, __file__, "--serve"])
    try:
        for attempt in range(50):
            try:
                urlopen("http://127.0.0.1:8000/openapi.json").close()
                break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Test backend did not start")
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.add_init_script("localStorage.setItem('amaply.token', 'browser-test');")
            page.goto("http://127.0.0.1:5173/catalogue")
            expect(page.get_by_text("Your catalogue is empty.", exact=False)).to_be_visible()
            page.get_by_role("button", name="Add product", exact=True).click()
            page.get_by_label("Name", exact=True).fill("Cenouras")
            page.get_by_label("Brief description").fill("Produção biológica")
            page.get_by_label("Reference price").fill("2.35")
            page.get_by_label("Delivery unit", exact=True).select_option("kg")
            output = BytesIO()
            Image.new("RGB", (320, 200), "#d8a44b").save(output, "PNG")
            page.locator('input[type="file"]').set_input_files({"name": "fixture.png", "mimeType": "image/png", "buffer": output.getvalue()})
            expect(page.locator(".catalogue-preview")).to_be_visible()
            page.get_by_role("button", name="Save product", exact=True).click()
            expect(page.get_by_role("heading", name="Cenouras", exact=True)).to_be_visible()
            page.get_by_role("button", name="Add product", exact=True).click()
            page.get_by_label("Name", exact=True).fill("Seasonal basket")
            page.get_by_label("Product type").select_option("composite")
            page.get_by_label("Brief description").fill("Variable seasonal contents")
            page.get_by_label("Reference price").fill("15.00")
            page.get_by_label("Delivery unit", exact=True).select_option("basket")
            page.locator('input[type="checkbox"]').check()
            page.get_by_role("combobox", name="Quantity type", exact=False).select_option("exact")
            page.get_by_label("Reference quantity").fill("1.5")
            page.locator('input[type="file"]').set_input_files({"name": "fixture.png", "mimeType": "image/png", "buffer": output.getvalue()})
            expect(page.locator(".catalogue-preview")).to_be_visible()
            page.get_by_role("button", name="Save product", exact=True).click()
            expect(page.locator("article")).to_have_count(2)
            page.locator("article").filter(has=page.get_by_role("heading", name="Seasonal basket", exact=True)).get_by_role("button", name="Edit product").click()
            page.get_by_role("combobox", name="Quantity type", exact=False).select_option("range")
            page.get_by_label("Minimum", exact=False).fill("0.75")
            page.get_by_label("Maximum", exact=False).fill("1.25")
            page.get_by_role("button", name="Save product", exact=True).click()
            expect(page.get_by_text("Approximately 0.75–1.25 kg", exact=False)).to_be_visible()
            page.locator("article").filter(has=page.get_by_role("heading", name="Cenouras", exact=True)).get_by_role("button", name="Edit product").click()
            page.get_by_label("Name", exact=True).fill("Cenouras frescas")
            page.get_by_role("button", name="Save product", exact=True).click()
            expect(page.get_by_role("heading", name="Cenouras frescas", exact=True)).to_be_visible()
            page.reload()
            expect(page.locator("article")).to_have_count(2)
            expect(page.get_by_text("Approximately 0.75–1.25 kg", exact=False)).to_be_visible()
            screenshots = Path(__file__).resolve().parents[3] / "docs/sprint1/screenshots"
            screenshots.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(screenshots / "us1-desktop.en.png"), full_page=True)
            page.set_viewport_size({"width": 360, "height": 800})
            page.evaluate("window.scrollTo(0, 0)")
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "Mobile page overflows"
            page.get_by_role("button", name="PT", exact=True).click()
            page.evaluate("window.scrollTo(0, 0)")
            expect(page.get_by_role("button", name="Adicionar produto", exact=True)).to_be_visible()
            page.screenshot(path=str(screenshots / "us1-mobile.pt.png"), full_page=True)
            expect(page.get_by_text("Aproximadamente 0,75–1,25 kg", exact=False)).to_be_visible()
            page.locator("article").filter(has=page.get_by_role("heading", name="Seasonal basket", exact=True)).get_by_role("button", name="Editar produto").click()
            expect(page.get_by_label("Mínimo", exact=False)).to_have_value("0.75")
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "Mobile range form overflows"
            page.screenshot(path=str(screenshots / "us1-basket-range.pt.png"), full_page=True)
            page.get_by_role("button", name="Cancelar", exact=True).click()
            page.get_by_role("button", name="Adicionar produto", exact=True).click()
            expect(page.get_by_label("Nome", exact=True)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "Mobile form overflows"
            page.screenshot(path=str(screenshots / "us1-form.pt.png"), full_page=True)
            assert not errors, errors
            browser.close()
            print("Browser check passed: simple/composite, exact/range edits, reload, EN/PT ranges, 360px forms; no page errors.")
    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    serve() if "--serve" in sys.argv else check()

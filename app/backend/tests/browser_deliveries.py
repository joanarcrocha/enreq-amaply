"""Run from app/backend with Vite on 5173. Isolated US6 browser evidence."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def serve():
    from contextlib import asynccontextmanager
    import uvicorn
    from mongomock_motor import AsyncMongoMockClient
    from amaply_api import db
    from amaply_api.main import app
    from amaply_api.deps import current_user
    from amaply_api.schemas import UserPublic

    @asynccontextmanager
    async def lifespan(app):
        db._client = AsyncMongoMockClient()
        for i in range(3):
            await db.get_db().subscription_allocations.insert_one({"_id": f"allocation-{i}",
                "producer_id": "p1", "amap_id": "a1", "coproducer_id": f"c{i}",
                "coproducer_name": f"Test member {i+1}", "subscription_id": f"s{i}",
                "offer_id": "offer-1", "period_id": "period-1", "product_id": "carrots",
                "product_name": "Cenouras", "delivery_date": "2026-12-01", "collection_point": "Porto",
                "unit": "kg", "expected_quantity": "2.5", "status": "active",
                "agreed_unit_price": {"amount": "2.35", "currency": "EUR"}})
        yield
    app.router.lifespan_context = lifespan
    app.dependency_overrides[current_user] = lambda: UserPublic(id="p1", name="Test Producer",
        email="p@example.com", role="producer", amap_id="a1")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")


def check():
    import socket, subprocess, time
    from urllib.request import urlopen
    from playwright.sync_api import sync_playwright, expect
    with socket.socket() as sock:
        if sock.connect_ex(("127.0.0.1", 8000)) == 0:
            raise RuntimeError("Port 8000 is in use; stop that server before this isolated check.")
    server = subprocess.Popen([sys.executable, __file__, "--serve"])
    try:
        for _ in range(50):
            try:
                urlopen("http://127.0.0.1:8000/openapi.json").close()
                break
            except OSError:
                time.sleep(.1)
        else:
            raise RuntimeError("Backend did not start")
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 950}, reduced_motion="reduce")
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.add_init_script("localStorage.setItem('amaply.token', 'browser-test');")
            page.goto("http://127.0.0.1:5173/deliveries")
            expect(page.locator(".delivery-card")).to_have_count(3)
            row = page.locator(".delivery-card").first
            expect(row.get_by_text("Not recorded", exact=True)).to_be_visible()
            row.get_by_label("Quantity delivered", exact=False).fill("0")
            row.get_by_role("combobox", name="Resolution", exact=True).select_option("refund")
            row.get_by_role("button", name="Confirm delivery", exact=True).click()
            expect(page.locator(".delivery-card").first.get_by_text("Delivery recorded", exact=True)).to_be_visible()
            row = page.locator(".delivery-card").nth(1)
            row.get_by_label("Quantity delivered", exact=False).fill("3.125")
            row.get_by_role("button", name="Confirm delivery", exact=True).click()
            expect(page.locator(".delivery-card").nth(1).get_by_text("Delivery recorded", exact=True)).to_be_visible()
            page.reload()
            expect(page.get_by_text("Delivery recorded", exact=True)).to_have_count(2)
            expect(page.locator(".delivery-card").nth(2).get_by_text("Not recorded", exact=True)).to_be_visible()
            screenshots = Path(__file__).resolve().parents[3] / "docs/sprint1/screenshots"
            screenshots.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(screenshots / "us6-desktop.en.png"), full_page=True)
            page.set_viewport_size({"width": 360, "height": 800})
            page.get_by_role("button", name="PT", exact=True).click()
            expect(page.get_by_role("button", name="Confirmar entrega", exact=True)).to_be_visible()
            page.evaluate("window.scrollTo(0,0)")
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            page.screenshot(path=str(screenshots / "us6-mobile.pt.png"), full_page=True)
            page.get_by_label("Data de entrega (opcional)").fill("2026-12-02")
            expect(page.locator(".delivery-card")).to_have_count(0)
            expect(page.get_by_text("Não existem entregas subscritas", exact=False)).to_be_visible()
            assert not errors, errors
            browser.close()
            print("US6 browser check passed: zero/refund, surplus, reload, unrecorded distinction, EN/PT, date filter, 360px; no page errors.")
    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    serve() if "--serve" in sys.argv else check()

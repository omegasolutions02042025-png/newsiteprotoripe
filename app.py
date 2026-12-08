"""Serve editable archived HTML pages through a standalone FastAPI app."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

ROOT = Path(__file__).resolve().parent
PAGES = json.loads((ROOT / "data" / "pages.json").read_text(encoding="utf-8"))["pages"]
app = FastAPI(title="Nearshore site prototype", docs_url=None, redoc_url=None)
app.mount("/prototype-static", StaticFiles(directory=ROOT / "static"), name="prototype_static")
templates = Jinja2Templates(directory=ROOT / "templates")

MENU = {
    "Services": [("Staff augmentation", "/staff-augmentation"), ("Custom software development", "/custom-software-development"), ("Dedicated teams", "/it-outsourcing"), ("Operational hubs", "/staff-augmentation/operational-hubs")],
    "Expertise": [("Web app development", "/expertise/web-development-expertise"), ("Mobile app development", "/expertise/mobile-app-development"), ("Data engineering", "/expertise/data-engineering"), ("Machine learning & AI", "/expertise/machine-learning-ai"), ("DevOps", "/expertise/devops"), ("Quality assurance", "/expertise/quality-assurance")],
    "Industries": [("Fintech", "/industries/fintech"), ("Healthcare", "/industries/healthcare"), ("Retail", "/industries/retail"), ("Supply chain", "/industries/supply-chain"), ("EdTech", "/industries/edtech")],
    "Clients": [("All success stories", "/success-stories"), ("iHerb", "/success-stories/iherb"), ("Bonside", "/success-stories/bonside"), ("Huckleberry", "/success-stories/huckleberry"), ("Paragon", "/success-stories/paragon")],
    "About": [("Company", "/about-us/company"), ("Careers", "/about-us/careers"), ("Blog", "/blog"), ("Resources", "/resources"), ("Newsroom", "/newsroom")],
}
def _render(request: Request, path: str):
    if path not in PAGES:
        raise HTTPException(status_code=404, detail="This page is not in the prototype.")
    relative = Path("index.html" if path == "/" else path.lstrip("/") + ".html")
    pages_dir = (ROOT / "pages").resolve()
    file = (pages_dir / relative).resolve()
    if not file.is_relative_to(pages_dir) or not file.is_file():
        raise HTTPException(status_code=404, detail="The archived HTML file is missing.")
    return HTMLResponse(file.read_text(encoding="utf-8"), headers={"Cache-Control": "no-store"})


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return _render(request, "/")


@app.get("/__pages", response_class=HTMLResponse)
def page_directory(request: Request):
    pages = sorted(PAGES.values(), key=lambda p: p["path"])
    return templates.TemplateResponse(request=request, name="directory.html", context={"pages": pages, "menu": MENU, "page_count": len(PAGES)})


@app.get("/{page_path:path}", response_class=HTMLResponse)
def content_page(request: Request, page_path: str):
    return _render(request, "/" + page_path.rstrip("/"))

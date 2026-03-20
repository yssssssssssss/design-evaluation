import html
from datetime import datetime
from pathlib import Path

import markdown
from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from main import load_config
from models import SourceConfig, TaskConfig
from pipeline import Pipeline

app = FastAPI(title="Design Evaluation Web")
templates = Jinja2Templates(directory="templates")
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_URLS = "\n".join(
    [
        "https://www.nngroup.com/articles/ten-usability-heuristics/",
        "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Design_for_developers",
    ]
)
DEFAULT_KEYWORDS = "\n".join(["usability", "user experience", "design principles"])


def parse_multiline_text(value: str) -> list[str]:
    return [line.strip() for line in value.splitlines() if line.strip()]


def build_task_config(
    name: str,
    description: str,
    analyzer: str,
    keywords_text: str,
    urls_text: str,
    max_concurrent: int,
) -> TaskConfig:
    urls = parse_multiline_text(urls_text)
    if not urls:
        raise ValueError("请至少输入一个网址")

    keywords = parse_multiline_text(keywords_text)
    sources = [SourceConfig(url=url, platform="jina", keywords=keywords) for url in urls]

    task_id = f"web-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    return TaskConfig(
        task_id=task_id,
        name=name.strip() or "网页分析任务",
        description=description.strip(),
        sources=sources,
        keywords=keywords,
        analyzer=analyzer,
        output_dir="output",
        max_concurrent=max(1, min(max_concurrent, 5)),
    )


def get_report_path(filename: str) -> Path:
    if Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="非法文件名")

    path = (OUTPUT_DIR / filename).resolve()
    if OUTPUT_DIR.resolve() not in path.parents:
        raise HTTPException(status_code=400, detail="非法访问路径")
    if not path.exists() or path.suffix.lower() != ".md":
        raise HTTPException(status_code=404, detail="报告不存在")
    return path


def list_reports() -> list[dict]:
    reports = []
    for path in sorted(OUTPUT_DIR.glob("*.md"), key=lambda item: item.stat().st_mtime, reverse=True):
        reports.append(
            {
                "filename": path.name,
                "title": path.stem,
                "updated_at": datetime.fromtimestamp(path.stat().st_mtime),
                "size": path.stat().st_size,
            }
        )
    return reports


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "default_urls": DEFAULT_URLS,
            "default_keywords": DEFAULT_KEYWORDS,
            "error": None,
        },
    )


@app.post("/run", response_class=HTMLResponse)
async def run_task(
    request: Request,
    name: str = Form(...),
    description: str = Form(""),
    analyzer: str = Form("semantic"),
    keywords_text: str = Form(""),
    urls_text: str = Form(...),
    max_concurrent: int = Form(2),
):
    try:
        task = build_task_config(
            name=name,
            description=description,
            analyzer=analyzer,
            keywords_text=keywords_text,
            urls_text=urls_text,
            max_concurrent=max_concurrent,
        )
        pipeline = Pipeline(load_config())
        result = await pipeline.run(task)
        filename = Path(result.report_path).name if result.report_path else None
        return templates.TemplateResponse(
            "result.html",
            {
                "request": request,
                "task": task,
                "result": result,
                "filename": filename,
            },
        )
    except Exception as exc:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "default_urls": urls_text,
                "default_keywords": keywords_text,
                "error": str(exc),
            },
            status_code=400,
        )


@app.get("/reports", response_class=HTMLResponse)
async def reports(request: Request):
    return templates.TemplateResponse(
        "reports.html",
        {
            "request": request,
            "reports": list_reports(),
        },
    )


@app.get("/reports/{filename}", response_class=HTMLResponse)
async def report_detail(request: Request, filename: str):
    path = get_report_path(filename)
    markdown_text = path.read_text(encoding="utf-8")
    safe_markdown_text = html.escape(markdown_text)
    html_content = markdown.markdown(safe_markdown_text, extensions=["fenced_code", "tables"])
    return templates.TemplateResponse(
        "report_detail.html",
        {
            "request": request,
            "filename": filename,
            "html_content": html_content,
            "markdown_text": markdown_text,
        },
    )


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/latest")
async def latest_report():
    reports = list_reports()
    if not reports:
        raise HTTPException(status_code=404, detail="暂无报告")
    return RedirectResponse(url=f"/reports/{reports[0]['filename']}", status_code=303)

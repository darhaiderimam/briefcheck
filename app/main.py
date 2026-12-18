from __future__ import annotations

import json
import sys
from typing import Any

import yaml
from fastapi import FastAPI, Form, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import __version__
from app.evaluator import Evaluator
from app.models import (
    Brief,
    ErrorResponse,
    EvaluateRequest,
    EvaluationReport,
    HealthResponse,
)
from app.paths import STATIC_DIR, TEMPLATES_DIR, load_example, read_json_file, read_text_file

evaluator = Evaluator()
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

app = FastAPI(
    title="BriefCheck API",
    description=(
        "Deterministic campaign brief QA gate. Evaluates marketing asset copy against a "
        "structured brief and returns Pass / Fix / Block with line-level findings. "
        "No LLM — rule-based scoring only."
    ),
    version=__version__,
    contact={"name": "darhaiderimam", "url": "https://github.com/darhaiderimam/briefcheck"},
    license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
)

if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={
            "error": "validation_error",
            "message": "; ".join(
                f"{'.'.join(str(p) for p in err.get('loc', []))}: {err.get('msg')}"
                for err in exc.errors()
            ),
        },
    )


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="briefcheck",
        version=__version__,
        python=sys.version.split()[0],
    )


@app.post(
    "/api/evaluate",
    response_model=EvaluationReport,
    responses={422: {"model": ErrorResponse}},
    tags=["evaluate"],
)
def evaluate_api(payload: EvaluateRequest) -> EvaluationReport:
    brief_data: dict[str, Any] | None = None
    asset_text: str | None = payload.asset_text

    if payload.brief is not None:
        brief_data = payload.brief.model_dump()

    try:
        if payload.brief_path:
            brief_data = read_json_file(payload.brief_path)
        if payload.asset_path:
            asset_text = read_text_file(payload.asset_path)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={"error": "validation_error", "message": str(exc)},
        ) from exc

    if brief_data is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={
                "error": "validation_error",
                "message": "brief (object) or brief_path is required.",
            },
        )
    if asset_text is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={
                "error": "validation_error",
                "message": "asset_text (string) or asset_path is required.",
            },
        )

    brief = Brief.model_validate(brief_data)
    return evaluator.evaluate(brief, asset_text)


def _http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    if isinstance(exc.detail, dict) and "error" in exc.detail:
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "http_error", "message": str(exc.detail)},
    )


app.add_exception_handler(HTTPException, _http_exception_handler)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home_get(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "home.html",
        {
            "brief_json": load_example("briefs/pass-brief.json"),
            "asset_text": load_example("assets/pass-ad.txt"),
            "result": None,
            "error": None,
        },
    )


@app.post("/", response_class=HTMLResponse, include_in_schema=False)
def home_post(
    request: Request,
    brief_json: str = Form(""),
    asset_text: str = Form(""),
) -> HTMLResponse:
    result = None
    error = None

    if brief_json.strip() or asset_text.strip():
        try:
            brief_data = json.loads(brief_json)
            if not isinstance(brief_data, dict):
                raise ValueError("Brief must be a JSON object.")
            brief = Brief.model_validate(brief_data)
            result = evaluator.evaluate(brief, asset_text)
        except json.JSONDecodeError as exc:
            error = f"Invalid brief JSON: {exc.msg}"
        except ValueError as exc:
            error = str(exc)

    return templates.TemplateResponse(
        request,
        "home.html",
        {
            "brief_json": brief_json or load_example("briefs/pass-brief.json"),
            "asset_text": asset_text or load_example("assets/pass-ad.txt"),
            "result": result,
            "error": error,
        },
    )


@app.get("/openapi.yaml", include_in_schema=False)
def openapi_yaml() -> Response:
    schema = app.openapi()
    body = yaml.safe_dump(schema, sort_keys=False, allow_unicode=True)
    return PlainTextResponse(body, media_type="application/yaml")

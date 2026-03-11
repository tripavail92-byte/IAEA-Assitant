from __future__ import annotations

from importlib.resources import files

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, Response


ASSET_MEDIA_TYPES = {
    "dashboard.css": "text/css; charset=utf-8",
    "dashboard.js": "application/javascript; charset=utf-8",
}


def create_dashboard_router() -> APIRouter:
    router = APIRouter(tags=["dashboard"])

    @router.get("/dashboard/audit", response_class=HTMLResponse)
    def audit_dashboard() -> HTMLResponse:
        html = files("iaea_engineering.ui").joinpath("dashboard.html").read_text(encoding="utf-8")
        return HTMLResponse(content=html)

    @router.get("/dashboard/assets/{asset_name}")
    def dashboard_asset(asset_name: str) -> Response:
        media_type = ASSET_MEDIA_TYPES.get(asset_name)
        if media_type is None:
            raise HTTPException(status_code=404, detail="dashboard asset not found")

        content = files("iaea_engineering.ui").joinpath(asset_name).read_bytes()
        return Response(content=content, media_type=media_type)

    return router
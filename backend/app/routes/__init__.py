# AI-Based Placement Training App - Route Registration

from fastapi import FastAPI
from app.routes import aptitude, auth, gd, hr_interview, programming


def include_routes(app: FastAPI) -> None:
    app.include_router(auth.router, prefix="/api/auth", tags=["Auth & Dashboard"])
    app.include_router(aptitude.router, prefix="/api/aptitude", tags=["Aptitude"])
    app.include_router(gd.router, prefix="/api/gd", tags=["Group Discussion"])
    app.include_router(programming.router, prefix="/api/programming", tags=["Programming"])
    app.include_router(hr_interview.router, prefix="/api/hr", tags=["HR Interview"])

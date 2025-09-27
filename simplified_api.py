"""
Simplified API for Insider Trading Application.

This module provides a simplified FastAPI application that includes all API endpoints
from both the original and v1 structures.
"""
import logging
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from starlette.responses import HTMLResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("api_server.log")
    ]
)
logger = logging.getLogger("simplified_api")

# Create FastAPI app
app = FastAPI(
    title="Insider Trading Application API",
    description="API for insider trading detection and trading automation",
    version="1.0.0",
    docs_url=None,  # We'll create a custom docs endpoint
    redoc_url=None  # We'll create a custom redoc endpoint
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create API routers
api_router = APIRouter(prefix="/api")

# Original API endpoints
original_router = APIRouter()
original_router.add_api_route("/analytics", lambda: {"message": "Analytics API"}, methods=["GET"], tags=["Analytics"])
original_router.add_api_route("/auth", lambda: {"message": "Auth API"}, methods=["GET"], tags=["Authentication"])
original_router.add_api_route("/filings", lambda: {"message": "Filings API"}, methods=["GET"], tags=["Filings"])
original_router.add_api_route("/ml", lambda: {"message": "ML API"}, methods=["GET"], tags=["Machine Learning"])
original_router.add_api_route("/notifications", lambda: {"message": "Notifications API"}, methods=["GET"], tags=["Notifications"])
original_router.add_api_route("/predictions", lambda: {"message": "Predictions API"}, methods=["GET"], tags=["Predictions"])
original_router.add_api_route("/risk-management", lambda: {"message": "Risk Management API"}, methods=["GET"], tags=["Risk Management"])
original_router.add_api_route("/trades", lambda: {"message": "Trades API"}, methods=["GET"], tags=["Trades"])
original_router.add_api_route("/users", lambda: {"message": "Users API"}, methods=["GET"], tags=["Users"])

# V1 API endpoints
v1_router = APIRouter(prefix="/v1")
v1_router.add_api_route("/broker", lambda: {"message": "Broker API"}, methods=["GET"], tags=["Broker"])
v1_router.add_api_route("/broker-status", lambda: {"message": "Broker Status API"}, methods=["GET"], tags=["Broker Status"])
v1_router.add_api_route("/risk", lambda: {"message": "Risk API"}, methods=["GET"], tags=["Risk"])
v1_router.add_api_route("/signals", lambda: {"message": "Signals API"}, methods=["GET"], tags=["Signals"])
v1_router.add_api_route("/paper-trading", lambda: {"message": "Paper Trading API"}, methods=["GET"], tags=["Paper Trading"])
v1_router.add_api_route("/auth", lambda: {"message": "V1 Auth API"}, methods=["GET"], tags=["V1 Authentication"])

# Include routers
api_router.include_router(original_router)
api_router.include_router(v1_router)
app.include_router(api_router)

# Custom Swagger UI endpoint
@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title=app.title + " - Swagger UI",
        oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
        swagger_js_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js",
        swagger_css_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css",
    )

@app.get("/openapi.json", include_in_schema=False)
async def get_openapi_endpoint():
    return get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint - returns basic information about the API
    """
    return {
        "name": "Insider Trading Application API",
        "version": "1.0.0",
        "documentation": "/docs",
        "status": "online"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("simplified_api:app", host="0.0.0.0", port=8000, reload=True)

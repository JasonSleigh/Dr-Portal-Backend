from fastapi import FastAPI
from src.user.routes.user_routes import router as user_router

app = FastAPI(
	title="DRPortal Backend API", 
	description="This backend is meant for DrPortal's use only and should not be used by any other party.",
	docs_url="/api/docs",
	redoc_url="/api/redoc",
	openapi_url="/api/openapi.json",
	version="0.0.1"
) 

@app.get("/api/", include_in_schema=False)
def root():
	return {"Message": "Hello World"}

app.include_router(user_router, prefix="/api/v1")
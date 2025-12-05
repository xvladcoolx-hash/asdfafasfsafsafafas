import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from api.routes import router as api_router
import os

app = FastAPI(title="Telegram Spammer Web", description="Web Interface for Telegram Spammer", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include API router
app.include_router(api_router, prefix="/api")

@app.get("/")
async def read_root():
    return FileResponse('static/index.html')

if __name__ == "__main__":
    # Display admin password
    from config.settings import ADMIN_PASSWORD
    print("\n" + "="*50)
    print(f"ADMIN PASSWORD: {ADMIN_PASSWORD}")
    print("="*50 + "\n")

    # Run server
    # Host 0.0.0.0 allows access from local network (e.g. phone)
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)

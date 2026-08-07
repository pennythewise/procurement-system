from fastapi import FastAPI

# Import the validation router and include it in the application.
from app.validation import router as validation_router

app = FastAPI(title="Procurement System")
app.include_router(validation_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

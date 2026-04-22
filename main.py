from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import products, users, orders, cart
from app.database import engine
from app import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="E-commerce API",
    description="A simple e-commerce API built with FastAPI",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router, prefix="/api/v1", tags=["Users"])
app.include_router(products.router, prefix="/api/v1", tags=["Products"])
app.include_router(cart.router, prefix="/api/v1", tags=["Cart"])
app.include_router(orders.router, prefix="/api/v1", tags=["Orders"])

@app.get("/")
def read_root():
    return {
        "message": "Welcome to E-commerce API",
        "docs": "/docs",
        "version": "1.0.0"
    }
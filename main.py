from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
# import your routers
from app.auth.router import router as auth_router
from app.products.router import router as products_router
from app.cart.router import router as cart_router

app = FastAPI(title="Flipkart / Amazon Clone API")

# =======================
# CORS CONFIGURATION
# =======================
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        "http://127.0.0.1:4200",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def coop_fix(request, call_next):
    response = await call_next(request)
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin-allow-popups"
    return response

app.mount("/static", StaticFiles(directory="app/static"), name="static")
# =======================
# ROUTERS
# =======================
app.include_router(auth_router)
app.include_router(products_router)
app.include_router(cart_router)

# =======================
# ROOT TEST API
# =======================
@app.get("/")
def root():
    return {"status": "API running successfully"}

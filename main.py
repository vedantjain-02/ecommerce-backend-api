from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import engine, Base
from routers import auth, category, product, cart, products_images, order, payment, review, wishlist, coupon, dashboard
from fastapi.responses import RedirectResponse

Base.metadata.create_all(bind= engine)


app =  FastAPI(
    title= "E-Commerce Order Management System",
    description= "Production ready fastAPI backend Server",
    version= "1.0.0"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials = True,
    allow_methods=["*"],
    allow_headers = ["*"],
)

# register
app.include_router(auth.router, prefix="/api/v1")
app.include_router(category.router, prefix="/api/v1")
app.include_router(product.router, prefix="/api/v1")
app.include_router(cart.router, prefix="/api/v1")
app.include_router(products_images.router, prefix="/api/v1")
app.include_router(order.router, prefix="/api/v1")
app.include_router(payment.router, prefix="/api/v1")
app.include_router(review.router, prefix="/api/v1")
app.include_router(wishlist.router, prefix="/api/v1")
app.include_router(coupon.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")

@app.get("/", tags=["ROOOOOOO"])
def root():
    return  RedirectResponse(url="/docs")
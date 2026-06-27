# app/routers/cart.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models.cart import Cart, CartItem
from models.product import Product
from models.user import User
from schemas.cart import CartItemAdd, CartItemUpdate, CartResponse, CartItemResponse, ProductCartSummary, Idrequest
from auth.dependencies import get_current_user

router = APIRouter(prefix="/cart", tags=["Shopping Cart"])

def get_or_create_cart(user_id: int, db: Session) -> Cart:
    """Helper utility to ensure every active user session possesses a cart record."""
    cart = db.query(Cart).filter(Cart.user_id == user_id).first()
    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart

@router.post("/items", response_model=CartResponse)
def add_item_to_cart(payload: CartItemAdd, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # 1. Verify product exists and check stock limits
    product = db.query(Product).filter(Product.product_id == payload.product_id, Product.status == "Active").first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found or currently unavailable")
    if product.stock < payload.quantity:
        raise HTTPException(status_code=400, detail=f"Insufficient stock. Only {product.stock} units left.")

    # 2. Grab user cart context
    user_cart = get_or_create_cart(current_user.id, db)

    # 3. Check if product already exists in the cart
    existing_item = db.query(CartItem).filter(
        CartItem.cart_id == user_cart.cart_id, 
        CartItem.product_id == payload.product_id
    ).first()

    if existing_item:
        new_quantity = existing_item.quantity + payload.quantity
        if product.stock < new_quantity:
            raise HTTPException(status_code=400, detail=f"Cannot add more. Combined cart quantity exceeds stock.")
        existing_item.quantity = new_quantity
    else:
        new_item = CartItem(cart_id=user_cart.cart_id, product_id=payload.product_id, quantity=payload.quantity)
        db.add(new_item)

    db.commit()
    return get_user_cart(db, current_user)

@router.get("", response_model=CartResponse)
def get_user_cart(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user_cart = get_or_create_cart(current_user.id, db)
    
    # Calculate totals dynamically to construct the CartResponse format
    formatted_items = []
    total_price = 0
    
    for item in user_cart.items:
        subtotal = item.product.price * item.quantity
        total_price += subtotal

        formatted_items.append(
            CartItemResponse(
                item_id=item.item_id,
                product=ProductCartSummary(
                    product_id=item.product.product_id,
                    product_name=item.product.product_name,
                    price=item.product.price,
                    brand=item.product.brand
                ),
                quantity=item.quantity,
                subtotal=subtotal
            )
        )
        
    return CartResponse(cart_id=user_cart.cart_id, items=formatted_items,  grand_total=total_price)


@router.delete("/clear", status_code=status.HTTP_200_OK)
def clear_cart(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Remove all items from the current user's cart."""
    user_cart = get_or_create_cart(current_user.id, db)
    
    # query of deleting all the items from the cart
    db.query(CartItem).filter(CartItem.cart_id == user_cart.cart_id).delete(synchronize_session=False)
    db.commit()
    
    
    return {"message": "Cart cleared successfully"}


@router.put("/update", response_model=CartResponse)
def update_cart_item_quantity(request: Idrequest, payload: CartItemUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user_cart = get_or_create_cart(current_user.id, db)
    cart_item = db.query(CartItem).filter(CartItem.item_id == request.cart_id, CartItem.cart_id == user_cart.cart_id).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="Item not found in your cart")

    # Verify stock limits for the new quantity
    if cart_item.product.stock < payload.quantity:
        raise HTTPException(status_code=400, detail=f"Requested quantity exceeds available stock ({cart_item.product.stock})")

    cart_item.quantity = payload.quantity
    db.commit()
    return get_user_cart(db, current_user)

@router.delete("/delete", status_code=status.HTTP_200_OK)
def remove_item_from_cart(request: Idrequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user_cart = get_or_create_cart(current_user.id, db)
    cart_item = db.query(CartItem).filter(CartItem.item_id == request.cart_id, CartItem.cart_id == user_cart.cart_id).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="Item not found in your cart")
        
    db.delete(cart_item)
    db.commit()
    return {"message": "Item removed from cart"}
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import models, schemas
from app.database import get_db

router = APIRouter()

@router.post("/users/{user_id}/cart", response_model=schemas.CartItem, status_code=status.HTTP_201_CREATED)
def add_to_cart(
    user_id: int,
    cart_item: schemas.CartItemCreate,
    db: Session = Depends(get_db)
):
    """Add a product to user's cart"""
    # Check if user exists
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if product exists
    product = db.query(models.Product).filter(models.Product.id == cart_item.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if product has enough stock
    if product.stock < cart_item.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    # Check if item already in cart
    existing_item = db.query(models.CartItem).filter(
        models.CartItem.user_id == user_id,
        models.CartItem.product_id == cart_item.product_id
    ).first()
    
    if existing_item:
        # Update quantity
        new_quantity = existing_item.quantity + cart_item.quantity
        existing_item.quantity += cart_item.quantity
        db.add(existing_item)
        db.commit()
        db.refresh(existing_item)
        return existing_item
        
    #Item not in cart yet- create it
    new_item = models.CartItem(
    user_id=user_id,
    product_id=cart_item.product_id,
    quantity=cart_item.quantity
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item
      
    # Add new item to cart
    cart_item = models.CartItem(
        user_id=user_id,
        product_id=cart_item.product_id,
        quantity=cart_item.quantity
    )
    db.add(cart_item)
    db.commit()
    db.refresh(cart_item)
    return cart_item


@router.get("/users/{user_id}/cart", response_model=List[schemas.CartItem])
def get_cart(user_id: int, db: Session = Depends(get_db)):
    """Get user's cart items"""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    cart_items = db.query(models.CartItem).filter(models.CartItem.user_id == user_id).all()
    return cart_items


@router.put("/users/{user_id}/cart/{cart_item_id}", response_model=schemas.CartItem)
def update_cart_item(
    user_id: int,
    cart_item_id: int,
    quantity: int,
    db: Session = Depends(get_db)
):
    """Update cart item quantity"""
    cart_item = db.query(models.CartItem).filter(
        models.CartItem.id == cart_item_id,
        models.CartItem.user_id == user_id
    ).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    # Check stock
    if cart_item.product.stock < quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    cart_item.quantity = quantity
    db.commit()
    db.refresh(cart_item)
    return cart_item



@router.delete("/users/{user_id}/cart/{cart_item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_cart(user_id: int, cart_item_id: int, db: Session = Depends(get_db)):
    """Remove item from cart"""
    cart_item = db.query(models.CartItem).filter(
        models.CartItem.id == cart_item_id,
        models.CartItem.user_id == user_id
    ).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    db.delete(cart_item)
    db.commit()
    return {"message": "Cart item deleted"}



@router.delete("/users/{user_id}/cart", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart(user_id: int, db: Session = Depends(get_db)):
    """Clear all items from user's cart"""
    db.query(models.CartItem).filter(models.CartItem.user_id == user_id).delete()
    db.commit()
    return {"message": "Cart cleared successfully"}
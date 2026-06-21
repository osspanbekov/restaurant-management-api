from fastapi import FastAPI, Depends, HTTPException 
from pydantic import BaseModel 
from sqlalchemy.orm import Session 

import app.models as models 
from app.database import engine, SessionLocal 

from typing import List, Optional 

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Restaurant Management API",
    description="REST API for managing restaurants, menus, and related entities",
    version="1.0.0"
)
    
class RestaurantCreate(BaseModel):
    name: str 
    address: str 

class PizzaCreate(BaseModel):
    name: str
    cheese_type: str
    dough_type: str
    secret_ingredient: str 
    restaurant_id: int 
    ingredient_ids: list[int]

class RestaurantResponse(BaseModel):
    id: int
    name: str
    address: str

    model_config = {"from_attributes": True}

class PizzaResponse(BaseModel):
    id: int
    name: str
    cheese_type: str
    dough_type: str
    secret_ingredient: str
    restaurant_id: int

    model_config = {"from_attributes": True}

class ChefCreate(BaseModel):
    name: str
    restaurant_id: int 

class ChefResponse(BaseModel):
    id: int 
    name: str
    restaurant_id: int 

    model_config = {"from_attributes": True}

class IngredientCreate(BaseModel):
    name: str

class IngredientResponse(BaseModel):
    id: int 
    name: str

    model_config = {"from_attributes": True}

class IngredientInMenu(BaseModel):
    id: int
    name: str 

    model_config = {"from_attributes": True}

class PizzaInMenu(BaseModel):
    id: int 
    name: str 
    cheese_type: str
    dough_type: str
    secret_ingredient: str 
    ingredients: list[IngredientInMenu]

    model_config = {"from_attributes": True}

class RestaurantMenuResponse(BaseModel):
    id: int 
    name: str
    address: str 
    pizzas: list[PizzaInMenu]

    model_config = {"from_attributes": True}

class ReviewCreate(BaseModel):
    rating: int 
    text: str 
    restaurant_id: int 

class ReviewResponse(BaseModel):
    id: int 
    rating: int 
    text: str 
    restaurant_id: int 

    model_config = {"from_attributes": True}

class ReviewWithRestaurantResponse(BaseModel):
    id: int 
    rating: int 
    text: str 
    restaurant_name: str 

class PizzaUpdate(BaseModel):
    name: Optional[str] = None 
    cheese_type: Optional[str] = None 
    dough_type: Optional[str] = None 
    secret_ingredient: Optional[str] = None 
    restaurant_id: Optional[int] = None 
    ingredient_ids: Optional[list[int]] = None 

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally: 
        db.close()

@app.post("/restaurants", response_model=RestaurantResponse, status_code=201)
def create_restaurant(restaurant: RestaurantCreate, db: Session = Depends(get_db)):
    new_restaurant = models.Restaurant(
        name=restaurant.name,
        address=restaurant.address
    ) 
    db.add(new_restaurant)
    db.commit()
    db.refresh(new_restaurant)
    return new_restaurant

@app.get("/restaurants", response_model=List[RestaurantResponse])
def get_restaurants(db: Session = Depends(get_db)):
    restaurants = db.query(models.Restaurant).all()
    return restaurants

@app.post("/pizzas", response_model=PizzaResponse, status_code=201)
def create_pizza(pizza: PizzaCreate, db: Session = Depends(get_db)):
    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == pizza.restaurant_id
        ).first()
    
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    ingredients = db.query(models.Ingredient).filter(models.Ingredient.id.in_(pizza.ingredient_ids)).all()

    if len(ingredients) != len(pizza.ingredient_ids):
        raise HTTPException(status_code=404, detail="One or more ingredients not found")

    new_pizza = models.Pizza(
        name=pizza.name,
        cheese_type=pizza.cheese_type,
        dough_type=pizza.dough_type,
        secret_ingredient=pizza.secret_ingredient,
        restaurant_id=pizza.restaurant_id
    )

    new_pizza.ingredients = ingredients

    db.add(new_pizza)
    db.commit()
    db.refresh(new_pizza)
    return new_pizza 

@app.get("/restaurants/{id}/menu", response_model=RestaurantMenuResponse)
def get_restaurant_menu(id: int, db: Session = Depends(get_db)):
    restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == id).first()

    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    return restaurant 

@app.post("/chefs", response_model=ChefResponse, status_code=201)
def create_chef(chef: ChefCreate, db: Session = Depends(get_db)):
    restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == chef.restaurant_id).first()

    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    existing_chef = db.query(models.Chef).filter(models.Chef.restaurant_id == chef.restaurant_id).first()

    if existing_chef:
        raise HTTPException(status_code=404, detail="This restaurant already has a chef")
    
    new_chef = models.Chef(
        name=chef.name,
        restaurant_id=chef.restaurant_id
    )
    db.add(new_chef)
    db.commit()
    db.refresh(new_chef)

    return new_chef 

@app.get("/chefs", response_model=List[ChefResponse])
def get_chefs(db: Session = Depends(get_db)):
    chefs = db.query(models.Chef).all()
    return chefs 

@app.post("/ingredients", response_model=IngredientResponse, status_code=201)
def create_ingredient(ingredient: IngredientCreate, db: Session = Depends(get_db)):
    new_ingredient = models.Ingredient(
        name=ingredient.name
    )
    db.add(new_ingredient)
    db.commit()
    db.refresh(new_ingredient)
    return new_ingredient

@app.get("/ingredients", response_model=List[IngredientResponse])
def get_ingredients(db: Session = Depends(get_db)):
    ingredients = db.query(models.Ingredient).all()
    return ingredients 

@app.post("/reviews", response_model=ReviewResponse, status_code=201)
def create_review(review: ReviewCreate, db: Session = Depends(get_db)):
    restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == review.restaurant_id).first()

    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    if review.rating < 1 or review.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    new_review = models.Review(
        rating=review.rating,
        text=review.text,
        restaurant_id=review.restaurant_id
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    return new_review

@app.get("/reviews", response_model=list[ReviewWithRestaurantResponse])
def get_reviews(db: Session = Depends(get_db)):
    reviews = db.query(models.Review).all()

    result = []

    for review in reviews:
        result.append({
            "id": review.id,
            "rating": review.rating, 
            "text": review.text,
            "restaurant_name": review.restaurant.name 
        })

    return result 

@app.put("/pizzas/{pizza_id}", response_model=PizzaResponse)
def update_pizza(pizza_id: int, updated_pizza: PizzaCreate, db: Session = Depends(get_db)):
    pizza = db.query(models.Pizza).filter(models.Pizza.id == pizza_id).first()

    if not pizza:
        raise HTTPException(status_code=404, detail="Pizza not found")

    restaurant = db.query(models.Restaurant).filter(
        models.Restaurant.id == updated_pizza.restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    ingredients = db.query(models.Ingredient).filter(
        models.Ingredient.id.in_(updated_pizza.ingredient_ids)
    ).all()

    if len(ingredients) != len(updated_pizza.ingredient_ids):
        raise HTTPException(status_code=404, detail="One or more ingredients not found")

    pizza.name = updated_pizza.name
    pizza.cheese_type = updated_pizza.cheese_type
    pizza.dough_type = updated_pizza.dough_type
    pizza.secret_ingredient = updated_pizza.secret_ingredient
    pizza.restaurant_id = updated_pizza.restaurant_id
    pizza.ingredients = ingredients

    db.commit()
    db.refresh(pizza)

    return pizza

@app.patch("/pizzas/{pizza_id}", response_model=PizzaResponse)
def patch_pizza(pizza_id: int, updated_pizza: PizzaUpdate, db: Session = Depends(get_db)):
    pizza = db.query(models.Pizza).filter(models.Pizza.id == pizza_id).first()

    if not pizza:
        raise HTTPException(status_code=404, detail="Pizza not found")

    if updated_pizza.restaurant_id is not None:
        restaurant = db.query(models.Restaurant).filter(
            models.Restaurant.id == updated_pizza.restaurant_id
        ).first()

        if not restaurant:
            raise HTTPException(status_code=404, detail="Restaurant not found")

        pizza.restaurant_id = updated_pizza.restaurant_id

    if updated_pizza.ingredient_ids is not None:
        ingredients = db.query(models.Ingredient).filter(
            models.Ingredient.id.in_(updated_pizza.ingredient_ids)
        ).all()

        if len(ingredients) != len(updated_pizza.ingredient_ids):
            raise HTTPException(status_code=404, detail="One or more ingredients not found")

        pizza.ingredients = ingredients

    if updated_pizza.name is not None:
        pizza.name = updated_pizza.name

    if updated_pizza.cheese_type is not None:
        pizza.cheese_type = updated_pizza.cheese_type

    if updated_pizza.dough_type is not None:
        pizza.dough_type = updated_pizza.dough_type

    if updated_pizza.secret_ingredient is not None:
        pizza.secret_ingredient = updated_pizza.secret_ingredient

    db.commit()
    db.refresh(pizza)

    return pizza

@app.delete("/pizzas/{pizza_id}")
def delete_pizza(pizza_id: int, db: Session = Depends(get_db)):
    pizza = db.query(models.Pizza).filter(models.Pizza.id == pizza_id).first()

    if not pizza:
        raise HTTPException(status_code=404, detail="Pizza not found")

    db.delete(pizza)
    db.commit()

    return {"message": "Pizza deleted", "pizza_id": pizza_id}

@app.get("/pizzas", response_model=list[PizzaResponse])
def get_pizzas(db: Session = Depends(get_db)):
    pizzas = db.query(models.Pizza).all()
    return pizzas




    
        

    




    
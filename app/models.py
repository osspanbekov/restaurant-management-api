from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Table
from app.database import Base 
from sqlalchemy.orm import relationship 

pizza_ingredients = Table(
    "pizza_ingredients",
    Base.metadata,
    Column("pizza_id", Integer, ForeignKey("pizzas.id"), primary_key=True),
    Column("ingredient_id", Integer, ForeignKey("ingredients.id"), primary_key=True)
)

class Restaurant(Base):
    __tablename__ = "restaurants"
     
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    address = Column(String, index=True)

    pizzas = relationship("Pizza", back_populates="restaurant")
    chef = relationship("Chef", back_populates="restaurant", uselist=False)
    reviews = relationship("Review", back_populates="restaurant")

class Pizza(Base):
    __tablename__ = "pizzas"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    cheese_type = Column(String, index=True)
    dough_type = Column(String, index=True)
    secret_ingredient = Column(String, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))

    restaurant = relationship("Restaurant", back_populates="pizzas")
    ingredients = relationship(
        "Ingredient",
        secondary=pizza_ingredients,
        back_populates="pizzas"
    )

class Chef(Base):
    __tablename__ = "chefs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), unique=True)

    restaurant = relationship("Restaurant", back_populates="chef")

class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, unique=True)

    pizzas = relationship(
        "Pizza",
        secondary=pizza_ingredients,
        back_populates="ingredients"
    )

class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    rating = Column(Integer)
    text = Column(String)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))

    restaurant = relationship("Restaurant", back_populates="reviews") 










    

    

    

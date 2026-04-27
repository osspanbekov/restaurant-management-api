# Restaurant Management API

Backend REST API built with FastAPI for managing restaurants, menus, pizzas, chefs, ingredients, and reviews.

## Features

- Full CRUD operations for:
  - Restaurants
  - Pizzas
  - Chefs
  - Ingredients
  - Reviews
- Relational database modeling:
  - One-to-many relationships
  - Many-to-many relationships
  - One-to-one relationships
- Data validation using Pydantic
- RESTful API design
- Interactive API documentation (Swagger UI)

## Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic

## Installation

```bash
git clone https://github.com/osspanbekov/restaurant-management-api.git 
cd restaurant-management-api

python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows

pip install -r requirements.txt
```

## Run 
```bash
uvicorn app.main:app --reload
```

## API Documentation 
Swagger UI available at:
http://127.0.0.1:8000/docs

## Project Structure 
```text
app/
├── main.py
├── database.py
└── models.py

requirements.txt
.gitignore
README.md
```

## Example Endpoints

### Restaurants
- `GET /restaurants` – Get all restaurants  
- `POST /restaurants` – Create a new restaurant  

### Pizzas
- `GET /pizzas` – Get all pizzas  
- `POST /pizzas` – Create a new pizza  
- `PUT /pizzas/{pizza_id}` – Update pizza  
- `PATCH /pizzas/{pizza_id}` – Partially update pizza  
- `DELETE /pizzas/{pizza_id}` – Delete pizza  

### Chefs
- `GET /chefs` – Get all chefs  
- `POST /chefs` – Create a new chef  

### Ingredients
- `GET /ingredients` – Get all ingredients  

### Reviews
- `GET /reviews` – Get all reviews with restaurant names  
- `POST /reviews` – Create a new review  

---

### Additional Endpoints

- `GET /restaurants/{id}/menu` – Get full restaurant menu (pizzas with ingredients)

## What I learned 
- Designing REST APIs using FastAPI
- Implementing CRUD operations for multiple entities
- Working with relational databases using SQLAlchemy ORM
- Modeling relationships (one-to-many, many-to-many, one-to-one)
- Data validation with Pydantic
- Structuring backend applications

## Notes 
This project was built as a backend API practice project based on a technical assignment. It demonstrates core backend development skills with FastAPI, SQLAlchemy, SQLite, and relational database modeling. 



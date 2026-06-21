"""
Automated tests for Restaurant Management API
Stack: FastAPI · SQLAlchemy · SQLite · Pydantic
Run: pytest tests/test_api.py -v
"""
 
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
 
from app.main import app, get_db
from app.database import Base
 
# ── Test database (separate SQLite file, never touches your real DB) ──────────
TEST_DATABASE_URL = "sqlite:///./test_db_pytest.db"
 
engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
 
 
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
 
 
app.dependency_overrides[get_db] = override_get_db
 
 
@pytest.fixture(autouse=True)
def reset_db():
    """Drop and recreate all tables before every test — clean slate."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
 
 
client = TestClient(app)
 
 
# ── Helpers ───────────────────────────────────────────────────────────────────
 
def create_restaurant(name="Test Restaurant", address="Almaty, Abay 10"):
    res = client.post("/restaurants", json={"name": name, "address": address})
    assert res.status_code == 201, f"Setup failed: {res.json()}"
    return res.json()
 
 
def create_ingredient(name="Mozzarella"):
    res = client.post("/ingredients", json={"name": name})
    assert res.status_code == 201, f"Setup failed: {res.json()}"
    return res.json()
 
 
def create_pizza(restaurant_id, ingredient_ids, name="Margherita"):
    res = client.post("/pizzas", json={
        "name": name,
        "cheese_type": "Mozzarella",
        "dough_type": "Thin",
        "secret_ingredient": "Love",
        "restaurant_id": restaurant_id,
        "ingredient_ids": ingredient_ids
    })
    assert res.status_code == 201, f"Setup failed: {res.json()}"
    return res.json()
 
 
# ═════════════════════════════════════════════════════════════════════════════
# RESTAURANTS
# ═════════════════════════════════════════════════════════════════════════════
 
class TestRestaurants:
 
    # TC-001
    def test_get_restaurants_returns_200(self):
        create_restaurant()
        res = client.get("/restaurants")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert "id" in data[0]
        assert "name" in data[0]
        assert "address" in data[0]
 
    # TC-001 edge
    def test_get_restaurants_empty_list(self):
        res = client.get("/restaurants")
        assert res.status_code == 200
        assert res.json() == []
 
    # TC-002
    def test_create_restaurant_valid_data(self):
        res = client.post("/restaurants", json={
            "name": "Pizza Loft",
            "address": "Almaty, Abay 10"
        })
        assert res.status_code == 201
        data = res.json()
        assert data["name"] == "Pizza Loft"
        assert data["address"] == "Almaty, Abay 10"
        assert "id" in data
 
    # TC-002 — verify it appears in GET list
    def test_created_restaurant_appears_in_list(self):
        create_restaurant(name="Unique Name")
        res = client.get("/restaurants")
        names = [r["name"] for r in res.json()]
        assert "Unique Name" in names
 
    # TC-003
    def test_create_restaurant_missing_name_returns_422(self):
        res = client.post("/restaurants", json={"address": "Almaty"})
        assert res.status_code == 422
 
    # TC-025
    def test_create_restaurant_empty_body_returns_422(self):
        res = client.post("/restaurants", json={})
        assert res.status_code == 422
 
 
# ═════════════════════════════════════════════════════════════════════════════
# PIZZAS
# ═════════════════════════════════════════════════════════════════════════════
 
class TestPizzas:
 
    # TC-004
    def test_get_pizzas_returns_200(self):
        res = client.get("/pizzas")
        assert res.status_code == 200
        assert isinstance(res.json(), list)
 
    # TC-005
    def test_create_pizza_valid_data(self):
        restaurant = create_restaurant()
        ingredient = create_ingredient()
        res = client.post("/pizzas", json={
            "name": "Margherita",
            "cheese_type": "Mozzarella",
            "dough_type": "Thin",
            "secret_ingredient": "Love",
            "restaurant_id": restaurant["id"],
            "ingredient_ids": [ingredient["id"]]
        })
        assert res.status_code == 201
        data = res.json()
        assert data["name"] == "Margherita"
        assert data["restaurant_id"] == restaurant["id"]
 
    # TC-024
    def test_create_pizza_nonexistent_restaurant_returns_404(self):
        ingredient = create_ingredient()
        res = client.post("/pizzas", json={
            "name": "Margherita",
            "cheese_type": "Mozzarella",
            "dough_type": "Thin",
            "secret_ingredient": "Love",
            "restaurant_id": 99999,
            "ingredient_ids": [ingredient["id"]]
        })
        assert res.status_code == 404
        assert "Restaurant not found" in res.json()["detail"]
 
    def test_create_pizza_nonexistent_ingredient_returns_404(self):
        restaurant = create_restaurant()
        res = client.post("/pizzas", json={
            "name": "Margherita",
            "cheese_type": "Mozzarella",
            "dough_type": "Thin",
            "secret_ingredient": "Love",
            "restaurant_id": restaurant["id"],
            "ingredient_ids": [99999]
        })
        assert res.status_code == 404
        assert "ingredient" in res.json()["detail"].lower()
 
    # TC-006
    def test_put_pizza_full_update(self):
        restaurant = create_restaurant()
        ingredient = create_ingredient()
        pizza = create_pizza(restaurant["id"], [ingredient["id"]])
 
        res = client.put(f"/pizzas/{pizza['id']}", json={
            "name": "Updated Pizza",
            "cheese_type": "Cheddar",
            "dough_type": "Thick",
            "secret_ingredient": "Garlic",
            "restaurant_id": restaurant["id"],
            "ingredient_ids": [ingredient["id"]]
        })
        assert res.status_code == 200
        assert res.json()["name"] == "Updated Pizza"
        assert res.json()["cheese_type"] == "Cheddar"
 
    # TC-008 — PUT requires all fields
    def test_put_pizza_missing_fields_returns_422(self):
        restaurant = create_restaurant()
        ingredient = create_ingredient()
        pizza = create_pizza(restaurant["id"], [ingredient["id"]])
 
        res = client.put(f"/pizzas/{pizza['id']}", json={"name": "Only Name"})
        assert res.status_code == 422
 
    # TC-007
    def test_patch_pizza_partial_update(self):
        restaurant = create_restaurant()
        ingredient = create_ingredient()
        pizza = create_pizza(restaurant["id"], [ingredient["id"]], name="Original")
 
        res = client.patch(f"/pizzas/{pizza['id']}", json={"name": "Patched Name"})
        assert res.status_code == 200
        data = res.json()
        assert data["name"] == "Patched Name"
        # Other fields must remain unchanged
        assert data["cheese_type"] == pizza["cheese_type"]
        assert data["dough_type"] == pizza["dough_type"]
 
    # TC-009
    def test_delete_pizza(self):
        restaurant = create_restaurant()
        ingredient = create_ingredient()
        pizza = create_pizza(restaurant["id"], [ingredient["id"]])
 
        res = client.delete(f"/pizzas/{pizza['id']}")
        assert res.status_code == 200
 
        pizzas = client.get("/pizzas").json()
        ids = [p["id"] for p in pizzas]
        assert pizza["id"] not in ids
 
    # TC-027
    def test_delete_nonexistent_pizza_returns_404(self):
        res = client.delete("/pizzas/99999")
        assert res.status_code == 404
 
    # TC-010
    def test_delete_pizza_does_not_delete_restaurant(self):
        restaurant = create_restaurant()
        ingredient = create_ingredient()
        pizza = create_pizza(restaurant["id"], [ingredient["id"]])
 
        client.delete(f"/pizzas/{pizza['id']}")
 
        restaurants = client.get("/restaurants").json()
        ids = [r["id"] for r in restaurants]
        assert restaurant["id"] in ids
 
 
# ═════════════════════════════════════════════════════════════════════════════
# CHEFS
# ═════════════════════════════════════════════════════════════════════════════
 
class TestChefs:
 
    # TC-013
    def test_get_chefs_returns_200(self):
        res = client.get("/chefs")
        assert res.status_code == 200
        assert isinstance(res.json(), list)
 
    # TC-011
    def test_create_chef_valid_data(self):
        restaurant = create_restaurant()
        res = client.post("/chefs", json={
            "name": "Ivan Petrov",
            "restaurant_id": restaurant["id"]
        })
        assert res.status_code == 201
        data = res.json()
        assert data["name"] == "Ivan Petrov"
        assert data["restaurant_id"] == restaurant["id"]
 
    def test_create_chef_nonexistent_restaurant_returns_404(self):
        res = client.post("/chefs", json={
            "name": "Ivan Petrov",
            "restaurant_id": 99999
        })
        assert res.status_code == 404
 
    # TC-012 — one-to-one: second chef must be rejected
    def test_create_second_chef_same_restaurant_returns_error(self):
        restaurant = create_restaurant()
        client.post("/chefs", json={"name": "Chef One", "restaurant_id": restaurant["id"]})
 
        res = client.post("/chefs", json={
            "name": "Chef Two",
            "restaurant_id": restaurant["id"]
        })
        # Must NOT be 201 — one-to-one constraint
        assert res.status_code != 201, (
            "BUG: API allowed two chefs for the same restaurant. "
            "Check create_chef logic — condition is inverted (if not existing_chef)."
        )
 
 
# ═════════════════════════════════════════════════════════════════════════════
# INGREDIENTS
# ═════════════════════════════════════════════════════════════════════════════
 
class TestIngredients:
 
    def test_create_ingredient(self):
        res = client.post("/ingredients", json={"name": "Mozzarella"})
        assert res.status_code == 201
        assert res.json()["name"] == "Mozzarella"
 
    # TC-015
    def test_get_ingredients_returns_list(self):
        create_ingredient("Mozzarella")
        create_ingredient("Basil")
        res = client.get("/ingredients")
        assert res.status_code == 200
        # BUG CHECK: response_model=IngredientResponse (not List) in main.py
        # This test will FAIL until you fix it to List[IngredientResponse]
        assert isinstance(res.json(), list), (
            "BUG: GET /ingredients returns a single object instead of a list. "
            "Fix: response_model=List[IngredientResponse]"
        )
 
    # TC-016 — many-to-many: one ingredient linked to two pizzas
    def test_ingredient_shared_across_pizzas(self):
        restaurant = create_restaurant()
        ingredient = create_ingredient("Shared Ingredient")
 
        pizza1 = create_pizza(restaurant["id"], [ingredient["id"]], name="Pizza A")
        pizza2 = create_pizza(restaurant["id"], [ingredient["id"]], name="Pizza B")
 
        menu = client.get(f"/restaurants/{restaurant['id']}/menu").json()
        pizza_names = [p["name"] for p in menu["pizzas"]]
        assert "Pizza A" in pizza_names
        assert "Pizza B" in pizza_names
 
        for pizza in menu["pizzas"]:
            ingredient_names = [i["name"] for i in pizza["ingredients"]]
            assert "Shared Ingredient" in ingredient_names
 
 
# ═════════════════════════════════════════════════════════════════════════════
# REVIEWS
# ═════════════════════════════════════════════════════════════════════════════
 
class TestReviews:
 
    # TC-017
    def test_create_review_valid_data(self):
        restaurant = create_restaurant()
        res = client.post("/reviews", json={
            "rating": 5,
            "text": "Great pizza!",
            "restaurant_id": restaurant["id"]
        })
        assert res.status_code == 201
        data = res.json()
        assert data["rating"] == 5
        assert data["text"] == "Great pizza!"
        assert data["restaurant_id"] == restaurant["id"]
 
    # TC-018 — GET /reviews must include restaurant_name (JOIN)
    def test_get_reviews_contains_restaurant_name(self):
        restaurant = create_restaurant(name="Named Restaurant")
        client.post("/reviews", json={
            "rating": 4,
            "text": "Good place",
            "restaurant_id": restaurant["id"]
        })
        res = client.get("/reviews")
        assert res.status_code == 200
        data = res.json()
        assert len(data) > 0
        assert "restaurant_name" in data[0]
        assert data[0]["restaurant_name"] == "Named Restaurant"
 
    # TC-019
    def test_create_review_rating_above_5_returns_400(self):
        restaurant = create_restaurant()
        res = client.post("/reviews", json={
            "rating": 6,
            "text": "Too good",
            "restaurant_id": restaurant["id"]
        })
        assert res.status_code == 400
        assert "Rating" in res.json()["detail"]
 
    # TC-020
    def test_create_review_rating_below_1_returns_400(self):
        restaurant = create_restaurant()
        res = client.post("/reviews", json={
            "rating": 0,
            "text": "Terrible",
            "restaurant_id": restaurant["id"]
        })
        assert res.status_code == 400
 
    # TC-026
    def test_create_review_wrong_type_for_rating_returns_422(self):
        restaurant = create_restaurant()
        res = client.post("/reviews", json={
            "rating": "excellent",
            "text": "Nice",
            "restaurant_id": restaurant["id"]
        })
        assert res.status_code == 422
 
    # TC-023
    def test_create_review_nonexistent_restaurant_returns_404(self):
        res = client.post("/reviews", json={
            "rating": 5,
            "text": "Great!",
            "restaurant_id": 99999
        })
        assert res.status_code == 404
 
    # TC-025
    def test_create_review_empty_body_returns_422(self):
        res = client.post("/reviews", json={})
        assert res.status_code == 422
 
 
# ═════════════════════════════════════════════════════════════════════════════
# MENU (special endpoint)
# ═════════════════════════════════════════════════════════════════════════════
 
class TestMenu:
 
    # TC-021
    def test_get_menu_returns_pizzas_with_ingredients(self):
        restaurant = create_restaurant()
        ingredient = create_ingredient()
        create_pizza(restaurant["id"], [ingredient["id"]], name="Test Pizza")
 
        res = client.get(f"/restaurants/{restaurant['id']}/menu")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == restaurant["id"]
        assert "pizzas" in data
        assert len(data["pizzas"]) == 1
        assert data["pizzas"][0]["name"] == "Test Pizza"
        assert len(data["pizzas"][0]["ingredients"]) == 1
 
    # TC-022
    def test_get_menu_nonexistent_restaurant_returns_404(self):
        res = client.get("/restaurants/99999/menu")
        assert res.status_code == 404
 
    def test_menu_only_contains_own_pizzas(self):
        r1 = create_restaurant(name="Restaurant 1")
        r2 = create_restaurant(name="Restaurant 2")
        ingredient = create_ingredient()
 
        create_pizza(r1["id"], [ingredient["id"]], name="R1 Pizza")
        create_pizza(r2["id"], [ingredient["id"]], name="R2 Pizza")
 
        menu = client.get(f"/restaurants/{r1['id']}/menu").json()
        pizza_names = [p["name"] for p in menu["pizzas"]]
        assert "R1 Pizza" in pizza_names
        assert "R2 Pizza" not in pizza_names
 
 
# ═════════════════════════════════════════════════════════════════════════════
# SMOKE — runs the most critical paths end-to-end
# ═════════════════════════════════════════════════════════════════════════════
 
class TestSmoke:
 
    def test_smoke_full_flow(self):
        """
        Full smoke: create restaurant → ingredient → pizza → chef → review → menu
        Covers TC-001 through TC-021 at a high level.
        """
        # 1. Create restaurant
        r = client.post("/restaurants", json={"name": "Smoke Restaurant", "address": "Almaty"})
        assert r.status_code == 201
        restaurant_id = r.json()["id"]
 
        # 2. Create ingredient
        i = client.post("/ingredients", json={"name": "Smoke Ingredient"})
        assert i.status_code == 201
        ingredient_id = i.json()["id"]
 
        # 3. Create pizza
        p = client.post("/pizzas", json={
            "name": "Smoke Pizza",
            "cheese_type": "Mozzarella",
            "dough_type": "Thin",
            "secret_ingredient": "Smoke",
            "restaurant_id": restaurant_id,
            "ingredient_ids": [ingredient_id]
        })
        assert p.status_code == 201
        pizza_id = p.json()["id"]
 
        # 4. Create chef
        c = client.post("/chefs", json={"name": "Smoke Chef", "restaurant_id": restaurant_id})
        assert c.status_code == 201
 
        # 5. Create review
        rv = client.post("/reviews", json={
            "rating": 5,
            "text": "Smoke test review",
            "restaurant_id": restaurant_id
        })
        assert rv.status_code == 201
 
        # 6. Get menu
        menu = client.get(f"/restaurants/{restaurant_id}/menu")
        assert menu.status_code == 200
        assert len(menu.json()["pizzas"]) == 1
 
        # 7. Patch pizza
        patch = client.patch(f"/pizzas/{pizza_id}", json={"name": "Patched Smoke Pizza"})
        assert patch.status_code == 200
        assert patch.json()["name"] == "Patched Smoke Pizza"
 
        # 8. Delete pizza
        delete = client.delete(f"/pizzas/{pizza_id}")
        assert delete.status_code == 200
 
        # 9. GET lists
        assert client.get("/restaurants").status_code == 200
        assert client.get("/pizzas").status_code == 200
        assert client.get("/chefs").status_code == 200
        assert client.get("/reviews").status_code == 200
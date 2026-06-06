# Test Cases — Restaurant Management API

---

## Table of Contents

| Section | Test Cases |
|---|---|
| Restaurants | TC-001 – TC-003 |
| Pizzas | TC-004 – TC-010 |
| Chefs (one-to-one) | TC-011 – TC-014 |
| Ingredients | TC-015 – TC-016 |
| Reviews | TC-017 – TC-020 |
| Special endpoint | TC-021 |
| Negative / edge cases | TC-022 – TC-027 |
| Smoke checklist | — |

---

## Restaurants

### TC-001 — Get list of restaurants

| Field | Value |
|---|---|
| **ID** | TC-001 |
| **Type** | Positive, functional |
| **Priority** | High |
| **Method** | `GET /restaurants` |

**Preconditions:** server is running, at least one restaurant exists in the DB

**Steps:**
1. Send `GET /restaurants`
2. Check the status code
3. Check the structure of each object in the response

**Expected result:**
- Status: `200 OK`
- Body: JSON array where each object contains `id`, `name`, `address`

---

### TC-002 — Create a restaurant with valid data

| Field | Value |
|---|---|
| **ID** | TC-002 |
| **Type** | Positive, functional |
| **Priority** | High |
| **Method** | `POST /restaurants` |

**Preconditions:** server is running, DB is accessible

**Steps:**
1. Send `POST /restaurants` with body:
   ```json
   { "name": "Pizza Loft", "address": "Almaty, Abay 10" }
   ```
2. Check the status code and response body
3. Verify via `GET /restaurants` that the restaurant appears in the list

**Expected result:**
- Status: `201 Created`
- Body contains `id`, `name: "Pizza Loft"`, `address: "Almaty, Abay 10"`
- Restaurant is present in `GET /restaurants`

---

### TC-003 — Create a restaurant without a required field

| Field | Value |
|---|---|
| **ID** | TC-003 |
| **Type** | Negative, Pydantic validation |
| **Priority** | High |
| **Method** | `POST /restaurants` |

**Steps:**
1. Send `POST /restaurants` with body missing the `name` field:
   ```json
   { "address": "Almaty, Abay 10" }
   ```

**Expected result:**
- Status: `422 Unprocessable Entity`
- Body contains a validation error message indicating the missing field
- Server does not return `500`

---

## Pizzas

### TC-004 — Get list of pizzas

| Field | Value |
|---|---|
| **ID** | TC-004 |
| **Type** | Positive, functional |
| **Priority** | High |
| **Method** | `GET /pizzas` |

**Steps:**
1. Send `GET /pizzas`

**Expected result:**
- Status: `200 OK`
- Body: JSON array of pizza objects

---

### TC-005 — Create a pizza linked to a restaurant

| Field | Value |
|---|---|
| **ID** | TC-005 |
| **Type** | Positive, functional (one-to-many) |
| **Priority** | High |
| **Method** | `POST /pizzas` |

**Preconditions:** restaurant with `id=1` exists

**Steps:**
1. Send `POST /pizzas` with valid data and `restaurant_id: 1`
2. Check the status code and response body

**Expected result:**
- Status: `201 Created`
- Body contains `id`, `restaurant_id: 1`

---

### TC-006 — Full update of a pizza (PUT)

| Field | Value |
|---|---|
| **ID** | TC-006 |
| **Type** | Positive, functional |
| **Priority** | Medium |
| **Method** | `PUT /pizzas/{pizza_id}` |

**Preconditions:** pizza with `pizza_id=1` exists

**Steps:**
1. Send `PUT /pizzas/1` with a full body (all required fields)
2. Verify via `GET /pizzas` that the data was updated

**Expected result:**
- Status: `200 OK`
- All pizza fields are updated according to the request body

---

### TC-007 — Partial update of a pizza (PATCH)

| Field | Value |
|---|---|
| **ID** | TC-007 |
| **Type** | Positive, functional |
| **Priority** | Medium |
| **Method** | `PATCH /pizzas/{pizza_id}` |

**Preconditions:** pizza with `pizza_id=1` exists

**Steps:**
1. Send `PATCH /pizzas/1` with a single field
2. Check that all other fields remain unchanged

**Expected result:**
- Status: `200 OK`
- Only the provided field is updated; all other data is untouched

---

### TC-008 — PUT vs PATCH: difference in behavior

| Field | Value |
|---|---|
| **ID** | TC-008 |
| **Type** | Comparative, functional |
| **Priority** | Medium |

**Steps:**
1. Send `PUT /pizzas/1` with only one field (omit all other required fields)
2. Send `PATCH /pizzas/1` with only one field
3. Compare the results

**Expected result:**
- `PUT` without all required fields returns `422`
- `PATCH` with one field updates only that field; the rest is preserved

---

### TC-009 — Delete a pizza

| Field | Value |
|---|---|
| **ID** | TC-009 |
| **Type** | Positive, functional |
| **Priority** | Medium |
| **Method** | `DELETE /pizzas/{pizza_id}` |

**Preconditions:** pizza with `pizza_id=1` exists

**Steps:**
1. Send `DELETE /pizzas/1`
2. Verify via `GET /pizzas` that the pizza no longer appears

**Expected result:**
- Status: `204 No Content` or `200 OK`
- Pizza is absent from `GET /pizzas`

---

### TC-010 — Deleting a pizza does not delete the restaurant

| Field | Value |
|---|---|
| **ID** | TC-010 |
| **Type** | Integration (one-to-many integrity) |
| **Priority** | High |

**Steps:**
1. Confirm that restaurant `id=1` exists
2. Delete pizza via `DELETE /pizzas/1`
3. Check `GET /restaurants` — restaurant is still there

**Expected result:**
- Restaurant is not affected; its data is intact

---

## Chefs (one-to-one)

### TC-011 — Create a chef linked to a restaurant

| Field | Value |
|---|---|
| **ID** | TC-011 |
| **Type** | Positive, functional (one-to-one) |
| **Priority** | High |
| **Method** | `POST /chefs` |

**Preconditions:** restaurant with `id=1` exists and has no chef assigned

**Steps:**
1. Send `POST /chefs` with body:
   ```json
   { "name": "Ivan Petrov", "restaurant_id": 1 }
   ```
2. Check the status code and response body

**Expected result:**
- Status: `201 Created`
- Body contains `id`, `name`, `restaurant_id: 1`

---

### TC-012 — Cannot assign a second chef to the same restaurant (one-to-one)

| Field | Value |
|---|---|
| **ID** | TC-012 |
| **Type** | Negative, `unique=True` constraint |
| **Priority** | High |
| **Method** | `POST /chefs` |

**Preconditions:** restaurant `id=1` already has a chef assigned

**Steps:**
1. Send another `POST /chefs` with `restaurant_id: 1` (different name, same restaurant)

**Expected result:**
- Server rejects the request (not `201`)
- Returns a uniqueness constraint error — not `500`

> **Why this matters:** `restaurant_id` is marked `unique=True` in the model — that is the one-to-one mechanism. If the API does not handle this explicitly, the server will crash with an unhandled `IntegrityError`.

---

### TC-013 — Get list of chefs

| Field | Value |
|---|---|
| **ID** | TC-013 |
| **Type** | Positive, functional |
| **Priority** | Medium |
| **Method** | `GET /chefs` |

**Steps:**
1. Send `GET /chefs`

**Expected result:**
- Status: `200 OK`
- JSON array where each object contains `id`, `name`, `restaurant_id`

---

### TC-014 — Deleting a restaurant that has a chef

| Field | Value |
|---|---|
| **ID** | TC-014 |
| **Type** | Integration (cascade / FK integrity) |
| **Priority** | High |

**Preconditions:** restaurant `id=1` has a chef assigned

**Steps:**
1. Delete the restaurant (if `DELETE /restaurants` exists) or check behavior at the DB level
2. Verify that the chef record is not left as an orphan

**Expected result:**
- No orphan record in the `chefs` table (either cascade delete or a proper FK error)

---

## Ingredients

### TC-015 — Get list of ingredients

| Field | Value |
|---|---|
| **ID** | TC-015 |
| **Type** | Positive, functional |
| **Priority** | Medium |
| **Method** | `GET /ingredients` |

**Steps:**
1. Send `GET /ingredients`

**Expected result:**
- Status: `200 OK`
- JSON array of ingredient objects

---

### TC-016 — One ingredient linked to multiple pizzas (many-to-many)

| Field | Value |
|---|---|
| **ID** | TC-016 |
| **Type** | Integration (many-to-many) |
| **Priority** | Medium |

**Steps:**
1. Create 2 pizzas
2. Add the same ingredient to both pizzas
3. Verify via `GET /restaurants/{id}/menu` that the ingredient appears under both pizzas

**Expected result:**
- The ingredient appears under both pizzas without duplicating its record in the ingredients table

---

## Reviews

### TC-017 — Create a review with valid data

| Field | Value |
|---|---|
| **ID** | TC-017 |
| **Type** | Positive, functional |
| **Priority** | High |
| **Method** | `POST /reviews` |

**Preconditions:** restaurant with `id=1` exists

**Steps:**
1. Send `POST /reviews` with body:
   ```json
   { "rating": 5, "text": "Great pizza!", "restaurant_id": 1 }
   ```

**Expected result:**
- Status: `201 Created`
- Body contains `id`, `rating: 5`, `text`, `restaurant_id: 1`

---

### TC-018 — Get reviews with restaurant names (JOIN)

| Field | Value |
|---|---|
| **ID** | TC-018 |
| **Type** | Positive, functional (JOIN) |
| **Priority** | High |
| **Method** | `GET /reviews` |

**Steps:**
1. Send `GET /reviews`
2. Check that each review contains the restaurant name, not just `restaurant_id`

**Expected result:**
- Status: `200 OK`
- Each object contains `restaurant_name` or a nested restaurant object

> Per README: *"Get all reviews with restaurant names"* — this is a JOIN, not just a foreign key.

---

### TC-019 — Rating above the allowed range (>5)

| Field | Value |
|---|---|
| **ID** | TC-019 |
| **Type** | Negative, boundary |
| **Priority** | High |
| **Method** | `POST /reviews` |

**Steps:**
1. Send `POST /reviews` with `"rating": 6`

**Expected result:**
- Status: `422 Unprocessable Entity`
- Record is not created; server does not return `500`

---

### TC-020 — Rating below the allowed range (<1)

| Field | Value |
|---|---|
| **ID** | TC-020 |
| **Type** | Negative, boundary |
| **Priority** | Medium |
| **Method** | `POST /reviews` |

**Steps:**
1. Send `POST /reviews` with `"rating": 0`

**Expected result:**
- Status: `422 Unprocessable Entity`

---

## Special Endpoint

### TC-021 — Get full restaurant menu

| Field | Value |
|---|---|
| **ID** | TC-021 |
| **Type** | Positive, integration |
| **Priority** | High |
| **Method** | `GET /restaurants/{id}/menu` |

**Preconditions:** restaurant `id=1` has pizzas, and those pizzas have ingredients

**Steps:**
1. Send `GET /restaurants/1/menu`
2. Check response structure — pizzas with nested ingredients

**Expected result:**
- Status: `200 OK`
- List of pizzas with nested ingredients, scoped to restaurant `id=1`
- Data from other restaurants is not included in the response

---

## Negative & Edge Cases

### TC-022 — Menu for a non-existent restaurant

| Field | Value |
|---|---|
| **ID** | TC-022 |
| **Type** | Negative |
| **Priority** | High |
| **Method** | `GET /restaurants/99999/menu` |

**Steps:**
1. Send `GET /restaurants/99999/menu`

**Expected result:**
- Status: `404 Not Found`
- Not `500`; not an empty array with no error

---

### TC-023 — Review for a non-existent restaurant

| Field | Value |
|---|---|
| **ID** | TC-023 |
| **Type** | Negative, FK integrity |
| **Priority** | High |
| **Method** | `POST /reviews` |

**Steps:**
1. Send `POST /reviews` with `"restaurant_id": 99999`

**Expected result:**
- Server rejects the request (not `201`); not `500`

---

### TC-024 — Pizza linked to a non-existent restaurant

| Field | Value |
|---|---|
| **ID** | TC-024 |
| **Type** | Negative, FK integrity |
| **Priority** | High |
| **Method** | `POST /pizzas` |

**Steps:**
1. Send `POST /pizzas` with `"restaurant_id": 99999`

**Expected result:**
- Server returns an error; record is not created

---

### TC-025 — Empty request body

| Field | Value |
|---|---|
| **ID** | TC-025 |
| **Type** | Negative, boundary |
| **Priority** | Medium |

**Steps:**
1. Send `POST /restaurants` with body `{}`
2. Send `POST /reviews` with body `{}`

**Expected result:**
- Both return `422 Unprocessable Entity`, not `500`

---

### TC-026 — Wrong data type for rating field

| Field | Value |
|---|---|
| **ID** | TC-026 |
| **Type** | Negative, data type |
| **Priority** | Medium |
| **Method** | `POST /reviews` |

**Steps:**
1. Send `POST /reviews` with `"rating": "excellent"` (string instead of int)

**Expected result:**
- Status: `422 Unprocessable Entity`
- Pydantic rejects the request at the validation stage

---

### TC-027 — DELETE a non-existent pizza

| Field | Value |
|---|---|
| **ID** | TC-027 |
| **Type** | Negative |
| **Priority** | Medium |
| **Method** | `DELETE /pizzas/{pizza_id}` |

**Steps:**
1. Send `DELETE /pizzas/99999`

**Expected result:**
- Status: `404 Not Found`, not `500`



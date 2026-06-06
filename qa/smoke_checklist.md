## Smoke Checklist

Quick sanity check after every server start (5–7 minutes):

- [ ] Server starts without errors (`uvicorn app.main:app --reload`)
- [ ] Swagger UI is accessible at `http://127.0.0.1:8000/docs`
- [ ] `GET /restaurants` → `200`
- [ ] `POST /restaurants` with `name` and `address` → `201`
- [ ] `GET /pizzas` → `200`
- [ ] `POST /pizzas` with valid data → `201`
- [ ] `PUT /pizzas/{pizza_id}` → `200`
- [ ] `PATCH /pizzas/{pizza_id}` → `200`
- [ ] `DELETE /pizzas/{pizza_id}` → `204` or `200`
- [ ] `GET /chefs` → `200`
- [ ] `POST /chefs` → `201`
- [ ] `GET /ingredients` → `200`
- [ ] `GET /reviews` → `200`, contains restaurant name
- [ ] `POST /reviews` with `rating` 1–5 → `201`
- [ ] `GET /restaurants/{id}/menu` → `200`, pizzas with ingredients 
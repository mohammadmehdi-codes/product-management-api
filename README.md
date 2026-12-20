# Product Management API

I started with a simple product list using FastAPI and MySQL. Later, I added login and figured out how `/users/profile` gets my user ID from the JWT.

After logging in, you can search products, filter by category and sort by price. Only admins can add, edit or delete products.

## How to run

Create the `users` and `products` tables in MySQL. Add `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` and `JWT_SECRET_KEY` to your `.env` file.

```powershell
python -m pip install -r requirements.txt
python -m uvicorn api.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to try it out.

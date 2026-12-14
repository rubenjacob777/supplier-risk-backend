# Supplier Risk Backend

Flask API for the supplier risk dashboard (Neon Postgres).

## Setup
1. `python3 -m venv venv && source venv/bin/activate`
2. `pip install -r requirements.txt`
3. Create a `.env` file with:
   - `DATABASE_URL=` your Neon connection string
   - `JWT_SECRET=` a long random string
   - `REGISTRATION_CODE=` the team invite code
4. Create the tables: `python run_sql.py schema.sql`
5. Optional sample data: `python run_sql.py seed.sql`
6. Run: `python app.py` (serves on http://localhost:5001)

## Files
- `app.py`: main routes (login, suppliers)
- `auth.py` / `auth_routes.py`: tokens and registration
- `data_routes.py`: add suppliers and orders
- `rating.py`: supplier rating formula

# FastAPI Boilerplate

Production-ready FastAPI boilerplate inspired by Node.js/Express.js.

## Features
- FastAPI for API framework
- SQLAlchemy ORM
- Alembic migrations
- JWT authentication (to be added)
- Role-based authorization (to be added)
- Centralized error handling
- Logging
- Request validation
- Automatic API docs (Swagger/OpenAPI)
- Environment config with `.env`

## Project Structure
```
app/
├── config/
├── controllers/
├── db/
│   ├── config/
│   ├── migrations/
│   ├── models/
│   └── seeders/
├── docs/
├── middlewares/
├── routes/
├── services/
├── utils/
├── validations/
├── main.py
```

## Getting Started

### 1. Clone the repository
```sh
git clone <your-repo-url>
cd fastapi-boilerplate
```

### 2. Create and activate a virtual environment
```sh
python -m venv .venv
source .venv/Scripts/activate  # On Windows  source .venv/Scripts/activate
source .venv/bin/activate  # On Linux/Mac
```

### 3. Install dependencies`
```sh
pip install -r requirements.txt
```

### 4. Copy and update environment variables
```sh
cp .env.example .env  # Or manually create .env
```

### 5. Run database migrations (Alembic)
#### Create a new migration file (autogenerate from models)
```sh
alembic revision --autogenerate -m "create users table"
```
#### Apply migrations to the database
```sh
alembic upgrade head
```

### 6. Start the development server
You can use the provided shortcut script:

#### On Windows (PowerShell)
```sh
./run_dev.ps1
```
#### On Linux/Mac
```sh
./run_dev.sh
```
Or run manually:
```sh
python -m uvicorn app.main:app --reload
```

### 7. API Docs
Visit [http://localhost:8000/docs](http://localhost:8000/docs) for interactive API documentation.

### 4. Copy and update environment variables
```sh
cp .env.example .env  # Or manually create .env
```

### 5. Run database migrations (if using Alembic)
```sh
alembic upgrade head
```

### 6. Start the development server
You can use the provided shortcut script:

#### On Windows (PowerShell)
```sh
./run_dev.ps1
```
#### On Linux/Mac
```sh
./run_dev.sh
```
Or run manually:
```sh
python -m uvicorn app.main:app --reload
```

### 7. API Docs
Visit [http://localhost:8000/docs](http://localhost:8000/docs) for interactive API documentation.

## Scripts
- `./run_dev.ps1` (Windows): Starts the FastAPI server in development mode
- `run_dev.sh` (Linux/Mac): Starts the FastAPI server in development mode

## License
MIT

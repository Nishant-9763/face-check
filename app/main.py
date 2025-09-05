
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import register_routes
from app.db.config.database import test_connection

app = FastAPI()

# Allow CORS for all origins (for development). Restrict origins in production!
app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],  # Or specify ["http://localhost:8080"]
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"]
)

test_connection()

register_routes(app)

# You can add middleware, exception handlers, etc. here

from fastapi import FastAPI
from app.routes import register_routes
from app.db.config.database import test_connection

app = FastAPI()

test_connection()

register_routes(app)

# You can add middleware, exception handlers, etc. here

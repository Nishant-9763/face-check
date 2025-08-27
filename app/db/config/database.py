from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.config.settings import DATABASE_URL
from app.utils.logger import logger

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_connection():
	try:
		with engine.connect() as conn:
			conn.execute(text("SELECT 1"))
		logger.info("DB connected successfully")
	except Exception as e:
		logger.error(f"DB connection failed: {e}")

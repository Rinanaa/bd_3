from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# DB_URL = "postgresql+psycopg2://postgres:database456@localhost:5432/weather_db"
DB_URL = "mysql+pymysql://root:hmhmhm@localhost:3306/weather_db"

engine = create_engine(DB_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

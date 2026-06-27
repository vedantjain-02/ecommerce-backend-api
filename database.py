from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from config import settings as s


engine = create_engine(
    s.DATABASE_URL,
    # pool_pre_ping checks the connection health before executing queries
    pool_pre_ping=True 
)

# Create a thread-local session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our SQLAlchemy data models
Base = declarative_base()

# FastAPI dependency to yield database sessions per request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  # Automatically closes the connection when the request finishes
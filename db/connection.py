from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

connection_string = "postgresql://user:password@localhost:5432/hw6"
engine = create_engine(connection_string)
session_maker = sessionmaker(bind=engine)

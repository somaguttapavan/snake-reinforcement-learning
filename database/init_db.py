
from database.connection import engine
from database.models import Base

def initialize_database():
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully!")

        for table in Base.metadata.sorted_tables:
            print(f"Table created: {table.name}")

    except Exception as error:
        print("Database initialization failed:", error)


if __name__ == "__main__":
    initialize_database()

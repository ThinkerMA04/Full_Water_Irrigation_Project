from app.database.session import init_db


if __name__ == "__main__":
    init_db()
    print("Database connection successful and tables created!")
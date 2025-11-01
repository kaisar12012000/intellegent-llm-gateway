from fastapi import FastAPI
from db.connection import init_db

app = FastAPI()

@app.on_event("startup")
def on_startup():
    # init_db must only run if the db and tables are not present
    init_db()
    print("✅ Database initialized successfully")

if __name__ == '__main__':
    print("Calling startup function")
    on_startup()


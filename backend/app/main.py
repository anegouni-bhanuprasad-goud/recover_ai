from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models import Employee, LoginLog
from app.routers.auth import router as auth_router
from app.routers.test import router as test_router
from app.routers.admin import router as admin_router
from app.routers.manager import router as manager_router


app = FastAPI(
    title="BFSI Recovery Management Platform",
)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "*"
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


Base.metadata.create_all(bind=engine)


app.include_router(auth_router)
app.include_router(test_router)
app.include_router(admin_router)
app.include_router(manager_router)


@app.get("/")
def root():
    return {
        "message": "BFSI backend is running"
    }
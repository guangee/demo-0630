from fastapi import APIRouter

from app.api.v1 import auth, buildings, classes, dashboard, dorms, lost_found, repairs, rooms, students, swaps, uploads, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(classes.router)
api_router.include_router(students.router)
api_router.include_router(buildings.router)
api_router.include_router(rooms.router)
api_router.include_router(dorms.router)
api_router.include_router(swaps.router)
api_router.include_router(repairs.router)
api_router.include_router(lost_found.router)
api_router.include_router(dashboard.router)
api_router.include_router(uploads.router)

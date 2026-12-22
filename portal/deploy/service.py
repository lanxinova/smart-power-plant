"""Start one pinned business application inside a disposable SQLite demo volume."""
import os
from contextlib import asynccontextmanager
from importlib import import_module

KEY = os.environ["MODULE"]
if os.environ["DATABASE_URL"] != "sqlite:////state/demo.db":
    raise RuntimeError("only the local demo database is supported")
ENTRY = {"chemistry": "main", "water": "main", "metering": "backend.main"}
app = import_module(ENTRY.get(KEY, "app.main")).app
original = app.router.lifespan_context


def install_reader():
    if KEY in {"chemistry", "water"}:
        return  # Separate Basic viewer secrets via settings.
    if KEY == "metering":
        from backend.database import SessionLocal
        from backend.models.users import User, Role
        from backend.auth import hash_password
    elif KEY == "turbine":
        from app.core.database import SessionLocal
        from app.models.user import User, UserRole as Role
        from app.core.security import hash_password
    else:
        from app.database import SessionLocal
        from app.models.user import User
        if KEY == "efficiency":
            from app.models.user import Role
            from app.security import hash_password
        else:
            from app.models.user import UserRole as Role
            if KEY == "quality":
                from app.api.auth import get_password_hash as hash_password
            elif KEY == "transport":
                from app.api.auth import pwd_context
                hash_password = pwd_context.hash
            else:
                from app.api.deps import hash_password
    with SessionLocal() as db:
        name = "plant_reader"
        reader = db.query(User).filter_by(username=name).one_or_none()
        if reader is None:
            reader = User(username=name, role=Role.VIEWER, is_active=True)
            if hasattr(User, "full_name"):
                reader.full_name = "门户只读"
            db.add(reader)
        if reader.role != Role.VIEWER:
            raise ValueError("unexpected service account role")
        field = "password_hash" if hasattr(User, "password_hash") else "hashed_password"
        setattr(reader, field, hash_password(os.environ["READER_PASSWORD"]))
        from fixture import SEEDS
        if KEY in SEEDS:
            SEEDS[KEY](db)
        if KEY in {"quality", "efficiency"}:
            operator = db.query(User).filter_by(username="plant_flow").one_or_none()
            if operator is None:
                operator = User(username="plant_flow", role=Role.OPERATOR, is_active=True)
                if hasattr(User, "full_name"):
                    operator.full_name = "仿真联调"
                db.add(operator)
            if operator.role != Role.OPERATOR:
                raise ValueError("unexpected flow account role")
            operator.hashed_password = hash_password(os.environ["FLOW_PASSWORD"])
        db.commit()


@asynccontextmanager
async def lifespan(application):
    async with original(application) as state:
        install_reader()
        yield state


app.router.lifespan_context = lifespan

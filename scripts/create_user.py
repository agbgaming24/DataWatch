import asyncio
import sys
from getpass import getpass

from app.core.security import hash_password
from app.db.session import SessionLocal, engine
from app.models.user import User, UserRole


async def main(email: str, role: str, password: str) -> None:
    async with SessionLocal() as session:
        session.add(User(email=email, hashed_password=hash_password(password),
                         role=UserRole(role)))
        await session.commit()
    await engine.dispose()
    print(f"Created {role}: {email}")


if __name__ == "__main__":
    email, role = sys.argv[1], sys.argv[2]
    asyncio.run(main(email, role, getpass("Password: ")))
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=True)

AsyncSessionLocal = sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)

Base = declarative_base()

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # create_all no agrega columnas a una tabla que ya existe
        for column in ("email VARCHAR(254)", "phone VARCHAR(40)", "links TEXT", "projects TEXT"):
            await conn.execute(text(f"ALTER TABLE candidates ADD COLUMN IF NOT EXISTS {column}"))

"""
Async database session management.

Three distinct responsibilities live here, deliberately kept separate:
  1. `engine`       - manages the actual connection pool to Postgres.
  2. `AsyncSessionLocal` - a factory that mints a new Session per request.
  3. `get_db()`      - a FastAPI dependency that hands each request its own
                        session and guarantees cleanup afterward.

Design decision made explicit: commits are the CALLER's responsibility
(service/repository layer), not automatic here. get_db() only guarantees
the session is closed, and rolls back on exception. This keeps transaction
boundaries visible in the code that actually knows what "one unit of work"
means (e.g. "create task + write audit log" should commit together) rather
than hiding that decision inside a generic dependency.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings

engine = create_async_engine(
    str(settings.DATABASE_URL),
    echo=settings.DEBUG,       # log SQL statements only in debug mode
    pool_pre_ping=True,        # check connection liveness before using it from the pool
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,    # allow accessing attributes after commit without a refetch
    autoflush=False,
    autocommit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Per-request DB session dependency.

    Usage in an endpoint:
        async def some_endpoint(db: AsyncSession = Depends(get_db)):
            ...

    On exception, we roll back so a half-finished unit of work never
    lingers in the session. The `finally` guarantees the session (and its
    underlying connection, returned to the pool) is always closed, whether
    the request succeeded, failed, or raised.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

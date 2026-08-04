"""
Declarative base for all SQLAlchemy models.

Why this is its own file instead of living in session.py:
Alembic (migrations) needs to import all your models to detect schema
changes, but it must NOT import session.py (which creates a live engine
and reads settings that may not exist in the migration environment).
Separating `Base` from `engine`/`session` lets migrations import just the
model metadata without pulling in a live DB connection.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass

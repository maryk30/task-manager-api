"""
Importing this package registers every model onto Base.metadata.

Alembic's env.py imports this package (not the individual model files)
so that adding a new model only requires one new line here, not a change
to migration tooling.
"""

from app.models.task import Task

__all__ = ["Task"]

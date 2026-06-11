# Alembic migrations

For the MVP, tables are created at startup via `init_db()` in
[backend/database.py](../database.py) (called from the FastAPI lifespan in
[backend/main.py](../main.py)). This is sufficient for SQLite local dev and the
single-company MVP.

For PostgreSQL production deployments, initialise Alembic here:

```bash
alembic init backend/alembic
# point sqlalchemy.url at $TRACERA_DATABASE_URL and import backend.models'
# Base.metadata as target_metadata, then:
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```

The six tables are defined in [backend/models.py](../models.py): `company`,
`product`, `lca_stage`, `lca_result`, `cbam_assessment`, `lca_factor`.

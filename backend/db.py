"""Portable SQLite/Postgres storage. Each write is part of a transaction."""
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from sqlalchemy import JSON, Column, Integer, MetaData, String, Table, create_engine, select
from sqlalchemy.pool import StaticPool

metadata = MetaData()
records = Table('records', metadata, Column('id', String, primary_key=True), Column('kind', String, index=True, nullable=False), Column('actor', String, nullable=False), Column('created_at', String, nullable=False), Column('payload', JSON, nullable=False))
# Singleton lock coordinates approvals across workers, including on PostgreSQL.
state = Table('knowledge_state', metadata, Column('id', Integer, primary_key=True), Column('generation', Integer, nullable=False))

def now():
    return datetime.now(timezone.utc).isoformat()

class Database:
    def __init__(self, url):
        if url.startswith('postgres://'):
            url = url.replace('postgres://', 'postgresql+psycopg://', 1)
        if url.startswith('postgresql://'):
            url = url.replace('postgresql://', 'postgresql+psycopg://', 1)
        kwargs = {}
        if url.startswith('sqlite'):
            kwargs['connect_args'] = {'check_same_thread': False, 'timeout': 30}
            if ':memory:' in url:
                kwargs['poolclass'] = StaticPool
            else:
                Path(url.split('///', 1)[1]).parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(url, **kwargs)
        metadata.create_all(self.engine)
        with self.engine.begin() as conn:
            if conn.execute(select(state)).first() is None:
                conn.execute(state.insert().values(id=1, generation=0))

    def put(self, kind, payload, actor, id=None, conn=None):
        if conn is None:
            with self.engine.begin() as c:
                return self.put(kind, payload, actor, id, c)
        id = id or uuid4().hex
        existing = conn.execute(select(records).where(records.c.id == id)).mappings().first()
        if existing:
            conn.execute(records.update().where(records.c.id == id).values(payload=payload))
        else:
            conn.execute(records.insert().values(id=id, kind=kind, actor=actor, created_at=now(), payload=payload))
        return id

    def get(self, id, conn=None):
        if conn is None:
            with self.engine.connect() as c:
                return self.get(id, c)
        row = conn.execute(select(records).where(records.c.id == id)).mappings().first()
        return dict(row) if row else None

    def list(self, kind, conn=None):
        if conn is None:
            with self.engine.connect() as c:
                return self.list(kind, c)
        return [dict(r) for r in conn.execute(select(records).where(records.c.kind == kind).order_by(records.c.created_at)).mappings()]

    def audit(self, action, actor, detail, conn=None):
        return self.put('audit', {'action': action, **detail}, actor, conn=conn)

    def lock(self, conn):
        conn.execute(state.update().where(state.c.id == 1).values(generation=state.c.generation + 1))

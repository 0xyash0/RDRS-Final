
from sqlalchemy import (
    create_engine, MetaData, Table, Column,
    Integer, String, Float, Text, JSON
)

from app.core.config import BASE_DIR, config


DB_PATH = BASE_DIR / config["database"]["path"]

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(
    f"sqlite:///{DB_PATH.as_posix()}",
    connect_args={"timeout": 30}
)

metadata = MetaData()


events = Table(
    "events",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("timestamp", String),
    Column("event_type", String),
    Column("file_path", Text),
    Column("source_path", Text),
    Column("extension", String),
    Column("entropy", Float, nullable=True)
)


processes = Table(
    "processes",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("timestamp", String),
    Column("pid", Integer),
    Column("ppid", Integer),
    Column("name", String),
    Column("cpu_percent", Float),
    Column("memory_mb", Float),
    Column("write_bytes", Integer),
    Column("executable", Text)
)


scores = Table(
    "scores",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("timestamp", String),
    Column("score", Integer),
    Column("level", String),
    Column("signals", JSON)
)


alerts = Table(
    "alerts",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("timestamp", String),
    Column("level", String),
    Column("message", Text),
    Column("score", Integer)
)


incidents = Table(
    "incidents",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("timestamp", String),
    Column("score", Integer),
    Column("status", String),
    Column("details", JSON)
)


def init_db():
    metadata.create_all(engine)


def insert_record(table, record):

    with engine.begin() as connection:
        result = connection.execute(
            table.insert().values(**record)
        )

        return result.inserted_primary_key[0]


def save_event(event):
    return insert_record(events, event)


def save_processes(records):

    if records:
        with engine.begin() as connection:
            connection.execute(
                processes.insert(), records
            )

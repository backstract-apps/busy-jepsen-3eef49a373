

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-4a96d1de9d474ea2a7134b6cfad267c8-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE2ODcwMjEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVkNGQyLTY2MDEtN2E5MS1hZWYwLTY2NzhhMDgwZjVmNSJdfSwicnciOnsibnMiOlsiMDE5ZWQ0ZDItNjYwMS03YTkxLWFlZjAtNjY3OGEwODBmNWY1Il19fSwicmlkIjoiNTJkYThhMTQtMDk0Ni00NjZkLWJhMjMtZTE2MTFmYTg3MTI0In0.EuUUE9Ww3J3YEH-RTZruwL1gW_UvS9TjrZGdxFX3FU8CQSTHwCwznGULWMJfMI1kVgnYu-Sxh4QopNvrjDoRCg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()


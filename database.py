

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-a7764ec007b94e36ae7ca7be69ee6e4e-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzc5MTY1NTUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWRmNDE1LThiMDEtN2Y3NC1hMjkzLTY4ODA2MDA5NTQxNiJdfSwicnciOnsibnMiOlsiMDE5ZGY0MTUtOGIwMS03Zjc0LWEyOTMtNjg4MDYwMDk1NDE2Il19fSwicmlkIjoiNmZkYzZmNDEtMzZiMC00MDRlLTllYWMtZWU4NmQ2NGZlY2RmIn0.YehK_ebmKQfQjI4qAAkmXXjve_lt2moKbeBFx9JA5QA_DnORXHsUUdDIuA47KUs1XBDqZlK6iznXQPgZwhb4AQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()


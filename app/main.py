from fastapi import FastAPI, Query, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import Base, engine, SessionLocal
from app.repository import MESRepository

app = FastAPI()
Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_repo(db: Session = Depends(get_db)):
    return MESRepository(db)


@app.get("/")
def root():
    return {"status": "ok"}


@app.post("/orders/{order_id}")
def create_order(
    order_id: str,
    expected_details: int = Query(..., ge=1),
    repo: MESRepository = Depends(get_repo),
):
    try:
        repo.create_order(order_id, expected_details)
        return {"result": "order created"}
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/details/{detail_id}/cut")
def cut_detail(
    detail_id: str,
    order_id: str = Query(...),
    repo: MESRepository = Depends(get_repo),
):
    try:
        repo.cut_detail(detail_id, order_id)
        return {"result": "detail cut"}
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/details/{detail_id}/drill")
def drill_detail(
    detail_id: str,
    repo: MESRepository = Depends(get_repo),
):
    try:
        repo.drill_detail(detail_id)
        return {"result": "detail drilled"}
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/orders")
def list_orders(repo: MESRepository = Depends(get_repo)):
    orders = repo.list_orders()
    return [
        {
            "order_id": o.id,
            "status": o.status,
            "details_total": len(o.details),
            "expected_details": o.expected_details,
        }
        for o in orders
    ]

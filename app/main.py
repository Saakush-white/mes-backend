from fastapi import FastAPI, Query
from sqlalchemy.orm import Session

from app.db import engine, Base, SessionLocal
from app.models import Order, Detail, DetailStatus
from app.status_logic import calculate_order_status

app = FastAPI()

# создаём таблицы при старте
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"status": "ok"}


# --- СОЗДАНИЕ ЗАКАЗА (ИЗ ОФИСА) ---
@app.post("/orders/{order_id}")
def create_order(
    order_id: str,
    expected_details: int = Query(..., ge=1)
):
    db: Session = SessionLocal()

    # защита от дублей
    existing = db.get(Order, order_id)
    if existing:
        db.close()
        return {"result": "order already exists", "order_id": order_id}

    order = Order(
        id=order_id,
        expected_details=expected_details,
        status="WAITING_MATERIAL"
    )

    db.add(order)
    db.commit()
    db.close()

    return {"result": "order created", "order_id": order_id}


# --- ФАКТ РОЖДЕНИЯ ДЕТАЛИ (РАСКРОЙ / БИРКА) ---
@app.post("/details/{detail_id}/cut")
def cut_detail(
    detail_id: str,
    order_id: str = Query(...)
):
    db: Session = SessionLocal()

    # защита от дубля детали
    if db.get(Detail, detail_id):
        db.close()
        return {"result": "detail already exists", "detail_id": detail_id}

    order = db.get(Order, order_id)
    if not order:
        db.close()
        return {"error": "order not found"}

    detail = Detail(
        id=detail_id,
        order_id=order_id,
        status=DetailStatus.CUT.value
    )

    db.add(detail)

    order.status = calculate_order_status(order, db)

    db.commit()
    db.close()

    return {"result": "detail cut", "detail_id": detail_id}


# --- ФАКТ ПРИСАДКИ (ИСТИНА) ---
@app.post("/details/{detail_id}/drill")
def drill_detail(detail_id: str):
    db: Session = SessionLocal()

    detail = db.get(Detail, detail_id)
    if not detail:
        db.close()
        return {"error": "detail not found"}

    detail.status = DetailStatus.DRILL_DONE.value

    order = detail.order
    order.status = calculate_order_status(order, db)

    db.commit()
    db.close()

    return {"result": "detail drilled", "detail_id": detail_id}


# --- СПИСОК ЗАКАЗОВ (РЕАЛЬНОСТЬ ЦЕХА) ---
@app.get("/orders")
def list_orders():
    db: Session = SessionLocal()

    orders = db.query(Order).all()
    result = [
        {
            "order_id": o.id,
            "status": o.status,
            "details_total": len(o.details),
            "expected_details": o.expected_details,
        }
        for o in orders
    ]

    db.close()
    return result
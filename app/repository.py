from sqlalchemy.orm import Session

from app.models import Order, Detail, DetailStatus
from app.status_logic import calculate_order_status


class MESRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_order(self, order_id: str, expected_details: int) -> Order:
        if self.db.get(Order, order_id):
            raise ValueError("Order already exists")

        order = Order(
            id=order_id,
            expected_details=expected_details,
            status="WAITING_MATERIAL",
        )
        self.db.add(order)
        self.db.commit()
        return order

    def list_orders(self):
        return self.db.query(Order).all()

    def cut_detail(self, detail_id: str, order_id: str) -> Detail:
        if self.db.get(Detail, detail_id):
            raise ValueError("Detail already exists")

        order = self.db.get(Order, order_id)
        if not order:
            raise ValueError("Order not found")

        detail = Detail(
            id=detail_id,
            order_id=order_id,
            status=DetailStatus.CUT.value,
        )

        self.db.add(detail)
        order.status = calculate_order_status(order, self.db)

        self.db.commit()
        return detail

    def drill_detail(self, detail_id: str) -> Detail:
        detail = self.db.get(Detail, detail_id)
        if not detail:
            raise ValueError("Detail not found")

        detail.status = DetailStatus.DRILL_DONE.value
        detail.order.status = calculate_order_status(detail.order, self.db)

        self.db.commit()
        return detail

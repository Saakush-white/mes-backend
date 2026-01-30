from enum import Enum

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey
from app.db import Base


# --- СТАТУСЫ ДЕТАЛИ ---
class DetailStatus(str, Enum):
    WAITING_MATERIAL = "WAITING_MATERIAL"
    READY_FOR_CUT = "READY_FOR_CUT"
    CUT = "CUT"
    IN_PROCESS = "IN_PROCESS"
    DRILL_DONE = "DRILL_DONE"
    DONE = "DONE"


# --- СТАТУСЫ ЗАКАЗА ---
class OrderStatus(str, Enum):
    WAITING_MATERIAL = "WAITING_MATERIAL"
    CUT = "CUT"
    IN_PROCESS = "IN_PROCESS"
    DONE = "DONE"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(primary_key=True)
    expected_details: Mapped[int] = mapped_column(Integer)

    # производный статус (НЕ РУЧНОЙ)
    status: Mapped[str] = mapped_column(String)

    details: Mapped[list["Detail"]] = relationship(back_populates="order")


class Detail(Base):
    __tablename__ = "details"

    id: Mapped[str] = mapped_column(primary_key=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"))
    status: Mapped[str] = mapped_column(String)

    order: Mapped[Order] = relationship(back_populates="details")
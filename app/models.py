from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from enum import Enum

from app.database import Base


class DetailStatus(str, Enum):
    CUT = "CUT"
    DRILL_DONE = "DRILL_DONE"


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True)
    expected_details = Column(Integer, nullable=False)
    status = Column(String, nullable=False)

    details = relationship(
        "Detail",
        back_populates="order",
        cascade="all, delete-orphan",
    )


class Detail(Base):
    __tablename__ = "details"

    id = Column(String, primary_key=True)
    order_id = Column(String, ForeignKey("orders.id"), nullable=False)
    status = Column(String, nullable=False)

    order = relationship("Order", back_populates="details")

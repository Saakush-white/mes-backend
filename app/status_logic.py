from app.models import Detail, DetailStatus


def calculate_order_status(order, db):
    # все детали заказа — ТОЛЬКО из БД
    details = (
        db.query(Detail)
        .filter(Detail.order_id == order.id)
        .all()
    )

    # нет ни одной детали → материал ещё не пришёл
    if not details:
        return "WAITING_MATERIAL"

    drilled = [
        d for d in details
        if d.status == DetailStatus.DRILL_DONE.value
    ]

    # все детали присажены И их количество совпадает с планом
    if (
        len(drilled) == len(details)
        and len(details) == order.expected_details
    ):
        return "DONE"

    # всё остальное — в работе
    return "IN_PROCESS"

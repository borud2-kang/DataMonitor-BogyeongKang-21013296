"""주문(Order) 데이터 모델 및 상태 정의."""

from dataclasses import dataclass


class OrderStatus:
    RESERVED = "RESERVED"     # 주문 접수
    REJECTED = "REJECTED"     # 주문 거절 (모니터링 대상 제외)
    PRODUCING = "PRODUCING"   # 재고 부족으로 생산 중
    CONFIRMED = "CONFIRMED"   # 출고 대기 중
    RELEASE = "RELEASE"       # 출고 완료

    # 모니터링 화면에 표시되는 정상 흐름 상태 (REJECTED 제외)
    MONITORED_ORDER = (RESERVED, CONFIRMED, PRODUCING, RELEASE)


@dataclass
class Order:
    order_id: str
    sample_id: str
    customer: str
    quantity: int
    status: str
    created_at: str

    @classmethod
    def from_dict(cls, data: dict) -> "Order":
        return cls(
            order_id=data["order_id"],
            sample_id=data["sample_id"],
            customer=data["customer"],
            quantity=data["quantity"],
            status=data["status"],
            created_at=data["created_at"],
        )

    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "sample_id": self.sample_id,
            "customer": self.customer,
            "quantity": self.quantity,
            "status": self.status,
            "created_at": self.created_at,
        }

"""시료(Sample) 데이터 모델."""

from dataclasses import dataclass


@dataclass
class Sample:
    sample_id: str
    name: str
    avg_process_time: float  # min/ea
    yield_rate: float        # 0.0 ~ 1.0
    stock: int                # 현재 재고 수량

    @classmethod
    def from_dict(cls, data: dict) -> "Sample":
        return cls(
            sample_id=data["sample_id"],
            name=data["name"],
            avg_process_time=data["avg_process_time"],
            yield_rate=data["yield_rate"],
            stock=data["stock"],
        )

    def to_dict(self) -> dict:
        return {
            "sample_id": self.sample_id,
            "name": self.name,
            "avg_process_time": self.avg_process_time,
            "yield_rate": self.yield_rate,
            "stock": self.stock,
        }

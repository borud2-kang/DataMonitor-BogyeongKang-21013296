"""JSON 파일 기반 데이터 저장소.

DataMonitor PoC는 별도의 DataPersistence 저장 계층을 흉내내기 위해
data/samples.json, data/orders.json 파일을 직접 읽어온다.
reload() 는 매 호출마다 디스크에서 다시 읽으므로, 외부에서 파일이
갱신되어도(예: 다른 프로세스의 주문 처리) 모니터링 화면에 즉시 반영된다.
"""

import json
import os
from typing import List

from model.order import Order
from model.sample import Sample

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
SAMPLES_PATH = os.path.join(DATA_DIR, "samples.json")
ORDERS_PATH = os.path.join(DATA_DIR, "orders.json")


class DataRepository:
    def __init__(self, samples_path: str = SAMPLES_PATH, orders_path: str = ORDERS_PATH):
        self.samples_path = samples_path
        self.orders_path = orders_path
        self.samples: List[Sample] = []
        self.orders: List[Order] = []
        self.reload()

    def reload(self) -> None:
        """디스크에서 최신 데이터를 다시 읽어 메모리 상태를 갱신한다."""
        self.samples = [Sample.from_dict(d) for d in self._read_json(self.samples_path)]
        self.orders = [Order.from_dict(d) for d in self._read_json(self.orders_path)]

    @staticmethod
    def _read_json(path: str) -> list:
        if not os.path.exists(path):
            return []
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_sample(self, sample_id: str) -> Sample | None:
        return next((s for s in self.samples if s.sample_id == sample_id), None)

    def last_updated(self) -> float:
        """두 데이터 파일 중 가장 최근 수정 시각(mtime)을 반환."""
        times = []
        for path in (self.samples_path, self.orders_path):
            if os.path.exists(path):
                times.append(os.path.getmtime(path))
        return max(times) if times else 0.0

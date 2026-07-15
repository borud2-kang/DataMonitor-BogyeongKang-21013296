"""데이터 모니터링 Controller.

Model(DataRepository)에서 최신 데이터를 읽어와 가공한 뒤 View에 렌더링을 위임한다.
"실시간 조회"는 지정된 주기로 데이터를 다시 읽어(reload) 화면을 갱신하는 방식으로 구현했다.
"""

import time

from model.order import Order, OrderStatus
from model.repository import DataRepository
from view import monitor_view as view

try:
    import msvcrt  # Windows 전용: 논블로킹 키 입력 감지

    def _stop_requested() -> bool:
        if msvcrt.kbhit():
            msvcrt.getch()
            return True
        return False

except ImportError:  # Windows가 아닌 환경 대비
    import select
    import sys

    def _stop_requested() -> bool:
        ready, _, _ = select.select([sys.stdin], [], [], 0)
        if ready:
            sys.stdin.readline()
            return True
        return False


REFRESH_INTERVAL_SEC = 2


class MonitorController:
    def __init__(self, repository: DataRepository | None = None):
        self.repository = repository or DataRepository()

    # ---------- 데이터 가공 ----------

    def _status_counts(self) -> tuple[dict, int]:
        counts = {status: 0 for status in OrderStatus.MONITORED_ORDER}
        rejected = 0
        for order in self.repository.orders:
            if order.status == OrderStatus.REJECTED:
                rejected += 1
            elif order.status in counts:
                counts[order.status] += 1
        return counts, rejected

    def _outstanding_demand(self, sample_id: str) -> int:
        """아직 출고되지 않은(RESERVED/PRODUCING/CONFIRMED) 주문 수량 합계."""
        pending_statuses = (OrderStatus.RESERVED, OrderStatus.PRODUCING, OrderStatus.CONFIRMED)
        return sum(
            o.quantity for o in self.repository.orders
            if o.sample_id == sample_id and o.status in pending_statuses
        )

    def _inventory_rows(self) -> list:
        rows = []
        for sample in self.repository.samples:
            demand = self._outstanding_demand(sample.sample_id)
            if sample.stock <= 0:
                state = "고갈"
            elif sample.stock < demand:
                state = "부족"
            else:
                state = "여유"
            capacity = sample.stock + demand
            ratio = (sample.stock / capacity) if capacity > 0 else 1.0
            rows.append({
                "sample": sample,
                "demand": demand,
                "state": state,
                "ratio": ratio,
            })
        return rows

    def _producing_orders(self) -> list[Order]:
        return [o for o in self.repository.orders if o.status == OrderStatus.PRODUCING]

    # ---------- 화면 렌더링 ----------

    def _render_dashboard(self, refresh_count: int, auto: bool) -> None:
        view.clear_screen()
        view.render_title()
        view.render_timestamp(refresh_count, auto)
        counts, rejected = self._status_counts()
        view.render_order_summary(counts, rejected)
        view.render_inventory(self._inventory_rows())
        view.render_production_hint(self._producing_orders())
        view.render_footer(auto)

    # ---------- 실행 모드 ----------

    def run_once(self) -> None:
        self.repository.reload()
        self._render_dashboard(refresh_count=1, auto=False)
        print()

    def run_live(self) -> None:
        """REFRESH_INTERVAL_SEC 주기로 데이터를 재조회하며 화면을 실시간 갱신."""
        refresh_count = 0
        while True:
            refresh_count += 1
            self.repository.reload()
            self._render_dashboard(refresh_count=refresh_count, auto=True)
            waited = 0.0
            while waited < REFRESH_INTERVAL_SEC:
                if _stop_requested():
                    return
                time.sleep(0.1)
                waited += 0.1

    def run_menu(self) -> None:
        view.enable_ansi()
        while True:
            self.repository.reload()
            self._render_dashboard(refresh_count=0, auto=False)
            choice = input().strip()
            if choice == "1":
                self.run_live()
            elif choice == "2":
                view.clear_screen()
                view.render_title()
                view.render_timestamp(0, auto=False)
                counts, rejected = self._status_counts()
                view.render_order_summary(counts, rejected)
                input("[Enter] 계속 > ")
            elif choice == "3":
                view.clear_screen()
                view.render_title()
                view.render_timestamp(0, auto=False)
                view.render_inventory(self._inventory_rows())
                input("[Enter] 계속 > ")
            elif choice == "0":
                print("모니터링을 종료합니다.")
                return
            else:
                print("잘못된 입력입니다.")
                time.sleep(1)

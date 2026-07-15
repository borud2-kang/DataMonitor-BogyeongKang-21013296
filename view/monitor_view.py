"""콘솔 출력을 담당하는 View 계층.

Model 이 들고 있는 데이터를 화면에 어떻게 보여줄지만 책임지며,
데이터를 직접 읽거나 가공하는 로직(재고 상태 판정 등)은 Controller 에서 처리한다.
"""

import os
import sys
from datetime import datetime
from typing import List

from model.order import Order, OrderStatus
from model.sample import Sample

BAR_WIDTH = 20


def enable_ansi() -> None:
    """Windows 콘솔에서 UTF-8 출력 및 ANSI 색상 코드를 해석하도록 활성화."""
    if os.name == "nt":
        os.system("chcp 65001 > nul")
    os.system("")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def _bar(ratio: float) -> str:
    ratio = max(0.0, min(1.0, ratio))
    filled = round(BAR_WIDTH * ratio)
    return "#" * filled + "-" * (BAR_WIDTH - filled)


def render_title() -> None:
    print("=" * 70)
    print(" 반도체 시료 생산주문관리 - 데이터 모니터링".center(66))
    print("=" * 70)


def render_timestamp(refresh_count: int, auto: bool) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mode = f"실시간 자동갱신 (#{refresh_count})" if auto else "단일 조회"
    print(f" 조회 시각 : {now}    [{mode}]")
    print("-" * 70)


def render_order_summary(status_counts: dict, rejected_count: int) -> None:
    print(" [1] 상태별 주문 현황 (REJECTED 는 모니터링 대상 제외)")
    print("-" * 70)
    labels = {
        OrderStatus.RESERVED: "RESERVED  (접수)",
        OrderStatus.PRODUCING: "PRODUCING (생산중)",
        OrderStatus.CONFIRMED: "CONFIRMED (출고대기)",
        OrderStatus.RELEASE: "RELEASE   (출고완료)",
    }
    total = sum(status_counts.values())
    for status in OrderStatus.MONITORED_ORDER:
        count = status_counts.get(status, 0)
        print(f"   {labels[status]:<22} : {count:>4} 건")
    print(f"   {'합계':<22} : {total:>4} 건   (거절 {rejected_count}건 제외)")
    print()


def render_inventory(rows: List[dict]) -> None:
    """rows: [{sample, stock, demand, state, ratio}, ...]"""
    print(" [2] 시료별 재고 현황")
    print("-" * 70)
    print(f"   {'시료명':<20}{'재고':>8}{'주문대기':>10}   {'상태':<6} 잔여율")
    print("   " + "-" * 64)
    for row in rows:
        sample: Sample = row["sample"]
        bar = _bar(row["ratio"])
        pct = round(row["ratio"] * 100)
        print(
            f"   {sample.name:<20}{sample.stock:>6}ea{row['demand']:>8}ea   "
            f"{row['state']:<6} [{bar}] {pct:>3}%"
        )
    if not rows:
        print("   등록된 시료가 없습니다.")
    print()


def render_production_hint(producing_orders: List[Order]) -> None:
    if not producing_orders:
        return
    print(f" * 생산 라인 대기 중인 주문 {len(producing_orders)}건 (PRODUCING)")
    print()


def render_footer(auto: bool) -> None:
    print("-" * 70)
    if auto:
        print(" [Enter] 종료 후 메뉴로 복귀   (자동 갱신 중...)")
    else:
        print(" [1] 자동 실시간 모니터링   [2] 주문현황만 보기   [3] 재고현황만 보기   [0] 종료")
    print(" 선택 > ", end="", flush=True)

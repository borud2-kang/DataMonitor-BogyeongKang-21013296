# DataMonitor PoC

반도체 시료 생산주문관리 시스템의 **[미션1] 데이터 모니터링 Tool** PoC.

현재 저장된 데이터(시료 재고, 주문 현황) 상태를 콘솔에서 실시간으로 조회할 수 있는
관리자 도구를 검증하기 위한 최소 구현체이다.

## 구조 (MVC)

```
DataMonitor/
├── main.py                      # 진입점
├── model/
│   ├── sample.py                # 시료(Sample) 데이터 모델
│   ├── order.py                 # 주문(Order) 데이터 모델 및 상태(OrderStatus) 정의
│   └── repository.py            # data/*.json 을 읽어오는 저장소 (reload()로 재조회)
├── view/
│   └── monitor_view.py          # 콘솔 렌더링 (헤더, 주문현황, 재고현황 등)
├── controller/
│   └── monitor_controller.py    # 데이터 가공(상태 판정) + 화면 흐름 제어
└── data/
    ├── samples.json             # 시료 시드 데이터
    └── orders.json              # 주문 시드 데이터
```

- **Model**: `data/*.json` 을 읽어 `Sample`, `Order` 객체로 변환. `DataRepository.reload()`
  호출 시 디스크에서 다시 읽으므로, 외부 프로세스가 데이터를 갱신해도 다음 갱신 주기에 반영된다.
- **View**: 데이터를 어떻게 표시할지만 담당 (가공 로직 없음).
- **Controller**: 상태별 주문 건수 집계, 시료별 재고 상태(`여유` / `부족` / `고갈`) 판정 등
  비즈니스 로직을 수행한 뒤 View에 렌더링을 위임.

## 실행 방법

외부 의존성이 없는 순수 표준 라이브러리 프로젝트지만, 격리된 실행 환경을 위해 가상환경을 사용한다.

```bash
# 최초 1회: 가상환경 생성
python -m venv .venv

# 가상환경 활성화
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 실행
python main.py
```

메인 메뉴:

| 입력 | 동작 |
|------|------|
| `1` | 자동 실시간 모니터링 (2초 주기로 데이터 재조회 및 화면 갱신, 아무 키나 누르면 메뉴로 복귀) |
| `2` | 상태별 주문 현황만 1회 조회 |
| `3` | 시료별 재고 현황만 1회 조회 |
| `0` | 종료 |

## 모니터링 항목

1. **상태별 주문 현황**: `RESERVED` / `CONFIRMED` / `PRODUCING` / `RELEASE` 건수 집계.
   `REJECTED`는 정상 흐름 외의 상태이므로 집계에서 제외.
2. **시료별 재고 현황**: 시료별 현재 재고와 미출고 주문 수요(`RESERVED`+`PRODUCING`+`CONFIRMED`)를
   비교하여 상태를 표기.
   - `여유` : 재고가 미출고 수요보다 충분한 상태
   - `부족` : 재고가 미출고 수요보다 부족한 상태
   - `고갈` : 재고가 0인 상태

### 잔여율 계산 로직

`controller/monitor_controller.py`의 `_inventory_rows()`에서 계산한다. 재고(`stock`)와
미출고 주문 수요(`demand` = `RESERVED`+`PRODUCING`+`CONFIRMED` 수량 합)를 합쳐 하나의
"필요 총량(capacity)"으로 보고, 그중 현재 재고로 충당 가능한 비율을 잔여율로 표시한다.

```python
capacity = stock + demand
ratio = stock / capacity if capacity > 0 else 1.0   # 수요가 0이면 100%로 표시
```

- 예) 재고 480ea, 미출고 수요 210ea → capacity = 690, ratio = 480/690 ≈ 0.696 → **잔여율 70%**
- 재고가 0이면 capacity가 0이 아닌 이상 ratio도 0이 되어 잔여율 0% (상태는 `고갈`)로 표시된다.
- 수요가 아예 없는 시료는 capacity가 0이 되어 `else` 분기로 잔여율 100%를 표시한다(재고 보유 자체가 여유이므로).

이 값은 화면의 `[####------]` 막대(`view/monitor_view._bar`)와 퍼센트 숫자로 함께 표시된다.

## 실시간성 검증

`data/samples.json`, `data/orders.json` 파일을 실행 중에 직접 수정하면(다른 프로세스가
주문을 처리하는 상황을 시뮬레이션), 자동 실시간 모니터링(`1`)의 다음 갱신 주기(2초)에
변경된 값이 화면에 반영된다.

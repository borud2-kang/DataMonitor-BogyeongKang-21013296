"""DataMonitor PoC 진입점.

[미션1] 데이터 모니터링 Tool
현재 저장된 데이터(data/samples.json, data/orders.json) 상태를
콘솔에서 실시간으로 조회할 수 있는 관리자 도구.
"""

from controller.monitor_controller import MonitorController


def main() -> None:
    controller = MonitorController()
    controller.run_menu()


if __name__ == "__main__":
    main()

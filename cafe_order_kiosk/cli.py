from __future__ import annotations

import shlex
from dataclasses import dataclass

from cafe_order_kiosk.models import OrderStatus
from cafe_order_kiosk.kiosk_store import KioskStore
from cafe_order_kiosk.utils import format_money


@dataclass
class CLIState:
    current_order_id: int | None = None


def run_cli() -> int:
    store = KioskStore.with_default_menu()
    state = CLIState()

    print("카페 주문 키오스크")
    print("명령어 목록은 '도움말'을 입력하세요. 가격은 원 단위 정수입니다.")

    while True:
        try:
            raw = input("kiosk> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not raw:
            continue

        tokens = shlex.split(raw)
        command, args = tokens[0], tokens[1:]

        if command in {"종료", "끝", "quit", "exit"}:
            break
        elif command in {"도움말", "help"}:
            print_help()
        elif command in {"메뉴", "menu"}:
            handle_menu(store)
        # [주석] '메뉴 설명 <id>' 명령어 추가 처리
        elif command == "메뉴 설명":  
            if not args:
                print("사용법: 메뉴 설명 <메뉴_id>")
            else:
                menu_id = parse_int_arg(args, "menu_id")
                if menu_id is not None:
                    handle_menu_description(store, menu_id)
        elif command in {"주문", "order"}:
            handle_order(store, state, args)
        elif command in {"주문목록", "orders"}:
            handle_orders(store, args)
        elif command in {"결제", "pay"}:
            handle_pay(store, state, args)
        else:
            print("알 수 없는 명령입니다. '도움말'을 입력하세요.")
    print("종료합니다.")
    return 0


def print_help() -> None:
    print("명령어:")
    print("\t메뉴")
    print("\t메뉴 설명 <메뉴_id>")  # [주석] 도움말에 기능 표시
    print("\t주문 생성 [메모]")
    print("\t주문 선택 <주문_id>")
    print("\t주문 추가 <메뉴_id> <수량> [옵션]")
    print("\t주문 삭제 <라인번호>")
    print("\t주문 조회")
    print("\t주문 취소")
    print("\t주문목록 목록 [진행중|결제완료|취소]")
    print("\t결제 <방법> [금액]")
    print("\t도움말")
    print("\t종료")


# ... (앞부분 생략) ...

def handle_menu(store: KioskStore) -> None:
    """메뉴 전체 출력 및 상세 설명 대화형 모드"""
    print("메뉴 목록:")
    for item in store.list_menu():
        print(f"\t{item.id}. {item.name} ({item.category}) - {format_money(item.price)}")
    
    # 메뉴 조회 직후 상세 설명 안내 및 입력 루프
    print("\n상세 설명이 궁금한 메뉴 번호를 입력하세요 (종료하려면 'q' 입력):")
    while True:
        choice = input("메뉴 번호> ").strip()
        if choice.lower() in {'q', '취소', '종료'}:
            break
        
        try:
            menu_id = int(choice)
            handle_menu_description(store, menu_id)
        except ValueError:
            print("숫자(메뉴 번호)를 입력하거나 'q'를 입력하세요.")

def handle_menu_description(store: KioskStore, menu_id: int) -> None:
    """특정 메뉴의 상세 설명을 출력하는 함수"""
    item = store.get_menu_item(menu_id)
    if not item:
        print(f"[{menu_id}]번 메뉴는 존재하지 않습니다.")
    else:
        print(f"\n[상세 설명 - {item.name}]")
        print(f"  {item.description or '등록된 설명이 없습니다.'}\n")

# ... (나머지 주문 처리 로직은 기존 코드 그대로 유지) ...
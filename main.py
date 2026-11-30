"""Chương trình menu dòng lệnh sổ đơn The Coffee House. Chạy: python main.py"""
from bao_cao_ca import DRINKS, make_orders, report_fast, add_order, find_order, benchmark

SIZES = (5000, 10000, 20000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== THE COFFEE HOUSE HỒ CON RÙA - SỔ ĐƠN =====")
    print("1. Ghi đơn mới")
    print("2. Báo cáo cuối ca")
    print("3. Tra cứu đơn")
    print("4. Đo so sánh bản cũ và bản mới")
    print("5. Thoát")


def add_menu(orders):
    """Chức năng 1: in thực đơn đánh số, hỏi số thứ tự món và số ly; in đơn mới hoặc 'Lỗi: <thông báo>'."""
    # In thực đơn đánh số 1-5
    for i, drink in enumerate(DRINKS, 1):
        print(f"{i}. {drink}")

    drink_text = input("Chọn món: ")
    cups_text = input("Số ly: ")

    try:
        order = add_order(orders, drink_text, cups_text)
        print(f"Đã ghi {order[0]}: {order[2]} ly {order[1]}.")
    except ValueError as e:
        print(f"Lỗi: {e}")


def report_menu(orders):
    """Chức năng 2: báo cáo bằng report_fast với top = 3."""
    total, num_drinks, best, best_cups, recent = report_fast(orders, 3)

    if total == 0:
        print("Ca này chưa có đơn nào.")
        return

    print(f"Tổng: {total} ly, {num_drinks} món.")
    print(f"Bán chạy nhất: {best} ({best_cups} ly).")
    print(f"3 đơn gần nhất: {', '.join(recent)}")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian bản cũ và bản mới với n = 5.000, 10.000, 20.000."""
    rows = benchmark(SIZES)
    print(f"{'n':>7} | {'bản cũ (ms)':>12} | {'bản mới (ms)':>12}")
    prev_slow = None
    prev_fast = None
    for n, ms_slow, ms_fast in rows:
        if prev_slow is None:
            print(f"{n:>7} | {ms_slow:>12.1f} | {ms_fast:>12.1f}")
        else:
            ratio_slow = ms_slow / prev_slow if prev_slow > 0 else 0
            ratio_fast = ms_fast / prev_fast if prev_fast > 0 else 0
            print(f"{n:>7} | {ms_slow:>8.1f} (x{ratio_slow:.1f}) | {ms_fast:>8.1f} (x{ratio_fast:.1f})")
        prev_slow = ms_slow
        prev_fast = ms_fast


def find_menu(orders):
    """Chức năng 3: tra cứu đơn theo mã."""
    code = input("Nhập mã đơn: ")
    order = find_order(orders, code)
    if order is None:
        print("Không tìm thấy đơn.")
    else:
        print(f"{order[0]}: {order[2]} ly {order[1]}.")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    orders = make_orders()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ")

        if choice == "1":
            add_menu(orders)
        elif choice == "2":
            report_menu(orders)
        elif choice == "3":
            find_menu(orders)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã chốt ca. Hẹn gặp lại!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

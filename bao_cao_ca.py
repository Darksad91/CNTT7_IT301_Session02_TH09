"""Nghiệp vụ sổ đơn trong ca và báo cáo cuối ca của cửa hàng The Coffee House Hồ Con Rùa.

Mỗi đơn là một list: [mã đơn, tên món, số ly]. Sổ xếp theo thời gian, cũ trước mới sau.
"""
import timeit

DRINKS = ["Cà phê sữa đá", "Trà đào cam sả", "Bạc xỉu", "Trà sữa oolong", "Cold brew"]
SAMPLE_ORDERS = [
    ["TCH0001", "Bạc xỉu", 2], ["TCH0002", "Trà đào cam sả", 1], ["TCH0003", "Cà phê sữa đá", 3],
    ["TCH0004", "Bạc xỉu", 1], ["TCH0005", "Trà đào cam sả", 3], ["TCH0006", "Cold brew", 1],
]


def make_orders():
    """Có sẵn. Trả về bản sao sổ đơn mẫu."""
    return [o[:] for o in SAMPLE_ORDERS]


def make_big_orders(n):
    """Có sẵn. Sổ giả lập n đơn với 30 món khác nhau."""
    return [[f"TCH{k + 1:04d}", f"Món {(k * 7) % 30}", 1 + k % 4] for k in range(n)]


def report_slow(orders, top):
    """Có sẵn. Bản cũ đang chạy, KHÔNG sửa. Trả về bộ (tổng số ly, số món khác nhau, món bán nhiều ly nhất
    (bằng nhau lấy món xuất hiện trước trong sổ; sổ rỗng là None), số ly của món đó, list mã của top đơn gần nhất, mới nhất trước)."""
    drinks = []
    for order in orders:
        if order[1] not in drinks:
            drinks = drinks + [order[1]]
    best, best_cups = None, 0
    for drink in drinks:
        cups = 0
        for order in orders:
            if order[1] == drink:
                cups += order[2]
        if cups > best_cups:
            best, best_cups = drink, cups
    total = 0
    for order in orders:
        total += order[2]
    recent = []
    for order in orders:
        recent.insert(0, order[0])
    while len(recent) > top:
        recent.pop()
    return total, len(drinks), best, best_cups, recent


def report_fast(orders, top):
    """Cùng kết quả với report_slow cho mọi sổ và mọi top >= 0; 200.000 đơn trong 2 giây; không sửa orders.
    Không gọi report_slow; không dùng insert(0, ...), pop(0), nối list bằng + trong vòng lặp; không dùng dict, set."""
    # Sổ rỗng
    if not orders:
        return 0, 0, None, 0, []

    # Duyệt sổ 1 lần: tính tổng ly, ghi nhận thứ tự món, cộng ly từng món
    # Dùng 2 list song song: drink_names (tên món theo thứ tự xuất hiện), drink_cups (tổng ly tương ứng)
    drink_names = []  # tên món, theo thứ tự xuất hiện đầu tiên
    drink_cups = []   # tổng số ly tương ứng

    total = 0

    for order in orders:
        name = order[1]
        cups = order[2]
        total += cups

        # Tìm món trong danh sách đã gặp
        found = False
        for i in range(len(drink_names)):
            if drink_names[i] == name:
                drink_cups[i] += cups
                found = True
                break

        if not found:
            # Món mới: thêm vào cuối (không dùng + trong vòng lặp → dùng append)
            drink_names.append(name)
            drink_cups.append(cups)

    # Tìm món bán chạy nhất (bằng nhau lấy xuất hiện trước → chỉ cập nhật khi > không có =)
    best = drink_names[0]
    best_cups = drink_cups[0]
    for i in range(1, len(drink_names)):
        if drink_cups[i] > best_cups:
            best = drink_names[i]
            best_cups = drink_cups[i]

    num_drinks = len(drink_names)

    # Lấy top đơn gần nhất: lấy cuối sổ, giới hạn top phần tử
    # Dùng slice (không phải + trong vòng lặp)
    start = max(0, len(orders) - top)
    recent_slice = orders[start:]        # list các đơn gần nhất, cũ trước mới sau
    recent = [recent_slice[i][0] for i in range(len(recent_slice) - 1, -1, -1)]  # đảo ngược, lấy mã

    return total, num_drinks, best, best_cups, recent


def next_code(orders):
    """Mã đơn tiếp theo: 'TCH' + số thứ tự 4 chữ số, số thứ tự = số đơn hiện có + 1."""
    n = len(orders) + 1
    return f"TCH{n:04d}"


def add_order(orders, drink_text, cups_text):
    """Ghi đơn mới vào cuối sổ, trả về đơn. drink_text là số thứ tự món trong DRINKS (1-5).
    Lỗi (sổ giữ nguyên): 'Món phải là số từ 1 đến 5', 'Số ly phải là số nguyên từ 1 đến 20'."""
    # Kiểm tra món
    try:
        drink_index = int(drink_text.strip())
    except ValueError:
        raise ValueError("Món phải là số từ 1 đến 5")

    if drink_index < 1 or drink_index > 5:
        raise ValueError("Món phải là số từ 1 đến 5")

    # Kiểm tra số ly
    try:
        cups = int(cups_text.strip())
    except ValueError:
        raise ValueError("Số ly phải là số nguyên từ 1 đến 20")

    if cups < 1 or cups > 20:
        raise ValueError("Số ly phải là số nguyên từ 1 đến 20")

    # Tạo đơn mới
    code = next_code(orders)
    drink_name = DRINKS[drink_index - 1]
    order = [code, drink_name, cups]
    orders.append(order)
    return order


def find_order(orders, code):
    """Đơn có mã code (không phân biệt hoa thường) hoặc None."""
    code_lower = code.strip().lower()
    for order in orders:
        if order[0].lower() == code_lower:
            return order
    return None


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_orders(n) và top = 3: đo bằng timeit một lần report_slow và report_fast (ms).
    Trả về list bộ (n, ms bản cũ, ms bản mới)."""
    results = []
    for n in sizes:
        orders = make_big_orders(n)
        # Đo bản cũ
        ms_slow = timeit.timeit(lambda: report_slow(orders, 3), number=number) * 1000 / number
        # Đo bản mới
        ms_fast = timeit.timeit(lambda: report_fast(orders, 3), number=number) * 1000 / number
        results.append((n, ms_slow, ms_fast))
    return results

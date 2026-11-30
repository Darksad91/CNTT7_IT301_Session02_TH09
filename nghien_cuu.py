"""Nghiên cứu mở rộng: đo thời gian report_fast trên 50.000 đơn.

Nguồn tham khảo (AI-1):
- Python docs: https://docs.python.org/3/library/time.html#time.perf_counter
- Python docs: https://docs.python.org/3/library/timeit.html
- Real Python: https://realpython.com/python-timer/
"""

import time
import timeit
import statistics
from bao_cao_ca import make_big_orders, report_fast

N = 50_000
orders = make_big_orders(N)

print(f"=== Đo report_fast trên {N:,} đơn ===\n")

# ---- Cách 1: 20 lần đo riêng lẻ bằng time.perf_counter ----
print("--- Cách 1: 20 lần đo bằng time.perf_counter (đơn vị: ms) ---")
measurements = []
for i in range(20):
    start = time.perf_counter()
    report_fast(orders, 3)
    end = time.perf_counter()
    measurements.append((end - start) * 1000)  # đổi sang ms

smallest = min(measurements)
largest = max(measurements)
median = statistics.median(measurements)

print(f"  Nhỏ nhất : {smallest:.3f} ms")
print(f"  Lớn nhất : {largest:.3f} ms")
print(f"  Trung vị : {median:.3f} ms")
print()

# ---- Cách 2: timeit.repeat ----
print("--- Cách 2: timeit.repeat(repeat=5, number=10) (đơn vị: ms/lần) ---")
# repeat=5: lặp lại 5 đợt; number=10: mỗi đợt chạy 10 lần
# timeit trả về tổng thời gian mỗi đợt → chia 10 để ra ms/lần
raw = timeit.repeat(
    stmt=lambda: report_fast(orders, 3),
    repeat=5,
    number=10,
)
repeat_ms = [t / 10 * 1000 for t in raw]  # đổi sang ms/lần

print(f"  5 đợt (ms/lần): {[f'{v:.3f}' for v in repeat_ms]}")
print(f"  Nhỏ nhất : {min(repeat_ms):.3f} ms")
print(f"  Lớn nhất : {max(repeat_ms):.3f} ms")
print(f"  Trung vị : {statistics.median(repeat_ms):.3f} ms")
print()

# ---- Giải thích ----
print("--- Giải thích vì sao các lần đo chênh nhau ---")
print("""  1. Garbage collector (GC): Python GC đôi khi chạy giữa các lần đo,
     làm tạm dừng chương trình → lần đó sẽ lâu hơn bình thường.

  2. CPU cache: Lần đầu chạy, dữ liệu chưa có trong cache CPU (cache miss) → chậm.
     Các lần sau, dữ liệu đã được cache → nhanh hơn.

  3. Hệ điều hành (OS scheduler): OS có thể tạm chuyển CPU sang process khác
     (context switch) đúng lúc hàm đang chạy → lần đó bị delay.

  4. Lý do nên lấy GIÁ TRỊ NHỎ NHẤT (hoặc trung vị):
     - Nhỏ nhất: phản ánh tốc độ thực sự của code khi không bị "nhiễu" bên ngoài.
     - Trung vị: ổn định hơn trung bình (mean), ít bị kéo lệch bởi lần đo quá chậm.
     - Không dùng 1 lần duy nhất vì có thể vô tình đo đúng lúc OS đang bận.""")

# Phân tích và thiết kế: báo cáo cuối ca The Coffee House

## 1. Input / Output từng chức năng

| Chức năng | Input | Output khi hợp lệ | Output khi lỗi |
|---|---|---|---|
| **1 — Ghi đơn** | Số thứ tự món (1-5), số ly (1-20) | `Đã ghi TCH000X: Y ly Tên món.` | `Lỗi: Món phải là số từ 1 đến 5` hoặc `Lỗi: Số ly phải là số nguyên từ 1 đến 20` |
| **2 — Báo cáo** | (không nhập gì) | Tổng ly, số món, món bán chạy, 3 đơn gần nhất | `Ca này chưa có đơn nào.` nếu sổ rỗng |
| **3 — Tra cứu** | Mã đơn (không phân biệt hoa thường) | `TCH000X: Y ly Tên món.` | `Không tìm thấy đơn.` |
| **4 — Đo benchmark** | (không nhập gì) | Bảng thời gian bản cũ và bản mới | — |
| **5 — Thoát** | (không nhập gì) | `Đã chốt ca. Hẹn gặp lại!` | — |
| **Menu sai** | Chuỗi ngoài 1-5 | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình (mã giả)

```
orders = make_orders()       # sổ mẫu 6 đơn
lặp mãi:
    hiện menu → đọc choice
    nếu choice == "1": add_menu(orders)
    nếu choice == "2": report_menu(orders)
    nếu choice == "3": find_menu(orders)
    nếu choice == "4": benchmark_menu()
    nếu choice == "5": in "Đã chốt ca..." → dừng
    còn lại: in "Lựa chọn không hợp lệ..."
```

---

## 2. Phân tích các đoạn của `report_slow`

> n = số đơn trong sổ, d = số món khác nhau (d ≤ n)

| Đoạn | Việc làm | Thao tác list tốn kém | Số bước | Big-O |
|---|---|---|---|---|
| **A** — thu thập món | Duyệt sổ, nối list khi gặp món mới | `drinks = drinks + [order[1]]` tạo list mới mỗi lần | d × n (mỗi lần nối tốn n) | **O(d·n)** |
| **B** — tìm món bán chạy | Với mỗi món, duyệt lại toàn sổ đếm ly | 2 vòng lặp lồng nhau | d × n | **O(d·n)** |
| **C** — đếm tổng ly | Duyệt sổ 1 lần | — | n | O(n) |
| **D** — lấy top đơn gần nhất | Duyệt sổ, `insert(0,...)` đẩy toàn list | `recent.insert(0, ...)` dịch n phần tử | n² | **O(n²)** |
| **E** — cắt bớt | `pop()` ở cuối | — | n | O(n) |

**Đoạn chậm nhất**: Đoạn D — `insert(0, ...)` trong vòng lặp n lần → O(n²). Với n lớn, đây là điểm nghẽn chính.

---

## 3. Thiết kế `report_fast`

| Đoạn `report_slow` | Thay bằng | Lý do nhanh hơn |
|---|---|---|
| A — nối list bằng `+` | Dùng 2 list song song (`drink_names`, `drink_cups`) + `append` | `append` O(1) thay vì tạo list mới O(n) |
| B — 2 vòng lồng nhau | Cộng dồn `drink_cups[i]` ngay trong đoạn A (1 vòng duy nhất) | Bỏ hoàn toàn vòng lặp thứ 2 |
| C — đếm tổng | Cộng dồn `total` cùng lúc trong vòng A | Không cần vòng riêng |
| D — `insert(0, ...)` | Dùng slice `orders[start:]` rồi đảo bằng index | Slice O(top), không O(n²) |

### Big-O so sánh

| Bản | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `report_slow` | O(d·n + n²) ≈ **O(n²)** khi n lớn | O(n) (list recent) |
| `report_fast` | **O(n)** | O(d + top) |

### Số đo thực tế trên máy (Python 3.x, Windows)

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 5.000 | 23.5 | 9.0 |
| 10.000 | 87.6 (×3.7) | 21.2 (×2.4) |
| 20.000 | 157.9 (×6.7) | 76.1 (×3.6) |

> Bản cũ tăng phi tuyến (gấp 3-7 lần khi n gấp đôi) → đặc trưng của O(n²).  
> Bản mới tăng gần tuyến tính (gấp 2-4 lần) → đặc trưng của O(n).

---

## 4. Nghiên cứu mở rộng

*(AI-1 — được hỏi AI, tự kiểm chứng bằng nghien_cuu.py)*

### Cách đo thời gian đáng tin trong Python

**`time.perf_counter`**: đồng hồ độ phân giải cao nhất của hệ thống, dùng để đo khoảng thời gian ngắn. Cách dùng:
```python
start = time.perf_counter()
# ... code cần đo ...
elapsed = time.perf_counter() - start
```

**`timeit.repeat(repeat=R, number=N)`**: chạy đoạn code N lần liên tiếp (1 đợt), lặp lại R đợt. Trả về list R phần tử là tổng thời gian mỗi đợt. Ưu điểm: tắt GC trong khi đo, đo nhiều đợt để so sánh.

### Kết quả đo `report_fast` trên 50.000 đơn

| Cách đo | Nhỏ nhất (ms) | Lớn nhất (ms) | Trung vị (ms) |
|---|---|---|---|
| 20 lần perf_counter | 51.6 | 198.1 | 64.8 |
| timeit.repeat (5 đợt × 10 lần) | 48.9 | 66.4 | 54.6 |

### Vì sao lấy giá trị nhỏ nhất hoặc trung vị?

- **Nhỏ nhất**: phản ánh tốc độ thực sự của code, không bị "nhiễu" từ bên ngoài.
- **Trung vị**: ổn định hơn trung bình (mean), không bị kéo lệch bởi 1-2 lần đo quá chậm.
- **Không dùng 1 lần duy nhất**: vì có thể vô tình đo đúng lúc OS scheduler, GC, hay CPU cache miss gây delay.

### Vì sao các lần đo chênh nhau?

1. **Garbage Collector**: Python GC đôi khi chạy giữa các lần đo → pause ngắn.
2. **CPU cache**: Lần đầu chạy data chưa được cache (cache miss) → chậm hơn các lần sau.
3. **OS scheduler**: Hệ điều hành có thể tạm chuyển CPU sang process khác (context switch) đúng lúc hàm đang chạy.

### Nguồn đã đọc (AI-1)

1. Python docs — `time.perf_counter`: https://docs.python.org/3/library/time.html#time.perf_counter
2. Python docs — `timeit`: https://docs.python.org/3/library/timeit.html
3. Real Python — "Python Timer Functions": https://realpython.com/python-timer/

# Phân tích và thiết kế: tối ưu báo cáo cuối ngày

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `daily_report` | `orders`: `list` gồm các `dict` dạng `{"code": str, "buyer": str, "amount": int \| float}`. | `dict` gồm 5 khóa: `total` (`int \| float`), `buyers` (`int`), `best_buyer` (`str`), `big_orders` (`list[str]`), `largest` (`str`). | - **Bẫy 1 (2 khách chi bằng nhau):** Trả về khách xuất hiện trước trong `orders` (dùng `>`).<br>- **Bẫy 2 (2 đơn lớn bằng nhau):** `sort` của Python ổn định (Timsort) nên giữ đơn đứng trước ở vị trí đầu.<br>- **Bẫy 3 (Giữ nguyên `orders`):** **Không đạt** — gọi `orders.sort(...)` làm thay đổi thứ tự list gốc.<br>- **Bẫy 4 (`orders = []`):** **Lỗi `IndexError`** tại `orders[0]["code"]`.<br>- **Bẫy 5 (200.000 đơn / 50.000 khách < 3s):** **Không đạt** — chạy quá chậm do độ phức tạp bậc hai. |
| `daily_report_fast` | `orders`: `list` gồm các `dict` dạng `{"code": str, "buyer": str, "amount": int \| float}`. | `dict` gồm 5 khóa: `total` (`int \| float`), `buyers` (`int`), `best_buyer` (`str`), `big_orders` (`list[str]`), `largest` (`str`). | - **Bẫy 1:** Trả về khách có tổng chi cao nhất xuất hiện sớm nhất trong `orders`.<br>- **Bẫy 2:** Trả về mã đơn có `amount` cao nhất xuất hiện đầu tiên trong `orders`.<br>- **Bẫy 3:** Giữ nguyên hoàn toàn thứ tự và nội dung của `orders`.<br>- **Bẫy 4 (`orders = []`):** Trả về `{"total": 0, "buyers": 0, "best_buyer": None, "big_orders": [], "largest": None}`.<br>- **Bẫy 5:** Xử lý 200.000 đơn, 50.000 khách trong dưới 3 giây mà không dùng `set`, `dict`, `collections`. |

## 2. Các phần của bản đang chạy

| Phần | Số bước theo n, k | Big-O | Cách viết lại | Big-O sau khi viết lại |
|---|---|---|---|---|
| Tổng tiền | $n$ phép cộng | $O(n)$ | Duyệt `orders` đúng 1 lần, cộng dồn `order["amount"]` vào `total`. | $O(n)$ |
| Đếm khách | Trung bình $\approx n \cdot \frac{k}{2}$ lần so sánh trong `not in buyers` | $O(n \cdot k)$ | Tạo danh sách bộ ba `(buyer, index, amount)`, sắp xếp theo `(buyer, index)` rồi đếm số nhóm `buyer` liền kề khác nhau. | $O(n \log n)$ |
| Khách chi nhiều nhất | $k \times n$ lần duyệt và cộng tiền | $O(n \cdot k)$ | Cộng dồn `amount` ngay khi duyệt qua từng nhóm `buyer` liền kề sau khi sắp xếp và cập nhật `best_buyer`. | $O(n \log n)$ |
| Đơn lớn | $n$ vòng lặp $\times$ $n$ bước tính `sum(...) / len(orders)` $\approx n^2$ | $O(n^2)$ | Tính `threshold = 2 * (total / len(orders))` một lần duy nhất bên ngoài vòng lặp, sau đó lọc đơn có `amount > threshold`. | $O(n)$ |
| Đơn cao nhất | $\approx n \log n$ phép so sánh/hoán đổi của `orders.sort` | $O(n \log n)$ | Tìm giá trị lớn nhất trong cùng 1 vòng lặp tính `total` bằng biến `max_amount` và `largest_code`, không sắp xếp `orders`. | $O(n)$ |

Phần làm báo cáo chạy cả đêm: Hai phần có độ phức tạp bậc hai là **Đơn lớn** ($O(n^2)$ do gọi `sum(...)` bên trong vòng lặp $n$ lần) và **Đếm khách / Khách chi nhiều nhất** ($O(n \cdot k)$ do lồng vòng lặp qua $k$ khách và $n$ đơn). Khi $n = 200.000$ và $k = 50.000$, tổng số thao tác lên tới hàng chục tỉ phép lặp nên chương trình chạy mất nhiều giờ.

## 3. Đo bản đang chạy bằng timeit

| n | Thời gian (giây) | Tỉ lệ so với lần trước |
|---|---|---|
| 1.000 | 0.0594 | — |
| 2.000 | 0.2129 | 3.58x |
| 4.000 | 0.8523 | 4.00x |

Phiên bản Python và máy đo: Python 3.14.5 trên Windows (tỉ lệ thời gian tăng xấp xỉ $3,58\times$ và $4,00\times$ mỗi khi $n$ tăng gấp $2\times$, khớp với độ phức tạp bậc hai $O(n^2)$ đã phân tích ở mục 2).

## 4. Giữ đúng bẫy 1 và bẫy 2

- **Giữ đúng bẫy 1 (hai khách có tổng chi tiêu bằng nhau thì chọn khách xuất hiện trước):** Khi tạo danh sách tạm `records`, mỗi đơn lưu kèm chỉ số xuất hiện ban đầu `index` trong `orders`. Sau khi sắp xếp `records` theo khóa `(buyer, index)`, mọi đơn của cùng một khách nằm liền nhau và đơn đầu tiên của nhóm luôn mang chỉ số xuất hiện sớm nhất `current_first_index` của khách đó. Khi so sánh để cập nhật người mua nhiều nhất, hàm chỉ cập nhật khi `current_spent > best_spent` hoặc `current_spent == best_spent and current_first_index < best_first_index`. Nhờ vậy, nếu hai khách chi bằng nhau, khách xuất hiện trước luôn được giữ lại.
- **Giữ đúng bẫy 2 (hai đơn có giá trị cao nhất bằng nhau thì chọn đơn đứng trước):** Hàm duyệt `orders` từ đầu đến cuối theo đúng thứ tự gốc và chỉ cập nhật `max_amount` cùng `largest_code` khi gặp điều kiện `amount > max_amount` (dấu lớn hơn nghiêm ngặt). Khi gặp đơn phía sau có `amount == max_amount`, điều kiện sai nên `largest_code` vẫn giữ nguyên mã đơn đầu tiên.

## 5. Độ phức tạp cả báo cáo

| | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản đang chạy | $O(n^2 + n \cdot k)$ (hay $O(n^2)$ khi $k$ tỉ lệ với $n$) | $O(n)$ (lưu danh sách `buyers` cỡ $k$, danh sách `big` cỡ tối đa $n$ và bộ nhớ phụ của Timsort) |
| Bản mới | $O(n \log n)$ | $O(n)$ (lưu danh sách `records` cỡ $n$ để gom nhóm khách và danh sách `big_orders` cỡ tối đa $n$) |

## Nghiên cứu mở rộng

cProfile: các cột và cách đọc:

- `ncalls`: Số lần hàm hoặc lời gọi được thực thi (nếu có dạng `a/b` thì `a` là tổng số lần gọi kể cả đệ quy, `b` là số lần gọi gốc).
- `tottime`: Tổng thời gian chạy riêng bên trong thân hàm đó, không tính thời gian của các hàm con được gọi bên trong.
- `percall` (cột 3): Thời gian trung bình cho mỗi lần gọi tính theo `tottime / ncalls`.
- `cumtime`: Tổng thời gian tích lũy từ lúc bắt đầu vào hàm đến khi hàm kết thúc, bao gồm cả thời gian chạy toàn bộ các hàm con bên trong.
- `percall` (cột 5): Thời gian trung bình cho mỗi lần gọi tính theo `cumtime / ncalls`.
- `filename:lineno(function)`: Tên tệp, dòng định nghĩa và tên hàm tương ứng.
- Cách đọc: Sắp xếp theo `cumtime` (`-s cumtime`) giúp tìm nhanh luồng xử lý tổng thể chiếm nhiều thời gian nhất, còn nhìn vào `tottime` giúp xác định chính xác hàm hoặc biểu thức nào trực tiếp tiêu tốn nhiều tài nguyên CPU nhất.

5 dòng đầu của bảng cProfile:

```plaintext
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
      4/1    0.000    0.000    2.126    2.126 {built-in method builtins.exec}
        1    0.000    0.000    2.126    2.126 nghien_cuu.py:1(<module>)
        1    0.100    0.100    2.105    2.105 bao_cao_ngay.py:4(daily_report)
     3000    1.156    0.000    2.004    0.001 {built-in method builtins.sum}
  9003000    0.848    0.000    0.848    0.000 bao_cao_ngay.py:26(<genexpr>)
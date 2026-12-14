# Phân tích và thiết kế: hàng đợi thanh toán MoMo

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn `choice` (`str`: `"1"`..`"5"`) | Điều hướng đến chức năng tương ứng | **Bẫy 4** (nhập sai như `"x"`, `""`, `"6"`): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và quay lại menu chính |
| 1. Xem hàng đợi | Không nhập thêm | In từng yêu cầu theo thứ tự FIFO dạng `<mã> \| <sđt> \| <số tiền>` và dòng tổng `Đang chờ: <n> yêu cầu` | Khi hàng đợi rỗng: in `Đang chờ: 0 yêu cầu` |
| 2. Gửi yêu cầu | `phone_text` (`str`: 10 chữ số bắt đầu bằng `0`), `amount_text` (`str`: số nguyên từ `1.000` đến `50.000.000`) | Cấp mã mới `YCxxxxx` (tăng dần, không tái sử dụng mã cũ), thêm vào cuối `deque` và in `Đã nhận <mã>: <tiền>.` | **Bẫy 4** (SĐT sai như `977123456`, `1977123456`, `09771234567`, `""`): `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`<br>**Bẫy 4** (số tiền sai như `999`, `50000001`, `1.5`, `-1000`, `""`): `Lỗi: Số tiền phải là số nguyên từ 1.000 đến 50.000.000` |
| 3. Xử lý yêu cầu | `k_text` (`str`: số nguyên dương) | Lấy tối đa `k` yêu cầu ở đầu hàng bằng `popleft()` theo đúng thứ tự gửi (**Bẫy 1**: nếu `k > số yêu cầu` thì xử lý hết phần đang chờ); mỗi yêu cầu in `Đã xử lý <mã>: <tiền>` | **Bẫy 4** (`k` không nguyên dương như `0`, `-2`, `abc`, `""`): `Lỗi: Số yêu cầu phải là số nguyên dương`<br>**Bẫy 4** (hàng đợi trống): `Lỗi: Không có yêu cầu đang chờ` |
| 4. Đo ba cách cài hàng đợi | Không nhập thêm (chạy với `SIZES = (20000, 40000, 80000)`) | In bảng thời gian lấy hết `n` phần tử (ms) của `list.pop(0)`, `LinkedQueue`, `deque` và dòng bộ nhớ tại `80000` phần tử bằng `sys.getsizeof` | **Bẫy 2**: dựng 3 hàng đợi bên ngoài bộ đếm thời gian, chỉ đo vòng lặp lấy hết phần tử<br>**Bẫy 3**: bộ nhớ đo trực tiếp bằng `sys.getsizeof` trên máy đang chạy |
| 5. Thoát | `choice` = `"5"` (`str`) | In `MoMo cảm ơn bạn!` và kết thúc chương trình | Gặp `EOFError`/`KeyboardInterrupt`: thoát vòng lặp an toàn, không lỗi traceback |

## 2. Luồng chương trình

### 2.1. Luồng vòng lặp chính (`main.py`)

```text
Khởi tạo queue = make_queue()  // 4 yêu cầu mẫu YC00001..YC00004
Lặp vô hạn:
    Gọi show_menu()
    Đọc choice = input("Chọn chức năng (1-5): ").strip() (bắt EOFError/KeyboardInterrupt để thoát)
    Nếu choice == "1":
        Duyệt queue.requests, in "<mã> | <sđt> | <money(tiền)>"
        In "Đang chờ: <len(queue.requests)> yêu cầu"
    Ngược lại nếu choice == "2":
        Đọc phone_text = input("Số điện thoại: ")
        Đọc amount_text = input("Số tiền: ")
        Thử gọi submit(queue, phone_text, amount_text):
            Thành công -> in "Đã nhận <mã>: <money(tiền)>."
            Bắt ValueError as err -> in "Lỗi: <err>"
    Ngược lại nếu choice == "3":
        Đọc k_text = input("Số yêu cầu cần xử lý: ")
        Thử gọi process(queue, k_text):
            Thành công -> với mỗi yêu cầu in "Đã xử lý <mã>: <money(tiền)>"
            Bắt ValueError as err -> in "Lỗi: <err>"
    Ngược lại nếu choice == "4":
        In tiêu đề bảng đo
        Gọi bench_drain(SIZES) -> in từng dòng "<n> | <list_ms:.1f> | <linked_ms:.1f> | <deque_ms:.1f>"
        Gọi memory_report(80000) -> in "80000 phần tử: list <list_bytes> byte, deque <deque_bytes> byte"
    Ngược lại nếu choice == "5":
        In "MoMo cảm ơn bạn!"
        Thoát vòng lặp
    Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

### 2.2. Luồng các hàm nghiệp vụ (`thanh_toan.py`)
- `submit(queue, phone_text, amount_text)`: bỏ khoảng trắng hai đầu -> kiểm tra SĐT (đúng 10 chữ số ASCII, bắt đầu bằng `0`) -> kiểm tra số tiền (chữ số ASCII nguyên nằm trong `[1_000, 50_000_000]`) -> tăng `queue.issued += 1`, tạo tuple `(f"YC{queue.issued:05d}", phone, amount)` -> `queue.requests.append(request)` -> trả về `request`.
- `process(queue, k_text)`: bỏ khoảng trắng hai đầu -> kiểm tra `k` là số nguyên dương -> kiểm tra `queue.requests` không rỗng -> lặp `min(k, len(queue.requests))` lần gọi `queue.requests.popleft()` và gom vào danh sách trả về.
- `bench_drain(sizes)`: với từng `n`, lần lượt dựng sẵn `list(range(n))`, `LinkedQueue` gồm `n` phần tử, và `deque(range(n))` bên ngoài đồng hồ `timeit.default_timer()`; chỉ bấm giờ vòng lặp rút cạn từng hàng đợi bằng `pop(0)`, `dequeue()`, `popleft()`, đổi sang ms.
- `memory_report(n)`: trả về `(sys.getsizeof(list(range(n))), sys.getsizeof(deque(range(n))))`.

## 3. Thời gian

| Cách | Lấy một phần tử (Big-O) | Lấy hết n phần tử (Big-O) |
|---|---|---|
| list.pop(0) | $O(n)$ (phải dịch trái toàn bộ phần tử phía sau) | $O(n^2)$ |
| LinkedQueue | $O(1)$ (cập nhật con trỏ `head`) | $O(n)$ |
| deque.popleft | $O(1)$ (lấy đầu khối bộ nhớ cài bằng C) | $O(n)$ |

Phiên bản Python, máy đo: Python 3.14.7, Windows 11 (x86_64, Intel64 Family 6 Model 183 Stepping 1).

| n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms) |
|---|---|---|---|
| 20.000 | 22.3 | 1.8 | 0.5 |
| 40.000 | 92.4 | 3.8 | 0.9 |
| 80.000 | 382.6 | 8.2 | 1.8 |

**Phân tích tỉ lệ tăng khi $n$ gấp đôi:**
- Từ `20.000` lên `40.000` ($n \times 2$):
  - `list.pop(0)`: $92{,}4 / 22{,}3 \approx 4{,}14$ lần (xấp xỉ $2^2 = 4$, khớp $O(n^2)$).
  - `LinkedQueue`: $3{,}8 / 1{,}8 \approx 2{,}11$ lần (xấp xỉ $2$, khớp $O(n)$).
  - `deque`: $0{,}9 / 0{,}5 = 1{,}80$ lần (xấp xỉ $2$, khớp $O(n)$).
- Từ `40.000` lên `80.000` ($n \times 2$):
  - `list.pop(0)`: $382{,}6 / 92{,}4 \approx 4{,}14$ lần (khớp $O(n^2)$).
  - `LinkedQueue`: $8{,}2 / 3{,}8 \approx 2{,}16$ lần (khớp $O(n)$).
  - `deque`: $1{,}8 / 0{,}9 = 2{,}00$ lần (khớp $O(n)$).
- Tại $n = 80.000$, `deque` nhanh hơn `LinkedQueue` khoảng **4,6 lần** và nhanh hơn `list.pop(0)` khoảng **212 lần**.

## 4. Bộ nhớ

Kết quả đo bằng `sys.getsizeof` tại $n = 80.000$ phần tử trên máy kiểm tra:
- `list`: **640.056 byte** (~8 byte/con trỏ phần tử cộng phần đầu đối tượng `list`).
- `deque`: **660.760 byte** (nhiều hơn `list` **20.704 byte**, tức khoảng **3,2%**). Nguyên nhân là `collections.deque` được cài bằng danh sách liên kết đôi các khối mảng cố định (mỗi khối chứa 64 con trỏ), nên tốn thêm con trỏ liên kết giữa các khối và phần dung lượng dư của khối cuối.

**So sánh `LinkedQueue` tự cài với `collections.deque`:**
- **Tốc độ:** Cả hai cùng có độ phức tạp $O(1)$ cho mỗi thao tác và $O(n)$ khi lấy hết $n$ phần tử, nhưng `deque` được cài trực tiếp bằng mã C trong CPython nên nhanh hơn `LinkedQueue` viết bằng Python khoảng **4–5 lần** (do `LinkedQueue` chịu chi phí gọi phương thức Python, tra cứu thuộc tính `head`/`next`, cấp phát và thu gom đối tượng `Node`).
- **Bộ nhớ:** `deque` gom 64 con trỏ vào từng khối liên tiếp nên chỉ tốn ~660 KB cho 80.000 phần tử. Ngược lại, `LinkedQueue` phải tạo 80.000 đối tượng `Node` trong Python; mỗi `Node` tốn 48 byte đối tượng + 88 byte `__dict__` = 136 byte (chưa kể overhead GC), tức hơn **10,8 MB** chỉ riêng lớp vỏ nút — gấp hơn **16 lần** bộ nhớ của `deque`.
- **Công sức bảo trì:** `collections.deque` thuộc thư viện chuẩn Python, đã được kiểm thử rộng rãi, hỗ trợ đầy đủ thao tác hai đầu, `len()`, duyệt lặp, giới hạn `maxlen`, và an toàn luồng ở mức thao tác nguyên tử (`append`/`popleft` trong CPython). `LinkedQueue` tự cài phải tự viết, tự kiểm thử các trường hợp biên (`head`/`tail` khi rỗng hoặc còn 1 phần tử), tự bổ sung tính năng khi mở rộng nên tốn công bảo trì và dễ phát sinh lỗi hơn.

## 5. Kết luận

Hệ thống hàng đợi thanh toán của MoMo **nên sử dụng `collections.deque`**:
- Loại bỏ hoàn toàn điểm nghẽn $O(n^2)$ của `list.pop(0)` trong giờ cao điểm hàng chục nghìn yêu cầu (tại 80.000 yêu cầu chỉ mất ~1,8 ms thay vì ~382,6 ms).
- Nhanh hơn `LinkedQueue` tự cài ~4,6 lần và tiết kiệm hơn 16 lần bộ nhớ cấu trúc, chỉ tốn thêm ~3,2% bộ nhớ so với `list` — sự đánh đổi rất nhỏ so với hiệu năng đạt được.
- Giảm thiểu chi phí bảo trì nhờ dùng cấu trúc chuẩn có sẵn, ổn định và dễ đọc mã nguồn cho cả đội kỹ thuật.

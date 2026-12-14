"""Chương trình menu dòng lệnh hàng đợi thanh toán MoMo. Chạy: python main.py"""
from thanh_toan import make_queue, money, submit, process, bench_drain, memory_report

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MOMO - HÀNG ĐỢI THANH TOÁN =====")
    print("1. Xem hàng đợi")
    print("2. Gửi yêu cầu")
    print("3. Xử lý yêu cầu")
    print("4. Đo ba cách cài hàng đợi")
    print("5. Thoát")


def show_queue(queue):
    """In danh sách các yêu cầu đang chờ và tổng số lượng."""
    for request_id, phone, amount in queue.requests:
        print(f"{request_id} | {phone} | {money(amount)}")
    print(f"Đang chờ: {len(queue.requests)} yêu cầu")


def handle_submit(queue):
    """Đọc số điện thoại, số tiền và thêm yêu cầu vào cuối hàng đợi."""
    phone_text = input("Số điện thoại: ")
    amount_text = input("Số tiền: ")
    try:
        request_id, _, amount = submit(queue, phone_text, amount_text)
        print(f"Đã nhận {request_id}: {money(amount)}.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def handle_process(queue):
    """Đọc số lượng k và xử lý tối đa k yêu cầu đầu hàng đợi."""
    k_text = input("Số yêu cầu cần xử lý: ")
    try:
        processed_requests = process(queue, k_text)
        for request_id, _, amount in processed_requests:
            print(f"Đã xử lý {request_id}: {money(amount)}")
    except ValueError as error:
        print(f"Lỗi: {error}")


def handle_benchmark():
    """Chạy đo thời gian lấy hết phần tử và bộ nhớ cho ba cách cài hàng đợi."""
    print("n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms)")
    for n, list_ms, linked_ms, deque_ms in bench_drain(SIZES):
        print(f"{n} | {list_ms:.1f} | {linked_ms:.1f} | {deque_ms:.1f}")
    largest_n = SIZES[-1]
    list_bytes, deque_bytes = memory_report(largest_n)
    print(f"{largest_n} phần tử: list {list_bytes} byte, deque {deque_bytes} byte")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    queue = make_queue()

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                show_queue(queue)
            elif choice == "2":
                handle_submit(queue)
            elif choice == "3":
                handle_process(queue)
            elif choice == "4":
                handle_benchmark()
            elif choice == "5":
                print("MoMo cảm ơn bạn!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except (EOFError, KeyboardInterrupt):
            break


if __name__ == "__main__":
    main()

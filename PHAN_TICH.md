# Phân tích lỗi: hàng chờ đóng gói cài bằng chuỗi nút

## 1. Chuỗi nút sau ba lần enqueue (mã hiện tại)

Sơ đồ sau từng lần gọi `enqueue` trong mã hiện tại:

```text
1) Sau q.enqueue("TK101"):
   head, tail -> [TK101] -> None

2) Sau q.enqueue("TK102"):
   head, tail -> [TK101] -> [TK102] -> None
   (tail vẫn trỏ tới TK101 vì nhánh else không dời tail)

3) Sau q.enqueue("TK103"):
   head, tail -> [TK101] -> [TK103] -> None
                             ([TK102] -> None bị đứt liên kết, trôi mất khỏi hàng)
```

- Sau 3 lần `enqueue`, `head` và `tail` đều trỏ tới nút `TK101`; liên kết từ `head` chỉ còn `TK101 -> TK103 -> None`.
- Nút `TK102` ban đầu đứng sau `TK101`, nhưng khi `enqueue("TK103")` chạy `self.tail.next = node` trong khi `self.tail` vẫn là `TK101`, trường `TK101.next` bị **ghi đè** từ `TK102` sang `TK103`. Không còn con trỏ nào giữ `TK102` nên đơn `TK102` biến mất, trong khi `_size` vẫn tăng thành `3` — làm lần `dequeue()` thứ ba gặp `head is None` và ném `IndexError("hàng đợi rỗng")`.

## 2. Sửa enqueue; vì sao peek lộ lỗi; sửa peek

- **Sửa `enqueue`:** dù ở nhánh hàng rỗng hay nhánh `else`, `self.tail` luôn phải trỏ sang nút mới (`self.tail = node` ở cuối hàm sau `if/else`), để mỗi lần gắn thêm đơn vào sau `tail` thì `tail` tiến lên nút cuối mới.
- **Vì sao sau khi sửa `enqueue`, `peek()` lại trả sai đơn?**
  - Ở mã cũ, `peek()` viết `return self.tail.value` (thay vì `self.head.value`). Trước đó `peek()` vô tình in đúng `"TK101"` chỉ vì lỗi ở `enqueue` giữ kẹt `tail` ở nút đầu `TK101`! Khi sửa `enqueue`, `tail` tiến đúng về cuối hàng (`TK103`), nên `peek()` trả nhầm đơn mới vào ở cuối (`TK103`) thay vì đơn đứng đầu sắp đóng gói (`TK101`).
- **Sửa `peek`:** kiểm tra rỗng (`_ensure_not_empty`) rồi trả về **`self.head.value`**.

## 3. Hàng rỗng rồi thêm 2 đơn

Diễn biến khi đã sửa `enqueue` + `peek` nhưng **chưa sửa `dequeue`** (lỗi quên đưa `tail` về `None`):

| Bước | `head` | `tail` | Chuỗi nút |
|---|---|---|---|
| Sau `enqueue` `TK101..TK103` | `TK101` | `TK103` | `TK101 -> TK102 -> TK103 -> None` |
| `dequeue()` -> `"TK101"` | `TK102` | `TK103` | `TK102 -> TK103 -> None` |
| `dequeue()` -> `"TK102"` | `TK103` | `TK103` | `TK103 -> None` |
| `dequeue()` -> `"TK103"` | `None` | **`TK103` (treo!)** | Hàng thực chất rỗng nhưng `tail` vẫn trỏ nút `TK103` cũ |
| `enqueue("TK104")` | `None` | `TK104` | `self.tail is None` sai -> gắn `TK104` sau nút `TK103` rời rạc; `head` vẫn là `None`! |
| `enqueue("TK105")` | `None` | `TK105` | Gắn `TK105` sau `TK104`; `head` vẫn là `None` nên `dequeue()` báo rỗng! |

## 4. Sửa dequeue; tail is None

- **Sửa `dequeue`:** ngay sau dòng `self.head = self.head.next`, kiểm tra nếu hàng vừa hết:
  ```python
  if self.head is None:
      self.tail = None
  ```
- **Vì sao `enqueue` dựa vào `self.tail is None` để nhận biết hàng rỗng?**
  - Vì khi hàng đợi giữ đúng bất biến ("rỗng khi và chỉ khi cả `head` lẫn `tail` đều là `None`"), kiểm tra `self.tail is None` cho biết trực tiếp hiện tại chưa có nút cuối nào để nối `self.tail.next = node`. Nếu `dequeue` quên đặt `tail = None` khi lấy hết phần tử, điều kiện này lập tức không còn khớp và khiến `head` vẫn là `None` khi thêm đơn mới.

## 5. Big-O; nếu không có tail

| Thao tác | Big-O (có `head` và `tail`) | Lý do |
|---|---|---|
| `enqueue(order)` | $O(1)$ | Chỉ tạo nút mới và nối thẳng vào `self.tail.next`, rồi cập nhật `self.tail` và `_size`. |
| `dequeue()` | $O(1)$ | Lấy trực tiếp tại `self.head`, dời `self.head = self.head.next` và kiểm tra đưa `tail` về `None`. |
| `peek()` | $O(1)$ | Đọc thẳng `self.head.value`, không duyệt chuỗi nút. |
| `size()` | $O(1)$ | Trả về bộ đếm `self._size` được duy trì sẵn. |

- **Nếu không có `tail`** (chỉ giữ `head`), mỗi lần `enqueue` phải duyệt dọc từ `head` đến nút cuối (nút có `next is None`) rồi mới nối được, nên tốn **$O(n)$** cho một lần thêm (thêm $n$ đơn tốn $O(n^2)$).

## 6. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Hàng 1 đơn: `q.enqueue("TK01"); q.head is q.tail; q.peek(); q.dequeue(); q.head; q.tail; q.size()` | `head is tail == True`, `peek() == "TK01"`, `dequeue() == "TK01"`, sau đó `head is None`, `tail is None`, `size() == 0` | Đạt: `True`, `'TK01'`, `'TK01'`, `None`, `None`, `0` |
| Lấy hết rồi thêm lại: `enqueue("A","B")`, `dequeue()` hết, kiểm tra `tail`, rồi `enqueue("C","D")`, `peek()`, `dequeue()` hết | Hai đơn đầu `['A', 'B']`, `q.tail is None`, sau khi thêm lại `peek() == 'C'`, hai đơn sau `['C', 'D']` | Đạt: `['A', 'B']`, `tail_after_empty= None`, `'C'`, `['C', 'D']` |
| `peek` khi rỗng: `q = PackingQueue(); q.peek()` | Ném `IndexError("hàng đợi rỗng")` | Đạt: `hàng đợi rỗng` |
| Thêm xen kẽ lấy: `enqueue("A","B")`, `dequeue()`, `enqueue("C")`, `dequeue()`, `enqueue("D")`, `peek()`, `dequeue()` hết | Lần lượt lấy `'A'`, `'B'`, rồi `peek() == 'C'`, lấy hết ra `['C', 'D']`, `size() == 0` | Đạt: `'A'`, `'B'`, `'C'`, `['C', 'D']`, `0` |

## 7. Vì sao test kiểm tra q.tail is None ngay sau khi lấy hết?

Trong bài kiểm thử `test_rong_roi_them_lai`, ngay sau `q.dequeue()` trên hàng đợi 1 phần tử `"A"`, hàm `dequeue()` vẫn trả đúng `"A"`, `q.head` đã thành `None` và `q.size()` đã bằng `0` — tức nhìn giá trị trả về bên ngoài chưa thấy lỗi ngay. Kiểm tra thêm `assert q.tail is None` giúp bắt ngay lỗi **con trỏ `tail` còn trỏ treo vào nút cũ vừa bị lấy ra** (gây giữ vùng nhớ rác và làm hỏng các lần `enqueue` kế tiếp khi dùng lại hàng đợi vừa rỗng).

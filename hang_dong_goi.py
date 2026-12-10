"""Hàng chờ đóng gói ở kho Tiki, cài hàng đợi bằng chuỗi nút."""
class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class PackingQueue:
    # Hàng chờ đóng gói ở kho Tiki, cài bằng chuỗi nút: đơn vào ở tail, ra ở head.
    # Rỗng: dequeue() và peek() báo IndexError("hàng đợi rỗng").
    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def _ensure_not_empty(self):
        if self.head is None:
            raise IndexError("hàng đợi rỗng")

    def enqueue(self, order):
        node = Node(order)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        # Trong mọi trường hợp, nút mới là cuối hàng chờ
        self.tail = node
        self._size += 1

    def dequeue(self):
        self._ensure_not_empty()
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            # Khi lấy nốt đơn cuối cùng phải đưa tail về None để giữ đúng trạng thái rỗng
            self.tail = None
        self._size -= 1
        return value

    def peek(self):
        self._ensure_not_empty()
        # Hàng đợi ra ở head nên đơn sắp đóng gói nằm tại head
        return self.head.value

    def size(self):
        return self._size


if __name__ == "__main__":
    q = PackingQueue()
    for code in ("TK101", "TK102", "TK103"):
        q.enqueue(code)
    print("Đầu hàng:", q.peek(), "| số đơn:", q.size())
    print("Đóng gói:", q.dequeue(), q.dequeue(), q.dequeue())
    q.enqueue("TK104")
    q.enqueue("TK105")
    print("Sau khi hàng rỗng, thêm 2 đơn:", q.dequeue(), q.dequeue(), "| còn:", q.size())

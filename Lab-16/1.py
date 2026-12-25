class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    #1.1
    def append(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = new_node
            return
        last = self.head
        while last.next:
            last = last.next
        last.next = new_node

    #1.2
    def pop_front(self):
        if not self.head:
            return None
        removed = self.head.data
        self.head = self.head.next
        return removed

    #1.3
    def pop_back(self):
        if not self.head:
            return None
        if not self.head.next:
            removed = self.head.data
            self.head = None
            return removed

        current = self.head
        while current.next.next:
            current = current.next
        removed = current.next.data
        current.next = None
        return removed

    #1.4
    def find(self, value):
        current = self.head
        index = 0
        while current:
            if current.data == value:
                return index
            current = current.next
            index += 1
        return -1

    def print_list(self):
        current = self.head
        while current:
            print(current.data, end=" -> ")
            current = current.next
        print("None")


if __name__ == "__main__":
    lst = LinkedList()
    lst.append(10)
    lst.append(20)
    lst.append(30)
    lst.append(40)

    print("Список:")
    lst.print_list()

    print("Удаляем с начала:", lst.pop_front())
    print("Удаляем с конца:", lst.pop_back())

    print("Поиск 30:", lst.find(30))
    print("Поиск 999:", lst.find(999))
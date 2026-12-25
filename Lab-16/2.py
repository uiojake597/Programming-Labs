from collections import deque

class Calculator:
    def __init__(self):
        self.value = 0.0
        self.history = deque()
        self.redo_stack = deque()

    def apply_operation(self, op, num):
        old_value = self.value
        if op == '+':
            self.value += num
        elif op == '-':
            self.value -= num
        elif op == '*':
            self.value *= num
        elif op == '/':
            if num != 0:
                self.value /= num
            else:
                return  # нельзя делить на ноль

        self.history.append((op, num, old_value))
        self.redo_stack.clear()

    def undo(self):
        if not self.history:
            return
        op, num, old_value = self.history.pop()
        self.redo_stack.append((op, num, self.value))
        self.value = old_value

    def redo(self):
        if not self.redo_stack:
            return
        op, num, _ = self.redo_stack.pop()
        self.apply_operation(op, num)

    def run(self):
        print(self.value)
        while True:
            command = input().strip()
            if command == "stop":
                break
            elif command == "undo":
                self.undo()
            elif command == "redo":
                self.redo()
            else:
                try:
                    parts = command.split()
                    op = parts[0]
                    num = float(parts[1])
                    self.apply_operation(op, num)
                except:
                    pass

            print(self.value)


if __name__ == "__main__":
    calc = Calculator()
    calc.run()
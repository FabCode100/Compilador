class RuntimeError_(Exception):
    pass


class Interpreter:
    def __init__(self):
        self.env = {}
        self.output = []

    def run(self, node):
        method = 'run_' + node.__class__.__name__
        fn = getattr(self, method, self.generic)
        return fn(node)

    def generic(self, node):
        raise RuntimeError_(f'No run_{node.__class__.__name__}')

    def run_Program(self, node):
        for s in node.statements:
            self.run(s)

    def run_Assign(self, node):
        val = self.run(node.expr)
        self.env[node.name] = val

    def run_Print(self, node):
        val = self.run(node.expr)
        self.output.append(str(val))

    def run_BinOp(self, node):
        l = self.run(node.left)
        r = self.run(node.right)
        if node.op == 'PLUS':
            return l + r
        if node.op == 'MINUS':
            return l - r
        if node.op == 'MUL':
            return l * r
        if node.op == 'DIV':
            if r == 0:
                raise RuntimeError_('Division by zero at runtime')
            return l / r
        raise RuntimeError_(f'Unknown op {node.op}')

    def run_Num(self, node):
        return node.value

    def run_Var(self, node):
        if node.name not in self.env:
            raise RuntimeError_(f'Variable {node.name} not defined')
        return self.env[node.name]

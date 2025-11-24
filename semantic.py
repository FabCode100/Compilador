class SemanticError(Exception):
    pass


class SemanticAnalyzer:
    def __init__(self):
        self.symbols = {}
        self.errors = []

    def analyze(self, node):
        method = 'analyze_' + node.__class__.__name__
        fn = getattr(self, method, self.generic)
        return fn(node)

    def generic(self, node):
        raise NotImplementedError(f'No analyze_{node.__class__.__name__}')

    def analyze_Program(self, node):
        for s in node.statements:
            self.analyze(s)

    def analyze_Assign(self, node):
        # analyze expr first
        self.analyze(node.expr)
        # declare variable
        self.symbols[node.name] = 'number'

    def analyze_Print(self, node):
        self.analyze(node.expr)

    def analyze_BinOp(self, node):
        self.analyze(node.left)
        self.analyze(node.right)
        # constant division by zero detection (simple)
        if node.op == 'DIV':
            if hasattr(node.right, 'value') and node.right.value == 0:
                self.errors.append(('DivisionByZero', 'Division by zero detected'))

    def analyze_Num(self, node):
        return 'number'

    def analyze_Var(self, node):
        if node.name not in self.symbols:
            self.errors.append(('UndefinedVariable', f'Variable "{node.name}" used before assignment'))

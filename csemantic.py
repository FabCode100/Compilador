class CSemanticError(Exception):
    pass


class CSemanticAnalyzer:
    def __init__(self, native_functions_db=None):
        # stack of scopes: each scope is a dict name -> (type, kind)
        self.scopes = []
        self.errors = []
        self.current_function = None
        # load native functions database (or use default)
        if native_functions_db is None:
            import json
            import os
            try:
                db_path = os.path.join(os.path.dirname(__file__), 'native_functions.json')
                with open(db_path, 'r') as f:
                    native_functions_db = json.load(f)
            except Exception:
                native_functions_db = {}
        self.native_functions_db = native_functions_db

    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        self.scopes.pop()

    def declare(self, name, typ, kind, line=None):
        scope = self.scopes[-1]
        if name in scope:
            # if already present from initial pass, don't duplicate the error here
            return
        scope[name] = {'type': typ, 'kind': kind}

    def lookup(self, name):
        for s in reversed(self.scopes):
            if name in s:
                return s[name]
        return None

    def analyze(self, node):
        method = 'analyze_' + node.__class__.__name__
        fn = getattr(self, method, self.generic)
        return fn(node)

    def generic(self, node):
        # descend attributes
        for k, v in vars(node).items():
            if isinstance(v, list):
                for item in v:
                    if hasattr(item, '__class__'):
                        self.analyze(item)
            elif hasattr(v, '__class__'):
                self.analyze(v)

    def analyze_Program(self, node):
        # global scope
        self.push_scope()

        # if includes present, register known native functions from standard headers
        if hasattr(node, 'includes') and node.includes:
            import re
            for inc in node.includes:
                # inc might look like '#include <stdio.h>' or '#include "file.h"'
                m = re.search(r'<([^>]+)>|"([^"]+)"', inc)
                if m:
                    header = m.group(1) or m.group(2)
                    # normalize
                    header = header.strip()
                    if header in self.native_functions_db:
                        for fn in self.native_functions_db[header]:
                            # declare as function in global scope
                            self.declare(fn, 'native', 'function')

        for d in node.decls:
            if d.__class__.__name__ == 'VarDecl':
                # pre-declare globals
                if d.name not in self.scopes[-1]:
                    self.declare(d.name, d.vtype, 'variable')
            elif d.__class__.__name__ == 'FuncDecl':
                if d.name not in self.scopes[-1]:
                    self.declare(d.name, d.rettype, 'function')
        # now analyze bodies
        for d in node.decls:
            self.analyze(d)
        self.pop_scope()

    def analyze_FuncDecl(self, node):
        self.current_function = node
        self.push_scope()
        for p in node.params:
            self.declare(p.name, p.vtype, 'parameter')
        self.analyze(node.body)
        self.pop_scope()
        self.current_function = None

    def analyze_VarDecl(self, node):
        # declaration in current scope
        # if already declared in this scope (e.g. by pre-pass), skip redeclaration
        if node.name not in self.scopes[-1]:
            self.declare(node.name, node.vtype, 'variable')
        if node.init is not None:
            self.analyze(node.init)

    def analyze_Compound(self, node):
        self.push_scope()
        for it in node.items:
            self.analyze(it)
        self.pop_scope()

    def analyze_Return(self, node):
        if node.expr is not None:
            self.analyze(node.expr)
            # check type vs current_function.rettype (simple)
            if self.current_function and hasattr(node.expr, 'value'):
                # constant literal; skip deep checks for now
                pass

    def analyze_If(self, node):
        self.analyze(node.cond)
        self.analyze(node.then)
        if node.otherwise:
            self.analyze(node.otherwise)

    def analyze_While(self, node):
        self.analyze(node.cond)
        self.analyze(node.body)

    def analyze_ExprStmt(self, node):
        if node.expr:
            self.analyze(node.expr)

    def analyze_Assignment(self, node):
        # left must be Var or something addressable
        if node.left.__class__.__name__ == 'Var':
            info = self.lookup(node.left.name)
            if info is None:
                self.errors.append(('Undeclared', f'Variable {node.left.name} used before declaration'))
        else:
            # could be more complex; skip
            pass
        self.analyze(node.right)

    def analyze_Binary(self, node):
        self.analyze(node.left)
        self.analyze(node.right)

    def analyze_Unary(self, node):
        self.analyze(node.expr)

    def analyze_Call(self, node):
        info = self.lookup(node.name)
        if info is None:
            self.errors.append(('UndeclaredFunction', f'Function {node.name} called but not declared'))
        for a in node.args:
            self.analyze(a)

    def analyze_Var(self, node):
        info = self.lookup(node.name)
        if info is None:
            self.errors.append(('Undeclared', f'Variable {node.name} used before declaration'))

    def analyze_Const(self, node):
        return

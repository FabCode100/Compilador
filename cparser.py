from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Node:
    pass


@dataclass
class Program(Node):
    decls: List[Node]
    includes: List[str] = None


@dataclass
class FuncDecl(Node):
    rettype: str
    name: str
    params: List['VarDecl']
    body: 'Compound'


@dataclass
class VarDecl(Node):
    vtype: str
    name: str
    init: Optional['Expr'] = None


@dataclass
class Compound(Node):
    items: List[Node]


@dataclass
class Return(Node):
    expr: Optional['Expr']


@dataclass
class If(Node):
    cond: 'Expr'
    then: Node
    otherwise: Optional[Node]


@dataclass
class While(Node):
    cond: 'Expr'
    body: Node


@dataclass
class ExprStmt(Node):
    expr: Optional['Expr']


@dataclass
class Assignment(Node):
    left: 'Expr'
    right: 'Expr'


@dataclass
class Binary(Node):
    op: str
    left: 'Expr'
    right: 'Expr'


@dataclass
class Unary(Node):
    op: str
    expr: 'Expr'


@dataclass
class Call(Node):
    name: str
    args: List['Expr']


@dataclass
class Var(Node):
    name: str


@dataclass
class Const(Node):
    value: str


Expr = Node


class ParseError(Exception):
    pass


class CParser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        t = self.peek()
        self.pos += 1
        return t

    def accept(self, ttype, value=None):
        tok = self.peek()
        if tok and tok.type == ttype and (value is None or tok.value == value):
            return self.advance()
        return None

    def expect(self, ttype, value=None):
        tok = self.accept(ttype, value)
        if not tok:
            raise ParseError(f'Expected {ttype} {value or ""} but got {self.peek()}')
        return tok

    def parse(self):
        decls = []
        includes = []
        while self.peek() is not None:
            # collect preprocessor directives (includes)
            if self.peek().type == 'PREPROCESSOR':
                includes.append(self.advance().value)
                continue
            d = self.external_decl()
            # external_decl may return a single node or a list of nodes
            if isinstance(d, list):
                decls.extend(d)
            else:
                decls.append(d)
        return Program(decls, includes)

    def external_decl(self):
        # simple: type ID (params)?
        t = self.expect('KEYWORD')
        typ = t.value
        name_tok = self.expect('ID')
        name = name_tok.value
        if self.accept('LPAREN'):
            # params
            params = []
            if not self.accept('RPAREN'):
                while True:
                    ptype = self.expect('KEYWORD').value
                    pname = self.expect('ID').value
                    params.append(VarDecl(ptype, pname))
                    if self.accept('COMMA'):
                        continue
                    self.expect('RPAREN')
                    break
            # body
            body = self.compound()
            return FuncDecl(typ, name, params, body)
        else:
            # variable declaration (maybe multiple)
            decls = []
            # first declarator already parsed: name
            init = None
            if self.accept('ASSIGN'):
                init = self.expression()
            decls.append(VarDecl(typ, name, init))

            # more declarators separated by commas
            while self.accept('COMMA'):
                next_name = self.expect('ID').value
                next_init = None
                if self.accept('ASSIGN'):
                    next_init = self.expression()
                decls.append(VarDecl(typ, next_name, next_init))

            self.expect('SEMI')
            # return list if multiple, else single node
            if len(decls) == 1:
                return decls[0]
            return decls

    def compound(self):
        self.expect('LBRACE')
        items = []
        while not self.accept('RBRACE'):
            if self.peek() is None:
                raise ParseError('Unclosed brace')
            stmt = self.statement()
            if isinstance(stmt, list):
                items.extend(stmt)
            else:
                items.append(stmt)
        return Compound(items)

    def statement(self):
        tok = self.peek()
        if tok.type == 'KEYWORD' and tok.value in ('int', 'float', 'double', 'char', 'void', 'long', 'short', 'boolean', 'String'):
            # declaration
            typ = self.advance().value
            # parse first declarator
            decls = []
            name = self.expect('ID').value
            init = None
            if self.accept('ASSIGN'):
                init = self.expression()
            decls.append(VarDecl(typ, name, init))

            # parse additional declarators separated by commas
            while self.accept('COMMA'):
                next_name = self.expect('ID').value
                next_init = None
                if self.accept('ASSIGN'):
                    next_init = self.expression()
                decls.append(VarDecl(typ, next_name, next_init))

            self.expect('SEMI')
            if len(decls) == 1:
                return decls[0]
            return decls
        if tok.type == 'KEYWORD' and tok.value == 'return':
            self.advance()
            if self.peek().type != 'SEMI':
                expr = self.expression()
            else:
                expr = None
            self.expect('SEMI')
            return Return(expr)
        if tok.type == 'KEYWORD' and tok.value == 'if':
            self.advance()
            self.expect('LPAREN')
            cond = self.expression()
            self.expect('RPAREN')
            then = self.statement()
            otherwise = None
            if self.peek() and self.peek().type == 'KEYWORD' and self.peek().value == 'else':
                self.advance()
                otherwise = self.statement()
            return If(cond, then, otherwise)
        if tok.type == 'KEYWORD' and tok.value == 'while':
            self.advance()
            self.expect('LPAREN')
            cond = self.expression()
            self.expect('RPAREN')
            body = self.statement()
            return While(cond, body)
        if tok.type == 'LBRACE':
            return self.compound()
        # expression or expression stmt
        expr = self.expression()
        if self.accept('SEMI'):
            return ExprStmt(expr)
        # if not semicolon, error
        raise ParseError('Expected semicolon after expression')

    # expression parser: precedence climbing
    def expression(self):
        return self._assign()

    def _assign(self):
        left = self._logical_or()
        if self.accept('ASSIGN'):
            right = self._assign()
            return Assignment(left, right)
        return left

    def _logical_or(self):
        node = self._logical_and()
        while self.accept('OP') and self.tokens[self.pos-1].value == '||':
            op = '||'
            right = self._logical_and()
            node = Binary(op, node, right)
        return node

    def _logical_and(self):
        node = self._equality()
        while self.accept('OP') and self.tokens[self.pos-1].value == '&&':
            op = '&&'
            right = self._equality()
            node = Binary(op, node, right)
        return node

    def _equality(self):
        node = self._relational()
        while True:
            if self.accept('OP') and self.tokens[self.pos-1].value in ('==', '!='):
                op = self.tokens[self.pos-1].value
                right = self._relational()
                node = Binary(op, node, right)
            else:
                break
        return node

    def _relational(self):
        node = self._add()
        while True:
            if self.accept('LT'):
                op = '<'
                right = self._add()
                node = Binary(op, node, right)
            elif self.accept('GT'):
                op = '>'
                right = self._add()
                node = Binary(op, node, right)
            else:
                break
        return node

    def _add(self):
        node = self._mul()
        while True:
            if self.accept('PLUS'):
                op = '+'
                right = self._mul()
                node = Binary(op, node, right)
            elif self.accept('MINUS'):
                op = '-'
                right = self._mul()
                node = Binary(op, node, right)
            else:
                break
        return node

    def _mul(self):
        node = self._unary()
        while True:
            if self.accept('MUL'):
                op = '*'
                right = self._unary()
                node = Binary(op, node, right)
            elif self.accept('DIV'):
                op = '/'
                right = self._unary()
                node = Binary(op, node, right)
            else:
                break
        return node

    def _unary(self):
        if self.accept('PLUS'):
            return Unary('+', self._unary())
        if self.accept('MINUS'):
            return Unary('-', self._unary())
        if self.accept('OP') and self.tokens[self.pos-1].value == '!':
            return Unary('!', self._unary())
        return self._primary()

    def _primary(self):
        tok = self.peek()
        if tok is None:
            raise ParseError('Unexpected EOF in expression')
        if tok.type == 'NUMBER' or tok.type == 'STRING' or tok.type == 'CHAR':
            self.advance()
            return Const(tok.value)
        if tok.type == 'ID':
            name = self.advance().value
            if self.accept('LPAREN'):
                args = []
                if not self.accept('RPAREN'):
                    while True:
                        args.append(self.expression())
                        if self.accept('COMMA'):
                            continue
                        self.expect('RPAREN')
                        break
                return Call(name, args)
            return Var(name)
        if self.accept('LPAREN'):
            node = self.expression()
            self.expect('RPAREN')
            return node
        raise ParseError(f'Unexpected token in primary: {tok}')


def ast_to_dict(node):
    """Recursively convert AST nodes (dataclasses) to plain dicts/lists for JSON display."""
    # primitives
    if node is None:
        return None
    if isinstance(node, (str, int, float)):
        return node

    # lists
    if isinstance(node, list):
        return [ast_to_dict(n) for n in node]

    # dataclass-like objects: produce a dict with _type and fields
    if hasattr(node, '__class__') and hasattr(node, '__dict__'):
        data = {}
        data['_type'] = node.__class__.__name__
        for k, v in vars(node).items():
            # skip private attrs
            if k.startswith('_'):
                continue
            data[k] = ast_to_dict(v)
        return data

    # fallback
    return repr(node)


def ast_to_tree(node, indent=0):
    """Pretty-print AST nodes as a readable tree string."""
    if node is None:
        return "  " * indent + "<None>\n"
    if isinstance(node, (str, int, float)):
        return "  " * indent + repr(node) + "\n"
    if isinstance(node, list):
        out = ""
        for n in node:
            out += ast_to_tree(n, indent)
        return out
    if hasattr(node, '__class__') and hasattr(node, '__dict__'):
        out = "  " * indent + f"{node.__class__.__name__}\n"
        for k, v in vars(node).items():
            if k.startswith('_'):
                continue
            out += "  " * (indent + 1) + f"{k}:\n"
            out += ast_to_tree(v, indent + 2)
        return out
    return "  " * indent + repr(node) + "\n"

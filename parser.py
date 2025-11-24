from dataclasses import dataclass
from typing import List

@dataclass
class ASTNode:
    pass


@dataclass
class Program(ASTNode):
    statements: List[ASTNode]


@dataclass
class Assign(ASTNode):
    name: str
    expr: ASTNode


@dataclass
class Print(ASTNode):
    expr: ASTNode


@dataclass
class BinOp(ASTNode):
    left: ASTNode
    op: str
    right: ASTNode


@dataclass
class Num(ASTNode):
    value: object


@dataclass
class Var(ASTNode):
    name: str


class ParserError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = list(tokens)
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        tok = self.peek()
        self.pos += 1
        return tok

    def expect(self, ttype):
        tok = self.peek()
        if tok is None or tok.type != ttype:
            raise ParserError(f'Expected {ttype} but got {tok}')
        return self.advance()

    def parse(self):
        stmts = []
        while self.peek() is not None:
            # allow stray newlines by ignoring None
            stmts.append(self.statement())
        return Program(stmts)

    def statement(self):
        tok = self.peek()
        if tok.type == 'ID':
            # assignment
            name = tok.value
            self.advance()
            self.expect('ASSIGN')
            expr = self.expr()
            self.expect('SEMI')
            return Assign(name, expr)
        elif tok.type == 'PRINT':
            self.advance()
            expr = self.expr()
            self.expect('SEMI')
            return Print(expr)
        else:
            raise ParserError(f'Unexpected token {tok}')

    def expr(self):
        node = self.term()
        while True:
            tok = self.peek()
            if tok and tok.type in ('PLUS', 'MINUS'):
                op = self.advance().type
                right = self.term()
                node = BinOp(node, op, right)
            else:
                break
        return node

    def term(self):
        node = self.factor()
        while True:
            tok = self.peek()
            if tok and tok.type in ('MUL', 'DIV'):
                op = self.advance().type
                right = self.factor()
                node = BinOp(node, op, right)
            else:
                break
        return node

    def factor(self):
        tok = self.peek()
        if tok is None:
            raise ParserError('Unexpected end')
        if tok.type == 'NUMBER':
            self.advance()
            return Num(tok.value)
        elif tok.type == 'ID':
            self.advance()
            return Var(tok.value)
        elif tok.type == 'LPAREN':
            self.advance()
            node = self.expr()
            self.expect('RPAREN')
            return node
        else:
            raise ParserError(f'Unexpected token in factor: {tok}')

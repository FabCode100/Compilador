import re
from collections import namedtuple

Token = namedtuple('Token', ['type', 'value', 'line', 'col'])

# Keywords common to C and Java (not exhaustive)
KEYWORDS = {
    'int', 'float', 'double', 'char', 'void', 'if', 'else', 'while', 'for', 'return',
    'class', 'public', 'private', 'protected', 'static', 'new', 'switch', 'case',
    'break', 'continue', 'String', 'long', 'short', 'unsigned', 'signed', 'const',
    'volatile', 'boolean', 'true', 'false', 'import', 'package', 'this', 'super',
    'extends', 'implements', 'final', 'abstract', 'interface', 'native', 'synchronized'
}

TYPE_KEYWORDS = {'int', 'float', 'double', 'char', 'void', 'long', 'short', 'byte', 'boolean', 'String'}

# Ordered token patterns (longer/more specific first)
TOKEN_SPEC = [
    ('PREPROCESSOR', r'^[ \t]*#[^\n]*'),
    ('COMMENT_ML',   r'/\*[\s\S]*?\*/'),
    ('COMMENT_SL',   r'//[^\n]*'),
    ('STRING',       r'"(\\.|[^"\\])*"'),
    ('CHAR',         r"'(\\.|[^'\\])'"),
    ('HEX',          r'0[xX][0-9a-fA-F]+'),
    ('FLOAT',        r'\d+\.\d*([eE][+-]?\d+)?'),
    ('NUMBER',       r'\d+([eE][+-]?\d+)?'),
    ('ID',           r'[A-Za-z_]\w*'),
    ('OP',           r'>>=|<<=|==|!=|<=|>=|\+\+|--|->|&&|\|\||<<|>>|\+=|-=|\*=|/=|%=|&=|\|=|\^=|&|\||\^|!'),
    # single-character operators and punctuators
    ('ASSIGN',       r'='),
    ('SEMI',         r';'),
    ('COMMA',        r','),
    ('LPAREN',       r'\('),
    ('RPAREN',       r'\)'),
    ('LBRACE',       r'\{'),
    ('RBRACE',       r'\}'),
    ('LBRACK',       r'\['),
    ('RBRACK',       r'\]'),
    ('LT',           r'<'),
    ('GT',           r'>'),
    ('PLUS',         r'\+'),
    ('MINUS',        r'-'),
    ('MUL',          r'\*'),
    ('DIV',          r'/'),
    ('MOD',          r'%'),
    ('DOT',          r'\.'),
    ('COLON',        r':'),
    ('QUESTION',     r'\?'),
    ('SKIP',         r'[ \t]+'),
    ('NEWLINE',      r'\r?\n'),
    ('MISMATCH',     r'.'),
]

MASTER_RE = re.compile('|'.join('(?P<%s>%s)' % pair for pair in TOKEN_SPEC), re.MULTILINE)

def tokenize(code):
    """Tokeniza código C/Java e retorna um gerador de Tokens.

    Cada token é `Token(type, value, line, col)`.
    """
    line_num = 1
    line_start = 0
    for mo in MASTER_RE.finditer(code):
        kind = mo.lastgroup
        value = mo.group()
        col = mo.start() - line_start + 1

        if kind == 'NEWLINE':
            line_num += 1
            line_start = mo.end()
            continue
        if kind == 'SKIP':
            continue

        if kind == 'ID':
            if value == 'print':
                yield Token('PRINT', value, line_num, col)
            elif value in KEYWORDS:
                yield Token('KEYWORD', value, line_num, col)
            else:
                yield Token('ID', value, line_num, col)
            continue

        if kind == 'NUMBER' or kind == 'HEX' or kind == 'FLOAT':
            # keep numeric value as string or numeric? keep original string for symbol table
            yield Token('NUMBER', value, line_num, col)
            continue

        if kind == 'COMMENT_SL':
            # skip single-line comment
            continue

        if kind == 'COMMENT_ML':
            # update line count for multiline comments
            n = value.count('\n')
            if n:
                line_num += n
                last_npos = value.rfind('\n')
                line_start = mo.start() + last_npos + 1
            continue

        if kind == 'PREPROCESSOR':
            yield Token('PREPROCESSOR', value.strip(), line_num, col)
            continue

        if kind == 'STRING':
            yield Token('STRING', value, line_num, col)
            continue

        if kind == 'CHAR':
            yield Token('CHAR', value, line_num, col)
            continue

        if kind == 'MISMATCH':
            raise SyntaxError(f'Unexpected char {value!r} at {line_num}:{col}')

        # operators and punctuation
        if kind == 'OP':
            yield Token('OP', value, line_num, col)
            continue

        # single-character tokens
        yield Token(kind, value, line_num, col)

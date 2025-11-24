from lexer import tokenize
from cparser import CParser, VarDecl, Program


def parse_src(src):
    toks = list(tokenize(src))
    p = CParser(toks)
    return p.parse()


def test_global_multiple_decls():
    src = 'int a = 1, b, c = 3;'
    prog = parse_src(src)
    # top-level decls should include three VarDecls
    names = [d.name for d in prog.decls if isinstance(d, VarDecl)]
    assert 'a' in names and 'b' in names and 'c' in names


def test_local_multiple_decls():
    src = 'int main() { int x = 2, y, z = 5; return 0; }'
    prog = parse_src(src)
    # find the function and check its body contains three VarDecls
    funs = [d for d in prog.decls if hasattr(d, 'name') and d.name == 'main']
    assert funs, 'main not found'
    body_items = funs[0].body.items
    vars_found = [n for n in body_items if isinstance(n, VarDecl)]
    names = [v.name for v in vars_found]
    assert set(names) == {'x', 'y', 'z'}

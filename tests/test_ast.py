from lexer import tokenize
from cparser import CParser, ast_to_dict


def parse_and_dict(src):
    toks = list(tokenize(src))
    p = CParser(toks)
    ast = p.parse()
    return ast, ast_to_dict(ast)


def test_ast_to_dict_basic():
    src = 'int foo() { return 1; }'
    ast, data = parse_and_dict(src)
    assert isinstance(data, dict)
    assert data.get('_type') == 'Program'
    # Program.decls should exist
    assert 'decls' in data
    # first decl should be a FuncDecl
    first = data['decls'][0]
    assert first['_type'] == 'FuncDecl'
    assert first['name'] == 'foo'


def test_ast_with_var_decls():
    src = 'int main(){ int a=1, b; return 0; }'
    ast, data = parse_and_dict(src)
    decls = data['decls']
    # func main should be present
    funcs = [d for d in decls if d['_type']=='FuncDecl' and d['name']=='main']
    assert funcs, 'main not found'
    body = funcs[0]['body']
    # body should include items and some VarDecls
    items = body.get('items', [])
    var_names = [i['name'] for i in items if i['_type']=='VarDecl']
    assert set(var_names) >= {'a','b'}

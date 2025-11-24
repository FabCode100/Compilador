from lexer import tokenize


def tokens_list(src):
    return [(t.type, t.value) for t in tokenize(src)]


def test_ampersand_and_andand():
    src = 'x & y && z'
    toks = tokens_list(src)
    assert ('ID','x') in toks
    assert ('OP','&') in toks
    assert ('OP','&&') in toks
    assert ('ID','y') in toks


def test_pipe_caret_not():
    src = 'a | b || c ^ d !e'
    toks = tokens_list(src)
    # check presence
    assert ('OP','|') in toks
    assert ('OP','||') in toks
    assert ('OP','^') in toks
    assert ('OP','!') in toks

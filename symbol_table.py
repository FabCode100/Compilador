from collections import OrderedDict

class SymbolTableBuilder:
    def __init__(self):
        self.symbols = OrderedDict()

    def build(self, tokens):
        """Constrói uma tabela de símbolos simples a partir da lista de tokens.

        Heurística:
        - Sequência [modifiers]* type ID (',' ID)* [= ...] ';' => variáveis
        - type ID '(' => função
        - Modifiers: public/private/protected/static/final/const/volatile/native
        """
        modifiers = {'public', 'private', 'protected', 'static', 'final', 'const', 'volatile', 'native', 'synchronized', 'transient'}
        types = {'int', 'float', 'double', 'char', 'void', 'long', 'short', 'byte', 'boolean', 'String'}

        i = 0
        n = len(tokens)
        while i < n:
            t = tokens[i]
            # skip modifiers
            if t.type == 'KEYWORD' and t.value in modifiers:
                i += 1
                continue

            # detect declarations: KEYWORD type
            if t.type == 'KEYWORD' and t.value in types:
                typ = t.value
                j = i + 1
                # skip pointer stars (token can be 'MUL' or OP with value '*')
                while j < n and ((tokens[j].type == 'OP' and tokens[j].value == '*') or tokens[j].type == 'MUL'):
                    j += 1
                # now expect identifiers or function
                if j < n and tokens[j].type == 'ID':
                    # first identifier
                    while True:
                        name_tok = tokens[j]
                        # determine kind: function if next token is LPAREN
                        kind = 'variable'
                        if j + 1 < n and tokens[j+1].type == 'LPAREN':
                            kind = 'function'
                        self.symbols[name_tok.value] = {
                            'type': typ,
                            'kind': kind,
                            'line': name_tok.line,
                            'col': name_tok.col,
                        }

                        # advance j to next declarator or end
                        j += 1
                        # skip array brackets or pointers after name
                        while j < n and (
                            (tokens[j].type in ('LBRACK', 'RBRACK')) or
                            (tokens[j].type == 'OP' and tokens[j].value == '*') or
                            tokens[j].type == 'MUL'
                        ):
                            j += 1

                        # if initializer '=' skip until ',' or ';'
                        if j < n and tokens[j].type == 'ASSIGN':
                            # skip expression until comma or semicolon or closing paren
                            j += 1
                            depth = 0
                            while j < n and not (tokens[j].type in ('COMMA', 'SEMI') and depth == 0):
                                if tokens[j].type == 'LPAREN':
                                    depth += 1
                                elif tokens[j].type == 'RPAREN':
                                    depth -= 1
                                j += 1

                        if j < n and tokens[j].type == 'COMMA':
                            j += 1
                            # continue loop to read next identifier
                            if j < n and tokens[j].type == 'ID':
                                continue
                            else:
                                break
                        else:
                            # reached end of declaration (semicolon or function args)
                            break

                i = j
                continue

            i += 1

        return self.symbols

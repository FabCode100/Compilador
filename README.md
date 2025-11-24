# Analisador Lexico • Sintatico • Semantico (C / Java subset) ⚙️

Bem-vindo ao Analisador — uma ferramenta educativa e prática para análise léxica, sintática e semântica de um subconjunto de C e Java, com uma interface interativa em Streamlit.

Este projeto foi pensado para ser leve, extensível e fácil de entender: ideal para estudantes, instrutores e desenvolvedores que querem experimentar com compiladores e análise estática.

---

✨ Destaques
- Analisador léxico com suporte a comentários, strings, números, pre-processador e 30+ tipos de tokens.
- Parser recursivo-descendente que gera AST (Program, FuncDecl, VarDecl, Compound, If, While, Return, Expr, Call, etc.).
- Analisador semântico com verificação de escopos, declarações, parâmetros e banco de funções nativas (ex.: printf).
- UI moderna com Streamlit para carregar arquivos, ver tokens, tabela de símbolos, árvore sintática (JSON + legível), erros semânticos e editar banco de funções nativas.
- Testes simples e fáceis de estender (estão em `tests/`).

---

📦 Estrutura principal do repositório

```
Analisador/
├─ app.py                # Streamlit UI (entrada, análise, exibição)
├─ lexer.py              # Tokenizador / analisador léxico
├─ cparser.py            # Parser recursivo-descendente + helpers AST
├─ csemantic.py          # Analisador semântico com escopos e db nativa
├─ symbol_table.py       # Heurística simples para construir tabela de símbolos
├─ interpreter.py        # Interpreter para linguagem toy (execução básica)
├─ native_functions.json # Banco editável de funções nativas por header
├─ tests/                # Testes unitários (lexer, parser, AST)
└─ README.md             # Este arquivo
```

---

💡 Conceitos suportados (subconjunto)

- Declarações de variáveis (com múltiplos declaradores: `int a, b = 2;`).
- Definição de funções com parâmetros e corpo: `int main() { ... }`.
- Expressões (aritméticas, lógicas e comparações), atribuições e chamadas de função.
- Estruturas de controle: `if`, `else`, `while`.
- Comentários: `// ...` e `/* ... */`.
- Includes `#include <stdio.h>` são detectados e mapeados para funções nativas via `native_functions.json`.

---

🚀 Rápido: como executar a aplicação (Windows / PowerShell)

1) Criar e ativar ambiente (recomendado):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Instalar dependências (Streamlit):

```powershell
pip install -r requirements.txt
# ou: pip install streamlit
```

3) Rodar a aplicação:

```powershell
cd c:\Users\labuj\Downloads\Analisador
streamlit run app.py
```

Abra o navegador onde o Streamlit abrirá para interagir com a interface.

---

🔍 O que o UI oferece

- Seletor de modo: Toy / C/Java / Auto
- Campo de edição de código - com exemplos embutidos
- Upload de arquivo (.c, .java, .txt) para análise
- Exibição de tokens (detalhes e contagem por tipo)
- Tabela de símbolos heurística
- Árvore sintática gerada (JSON + legível em árvore)
- Erros semânticos e lista de avisos
- Editor da base de *native functions* (ex.: adicionar `printf` a stdio.h)

---

🧪 Testes

Existem testes simples localizados em `tests/`. Se você não tiver pytest instalado, execute diretamente as funções de teste com o Python, ou instale pytest:

Instalar e rodar com pytest:

```powershell
pip install pytest
pytest -q
```

Ou rodar os módulos de teste diretamente (fallback):

```powershell
python -c "from tests.test_lexer import test_ampersand_and_andand; test_ampersand_and_andand(); print('lexer ok')"
```

---

🛠️ Desenvolvimento e extensão

- O projeto foi feito para ser simples de estender. Algumas sugestões:
  - Adicionar suporte a mais operadores (bitwise, shift, etc.) no parser
  - Expandir a análise semântica (tipagem, checagem de retorno, coercões)
  - Gerar IR simples ou suportar compilação/transpiração para outra linguagem
  - Plotar árvore sintática com Graphviz/D3 para visualização gráfica

📁 Dicas úteis de código
- `lexer.py` -> Adicione padrões em `TOKEN_SPEC` quando precisar suportar novos tokens.
- `cparser.py` -> Implementa AST com dataclasses — adicione nós novos com cuidado e atente-se ao pré-pass.
- `csemantic.py` -> Use `declare`, `lookup` e `push_scope/pop_scope` para gerenciar escopos.

---

👥 Contribuições e padrão de PR

- Faça um fork do repositório.
- Crie uma branch com a feature/bugfix.
- Abra um PR com descrição clara, testes e exemplos.

Sugestões de tópicos para PRs:
- Cobertura de testes (parser edge cases, semantic rules)
- Integração com CI (GitHub Actions) para rodar testes automaticamente
- Melhor UX no Streamlit (realce do código com seleção de nó AST)

---

📜 Licença

Este projeto é fornecido sob a licença MIT — sinta-se livre para estudar, modificar e redistribuir.

---

Se quiser, eu posso:
- Gerar um README em inglês também;
- Criar um badge/CI (ex.: GitHub Actions) para rodar os testes automaticamente;
- Adicionar imagens, GIFs e um pequeno tour da UI.

Quer que eu adicione badges e configurações CI agora? 😄
# Analisador (exemplo)

Projeto de exemplo com analisador léxico, sintático e semântico e frontend em Streamlit.

Como rodar:

1. Instale dependências (recomenda-se usar um virtualenv):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

2. Rode o app Streamlit:

```powershell
streamlit run app.py
```

Descrição rápida:
- `lexer.py`: tokenizador simples
- `parser.py`: parser recursivo-descendente que gera uma AST
- `semantic.py`: analisador semântico (verifica variáveis não declaradas, erros simples)
- `interpreter.py`: executa a AST e produz saída
- `app.py`: frontend em Streamlit para testar e visualizar resultados
- `symbol_table.py`: constrói uma tabela de símbolos simples a partir dos tokens (detecção de variáveis e funções declaradas)

Linguagem de exemplo suporta atribuições `id = expr;` e `print expr;`.

Comentários suportados:
- `# comentário` (estilo script)
- `// comentário` (linha única, estilo C/Java)
- `/* comentário */` (comentário multilinha, estilo C/Java)

Leitura de arquivos:
- O frontend aceita upload de arquivos `.c`, `.java` ou `.txt` e carrega o conteúdo no editor.

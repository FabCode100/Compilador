# -*- coding: utf-8 -*-
import streamlit as st
import json
import os
from collections import Counter
from lexer import tokenize
from cparser import CParser, ast_to_dict, ast_to_tree
from csemantic import CSemanticAnalyzer
from symbol_table import SymbolTableBuilder

# Configurar pagina
st.set_page_config(page_title="Analisador Lexico, Sintatico e Semantico", layout="wide")

# Carregar native functions
@st.cache_data
def load_native_functions():
    with open('native_functions.json', 'r', encoding='utf-8') as f:
        return json.load(f)

native_functions_db = load_native_functions()

# Sidebar
st.sidebar.title("Configuracao")
mode = st.sidebar.radio("Modo de Analise", ["Toy", "C/Java", "Auto"])

# Editor de funcoes nativas
st.sidebar.markdown("---")
st.sidebar.subheader("Editor de Funcoes Nativas")
if st.sidebar.checkbox("Editar Database"):
    with st.sidebar.form("edit_native_form"):
        header_name = st.text_input("Nome do Header (ex: stdio.h)")
        func_name = st.text_input("Nome da Funcao")
        action = st.radio("Acao", ["Adicionar", "Remover"])
        
        if st.form_submit_button("Aplicar"):
            if header_name and func_name:
                if action == "Adicionar":
                    if header_name not in native_functions_db:
                        native_functions_db[header_name] = []
                    if func_name not in native_functions_db[header_name]:
                        native_functions_db[header_name].append(func_name)
                        st.success(f"Adicionado: {func_name} em {header_name}")
                elif action == "Remover":
                    if header_name in native_functions_db and func_name in native_functions_db[header_name]:
                        native_functions_db[header_name].remove(func_name)
                        st.success(f"Removido: {func_name} de {header_name}")
                
                # Salvar
                with open('native_functions.json', 'w', encoding='utf-8') as f:
                    json.dump(native_functions_db, f, indent=2, ensure_ascii=False)

# Area principal
st.title("Analisador Lexico, Sintatico e Semantico")

# Abas
tab1, tab2, tab3, tab4 = st.tabs(["Analisador", "Database", "Info", "Exemplos"])

with tab1:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Entrada")
        
        # Opcoes de entrada
        input_option = st.radio("Tipo de Entrada", ["Texto", "Arquivo"])
        
        if input_option == "Arquivo":
            uploaded_file = st.file_uploader("Escolha um arquivo", type=["c", "java", "txt", "py"])
            if uploaded_file:
                try:
                    code = uploaded_file.getvalue().decode('utf-8')
                except:
                    code = uploaded_file.getvalue().decode('latin-1')
                st.text_area("Codigo carregado:", code, height=400, disabled=True)
        else:
            # Codigo padrao em C
            default_code = """#include <stdio.h>

int main() {
    int x = 10;
    printf("Valor: %d\\n", x);
    return 0;
}"""
            code = st.text_area("Digite seu codigo:", default_code, height=400)
    
    with col2:
        st.subheader("Resultados da Analise")
        
        if st.button("Analisar", key="analyze_btn"):
            if not code.strip():
                st.error("Por favor, insira codigo para analisar!")
            else:
                # Tokenizacao
                tokens = list(tokenize(code))
                
                # Contagem de tokens
                token_counts = Counter(t.type for t in tokens)
                
                st.write("**Tokens encontrados:**", len(tokens))
                with st.expander("Ver detalhes dos tokens"):
                    for token in tokens[:50]:  # Mostrar primeiros 50
                        st.write(f"`{token.type}`: {repr(token.value)}")
                    if len(tokens) > 50:
                        st.info(f"... e {len(tokens) - 50} tokens mais")
                
                st.write("**Contagem por tipo:**")
                st.bar_chart(dict(sorted(token_counts.items(), key=lambda x: x[1], reverse=True)))
                
                # Analise sintatica
                parser = CParser(tokens)
                ast = parser.parse()
                
                if ast:
                    st.success("Analise sintatica: OK")

                    # Display AST
                    with st.expander("Exibir arvore sintatica (JSON)"):
                        try:
                            ast_json = ast_to_dict(ast)
                            st.json(ast_json)
                        except Exception as e:
                            st.error(f"Erro ao serializar AST: {e}")

                    with st.expander("Exibir arvore sintatica (legivel)"):
                        try:
                            tree = ast_to_tree(ast)
                            st.code(tree, language='text')
                        except Exception as e:
                            st.error(f"Erro ao renderizar arvore: {e}")
                    
                    # Simbolos
                    symbols = SymbolTableBuilder().build(tokens)
                    st.write(f"**Simbolos encontrados:** {len(symbols)}")
                    with st.expander("Ver tabela de simbolos"):
                        for name, info in symbols.items():
                            st.write(f"- `{name}` ({info['type']}): {info['kind']}")
                    
                    # Analise semantica
                    semantic_analyzer = CSemanticAnalyzer(native_functions_db)
                    errors = semantic_analyzer.analyze(ast)
                    
                    if errors:
                        st.error(f"Erros semanticos encontrados: {len(errors)}")
                        for error in errors:
                            st.write(f"- {error}")
                    else:
                        st.success("Nenhum erro semantico!")
                else:
                    st.error("Erro na analise sintatica!")

with tab2:
    st.subheader("Database de Funcoes Nativas")
    
    db_view = st.selectbox("Selecione um header", list(native_functions_db.keys()))
    if db_view:
        funcs = native_functions_db[db_view]
        st.write(f"**{db_view}** - {len(funcs)} funcoes:")
        st.write(", ".join(sorted(funcs)))

with tab3:
    st.markdown("""
    ### Sobre este analisador
    
    **Funcionalidades:**
    - Analise lexical: Tokenizacao com 30+ tipos de tokens
    - Analise sintatica: Parser recursivo para C/Java
    - Analise semantica: Verificacao de escopos e tipo
    - Database de funcoes nativas: stdio.h, stdlib.h, string.h, math.h, ctype.h, time.h
    
    **Linguagens suportadas:**
    - C (subset)
    - Java (subset)
    - Toy Language (para testes)
    
    **Recursos:**
    - Upload de arquivos
    - Editor de database de funcoes nativas
    - Contagem de tokens e simbolos
    - Deteccao de erros semanticos
    """)

with tab4:
    st.subheader("Exemplos de Codigo")
    
    examples = {
        "Hello World": """#include <stdio.h>

int main() {
    printf("Hello, World!\\n");
    return 0;
}""",
        "Calculo": """#include <stdio.h>

int soma(int a, int b) {
    return a + b;
}

int main() {
    int resultado = soma(5, 3);
    printf("Resultado: %d\\n", resultado);
    return 0;
}""",
        "Loop": """#include <stdio.h>

int main() {
    int i;
    for(i = 0; i < 10; i++) {
        printf("%d\\n", i);
    }
    return 0;
}"""
    }
    
    selected_example = st.selectbox("Escolha um exemplo:", list(examples.keys()))
    if selected_example:
        st.code(examples[selected_example], language="c")
        if st.button(f"Carregar exemplo: {selected_example}"):
            st.write(f"Copie o codigo acima para o campo de entrada na aba 'Analisador'")

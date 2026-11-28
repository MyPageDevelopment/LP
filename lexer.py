# =======================================================
# lexer.py - Analizador Léxico para el DSL (PLY Lex)
# =======================================================
# pyrefly: ignore [missing-import]
import ply.lex as lex

# Palabras reservadas del DSL
reservadas = {
    'fuente': 'FUENTE',
    'operador': 'OPERADOR',
    'tiempo_servicio': 'TIEMPO_SERVICIO',
    'replicas': 'REPLICAS',
    'sumidero': 'SUMIDERO',
    'conectar': 'CONECTAR',
    'a': 'A',
    'simular': 'SIMULAR'
}

# Lista de tokens reconocidos
tokens = [
    'IDENT',
    'NUMBER',
    'SEMICOLON'
] + list(reservadas.values())

# Tokens simples
t_SEMICOLON = r';'

# Ignoramos espacios y tabulaciones
t_ignore = ' \t\r'

# Comentarios de una sola línea: //
def t_COMMENT(t):
    r'//.*'
    pass

# Reconocer identificadores y palabras reservadas (insensible a mayúsculas/minúsculas)
def t_IDENT(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reservadas.get(t.value.lower(), 'IDENT')
    return t

# Reconocer números enteros
def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

# Rastrear números de línea
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)
    #El lexer cuenta las líneas: t.lexer.lineno
    #t.lexer.lineno es un contador que lleva el lexer. Parte en 1, y cada vez que el lexer encuentra un salto de línea (\n), le suma uno. Si encuentra varios seguidos (\n\n\n), suma 3, porque len(t.value) es la cantidad de saltos.
    #p.lineno(1) significa "¿en qué línea estaba la pieza 1 de esta regla?"

# Manejo de caracteres no reconocidos
def t_error(t):
    msg = f"[Error Léxico] Carácter inválido '{t.value[0]}' en la línea {t.lineno}"
    t.lexer.errores.append(msg)     # ¿qué método agrega a una lista? (míralo en p_error)
    #dentro de t_error, t es el token, y t.lexer es el lexer completo. Ahí vive la lista que creaste en el paso 1.
    print(msg)
    t.lexer.skip(1)

def construir_lexer():
    lexer = lex.lex()
    lexer.errores = []     # ¿con qué valor parte una lista vacía?
    return lexer

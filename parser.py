# =======================================================
# parser.py - Analizador Sintáctico para el DSL (PLY Yacc)
# =======================================================
# pyrefly: ignore [missing-import]
import ply.yacc as yacc                       # la parte de PLY que construye parsers
from lexer import tokens, construir_lexer     # la lista de tokens viene del lexer
from topology import Topologia, Nodo          # las clases donde se guarda el grafo

# Estado global durante el parseo
topologia_actual = None # los nodos y conexiones
errores_sintacticos = [] #guarda los errores sintácticos encontrados durante el parseo
#topologia_actual = None: todavía no existe una topología. Se crea más adelante en parsear() con Topologia() (parser.py).
#errores_sintacticos = []: es una colección que sí puede estar vacía al principio y crecer con append() (parser.py).



# Regla inicial: lista de sentencias
def p_program(p): #Toda función que empieza con p_ es una regla para PLY.
    '''program : statement_list''' #El texto entre '''...''' es la regla gramatical. PLY lo lee: no es un comentario.
    p[0] = topologia_actual
    #Esta regla dice: "un programa es una lista de sentencias". Cuando PLY termina de leer todo el programa, ejecuta p[0] = topologia_actual, que significa "el resultado de todo esto es la topología".
    #p[0] siempre es el resultado de la regla (lo de la izquierda), y p[1], p[2]... son las piezas de la derecha. Se ve mejor en una regla que está más abajo en su archivo:

def p_statement_list(p):
    '''statement_list : statement_list statement
                      | statement
                      | empty'''
    # Regla de agrupación: no ejecuta acciones

    #Las gramáticas no tienen for, así que usan recursión:
    #"Una lista de sentencias es una lista de sentencias más una sentencia"

def p_statement(p):
    '''statement : decl_fuente
                 | decl_operador
                 | decl_sumidero
                 | conexion
                 | simulacion'''
      # Regla de agrupación: no ejecuta acciones

# Regla auxiliar: punto y coma opcional
def p_opt_semicolon(p):
    '''opt_semicolon : SEMICOLON
                     | empty'''
    # Regla de agrupación: no ejecuta acciones
    

# Declaración de Fuente: FUENTE id [;]
def p_decl_fuente(p):
    '''decl_fuente : FUENTE IDENT opt_semicolon'''
    nodo = Nodo(nombre=p[2], tipo='FUENTE', linea=p.lineno(1))
    topologia_actual.agregar_nodo(nodo)

# Declaración de Operador con réplicas: OPERADOR id TIEMPO_SERVICIO n REPLICAS m [;]
def p_decl_operador_replicas(p):
    '''decl_operador : OPERADOR IDENT TIEMPO_SERVICIO NUMBER REPLICAS NUMBER opt_semicolon'''
    nodo = Nodo(nombre=p[2], tipo='OPERADOR', linea=p.lineno(1), tiempo_servicio=p[4], replicas=p[6])
    topologia_actual.agregar_nodo(nodo)

# Declaración de Operador simple (1 réplica por defecto): OPERADOR id TIEMPO_SERVICIO n [;]
def p_decl_operador_simple(p):
    '''decl_operador : OPERADOR IDENT TIEMPO_SERVICIO NUMBER opt_semicolon'''
    nodo = Nodo(nombre=p[2], tipo='OPERADOR', linea=p.lineno(1), tiempo_servicio=p[4], replicas=1)
    topologia_actual.agregar_nodo(nodo)

# Declaración de Sumidero: SUMIDERO id [;]
def p_decl_sumidero(p):
    '''decl_sumidero : SUMIDERO IDENT opt_semicolon'''
    nodo = Nodo(nombre=p[2], tipo='SUMIDERO', linea=p.lineno(1))
    topologia_actual.agregar_nodo(nodo)

# Conexión: CONECTAR id A id [;]
def p_conexion(p):
    '''conexion : CONECTAR IDENT A IDENT opt_semicolon'''
    #              p[1]    p[2] p[3] p[4]    p[5]
    topologia_actual.conectar(origen=p[2], destino=p[4], linea=p.lineno(1))

# Simulación: SIMULAR n [;]
def p_simulacion(p):
    '''simulacion : SIMULAR NUMBER opt_semicolon'''
    topologia_actual.eventos_a_simular = p[2]

def p_empty(p):
    '''empty :'''
      # Regla de agrupación: no ejecuta acciones

# Manejo de errores sintácticos
def p_error(p): #p_error, que se llama cuando algo no calza
    if p:
        msg = f"[Error Sintáctico] Token inesperado '{p.value}' en la línea {p.lineno}"
    else:
        msg = "[Error Sintáctico] Fin de archivo inesperado"
    errores_sintacticos.append(msg)
    print(msg)

def parsear(codigo_fuente):
    global topologia_actual, errores_sintacticos
    topologia_actual = Topologia()
    errores_sintacticos = []

    lexer = construir_lexer()
    parser = yacc.yacc(write_tables=False, debug=False)
    parser.parse(codigo_fuente, lexer=lexer)

    return topologia_actual, errores_sintacticos, lexer.errores

================================================================================
  TAREA SEMESTRAL: INTÉRPRETE DE TOPOLOGÍAS DE STREAM PROCESSING
  Asignatura : Lenguaje de Programación 
  Integrantes: Daniel Belozo, Renata Orozco, Mariajosé Baxmann (Grupo 9)
================================================================================

1. DESCRIPCIÓN GENERAL
--------------------------------------------------------------------------------
Este proyecto implementa un compilador e intérprete para un Lenguaje de Dominio
Específico (DSL) que permite modelar, validar y simular topologías de
procesamiento de flujos de datos en tiempo real (Stream Processing).

El sistema valida que la topología constituya un Grafo Dirigido Acíclico (DAG)
válido y simula el paso de tuplas/eventos a través de réplicas en paralelo
usando una política de balanceo de carga Round-Robin.


2. ESTRUCTURA DE ARCHIVOS
--------------------------------------------------------------------------------
  * lexer.py    : Analizador léxico (PLY Lex). Reconoce los tokens del lenguaje,
                  números de línea y omite comentarios y espacios en blanco.
  * parser.py   : Analizador sintáctico (PLY Yacc). Implementa la gramática formal
                  en formato BNF (LALR(1)) y construye la topología.
  * topology.py : Lógica del dominio: representación de nodos, validaciones
                  semánticas y estructurales del DAG (detección de ciclos por DFS,
                  alcanzabilidad) y motor de simulación Round-Robin.
  * main.py     : Punto de entrada (CLI). Coordina la lectura del archivo .dsl,
                  la compilación, la validación y el despliegue del reporte.
  * test.dsl    : Archivo de prueba con una topología de operadores replicados.
  * Makefile    : Automatizador de instalación, ejecución y limpieza.
  * Readme.txt  : Instrucciones y documentación del proyecto.


3. REQUISITOS E INSTALACIÓN
--------------------------------------------------------------------------------
El proyecto requiere Python 3.8 o superior y la biblioteca PLY (Python Lex-Yacc).

Instalación automática mediante Make:
    make install

Instalación manual con pip:
    pip install ply


4. MODO DE USO Y EJECUCIÓN
--------------------------------------------------------------------------------
Para ejecutar el caso de prueba incluido (test.dsl):

    Opción 1 (Usando Make):
        make run

    Opción 2 (Python directo):
        python main.py test.dsl

Para limpiar los archivos temporales y caché:
    make clean


5. SINTAXIS DEL DSL
--------------------------------------------------------------------------------
El lenguaje soporta las siguientes instrucciones:

  - Declarar Fuente:
      FUENTE <nombre_fuente>;

  - Declarar Operador (TIEMPO_SERVICIO obligatorio, REPLICAS opcional):
      OPERADOR <nombre> TIEMPO_SERVICIO <tiempo>;
      OPERADOR <nombre> TIEMPO_SERVICIO <tiempo> REPLICAS <cantidad>;

  - Declarar Sumidero:
      SUMIDERO <nombre_sumidero>;

  - Conectar Nodos:
      CONECTAR <origen> A <destino>;

  - Iniciar Simulación:
      SIMULAR <cantidad_eventos>;

6. ANÁLISIS LÉXICO: EXPRESIONES REGULARES
--------------------------------------------------------------------------------
El analizador léxico (lexer.py) está implementado con PLY Lex. Recibe el texto
del archivo .dsl y lo divide en tokens, que luego entrega al analizador
sintáctico uno por uno.

Tokens reconocidos:

  Token        Expresión regular            Reconoce
  -----------  ---------------------------  ----------------------------------
  NUMBER       \d+                          Números enteros positivos. Su
                                            valor se convierte a int.
  IDENT        [a-zA-Z_][a-zA-Z0-9_]*       Nombres de nodos (f1, op_2). Debe
                                            empezar con letra o "_"; después
                                            admite letras, dígitos y "_".
  SEMICOLON    ;                            Punto y coma, opcional al final de
                                            cada instrucción.

Palabras reservadas:
  FUENTE, OPERADOR, TIEMPO_SERVICIO, REPLICAS, SUMIDERO, CONECTAR, A, SIMULAR

  No distinguen mayúsculas de minúsculas: "fuente" y "FUENTE" son la misma
  palabra. No tienen una ER propia: primero se reconocen con la ER de IDENT y
  luego se buscan en un diccionario. Si la palabra está, se le asigna su tipo
  de palabra reservada; si no está, queda como IDENT. Así, un nombre como
  "FUENTEX" se reconoce completo como IDENT y no se corta en "FUENTE" + "X".

Elementos descartados (no generan tokens):
  Comentarios       //.*     Desde "//" hasta el final de la línea.
  Espacios          " \t\r"  Espacios, tabulaciones y retornos de carro.
  Saltos de línea   \n+      No generan tokens, pero aumentan el contador de
                             línea (lineno) que se usa en los mensajes de error.

Errores léxicos:
  Si un carácter no calza con ninguna ER (por ejemplo "#" en "f#1"), se
  informa el error con su número de línea. El lexer salta ese carácter y sigue
  leyendo, para mostrar todos los errores de una vez. Si hubo al menos un
  error léxico, el programa se detiene y no se ejecuta la simulación. Los
  errores léxicos se informan antes que los sintácticos, porque un carácter
  inválido suele provocar también un error sintáctico en la misma línea.

Limitación:
  Como "A" es palabra reservada, no se puede usar "a" como nombre de nodo:
  "FUENTE a;" produce un error sintáctico, porque el lexer lo entrega como
  FUENTE A ; y la gramática espera un IDENT después de FUENTE.


7. ANÁLISIS SINTÁCTICO: GRAMÁTICA LIBRE DE CONTEXTO
--------------------------------------------------------------------------------
El analizador sintáctico (parser.py) está implementado con PLY Yacc, que
construye un parser LALR(1): lee los tokens de izquierda a derecha, mirando un
solo token hacia adelante para decidir qué regla aplicar.

Notación:
  - MAYÚSCULAS   = terminales (tokens que entrega el lexer).
  - minúsculas   = no terminales (se definen con su propia regla).
  - "|"          = separa alternativas ("o").
  - ε            = vacío (la regla puede no producir nada).

Gramática:

  program        → statement_list

  statement_list → statement_list statement
                 | ε

  statement      → decl_fuente
                 | decl_operador
                 | decl_sumidero
                 | conexion
                 | simulacion

  decl_fuente    → FUENTE IDENT opt_semicolon

  decl_operador  → OPERADOR IDENT TIEMPO_SERVICIO NUMBER
                   REPLICAS NUMBER opt_semicolon
                 | OPERADOR IDENT TIEMPO_SERVICIO NUMBER opt_semicolon

  decl_sumidero  → SUMIDERO IDENT opt_semicolon

  conexion       → CONECTAR IDENT A IDENT opt_semicolon

  simulacion     → SIMULAR NUMBER opt_semicolon

  opt_semicolon  → SEMICOLON
                 | ε

Explicación de las reglas:
  - statement_list es recursiva: parte vacía (ε, caso base) y crece agregando
    una instrucción a la vez. Así acepta cualquier cantidad de instrucciones,
    incluido un archivo vacío.
  - opt_semicolon hace que el ";" sea opcional al final de cada instrucción.
  - decl_operador tiene dos alternativas: con REPLICAS y sin ella. Si no se
    indica, el operador queda con 1 réplica.

Eliminación de la ambigüedad:
  En la primera entrega statement_list tenía una tercera alternativa:

      statement_list → statement_list statement | statement | ε

  La opción "statement" estaba repetida: una lista con una sola instrucción
  también se obtiene partiendo de ε y agregando una instrucción. El mismo
  programa podía armarse de dos formas distintas (gramática ambigua), y PLY
  informaba 5 conflictos shift/reduce, uno por cada palabra que puede iniciar
  una instrucción. Se eliminó esa alternativa y se verificó, generando el
  parser con debug=True, que la gramática ya no tiene conflictos.

Errores sintácticos:
  Si la secuencia de tokens no calza con ninguna regla (por ejemplo, falta el
  nombre después de FUENTE), se informa el token inesperado y su número de
  línea. Si el archivo termina en medio de una instrucción, se informa
  "Fin de archivo inesperado". Con errores sintácticos no se ejecuta la
  simulación.


8. VALIDACIONES SEMÁNTICAS Y ESTRUCTURALES DEL GRAFO
--------------------------------------------------------------------------------
Tabla de símbolos:
  Es el diccionario Topologia.nodos (topology.py). Cada vez que el parser
  reconoce una declaración, guarda el nodo con su nombre, tipo, línea de
  declaración, tiempo de servicio y número de réplicas. Se consulta para
  detectar nombres repetidos y para verificar que cada CONECTAR use nodos
  declarados. Se imprime apenas termina el análisis sintáctico.

Grafo dirigido:
  Topologia.adyacentes guarda, para cada nodo, la lista de nodos a los que
  envía tuplas (aristas de salida); Topologia.predecesores guarda las aristas
  de entrada. Se construyen a medida que el parser lee cada CONECTAR.

Durante la lectura (al procesar cada instrucción) se informa:
  - Identificador declarado dos veces (con la línea de ambas declaraciones).
  - CONECTAR con un nodo de origen o destino que no existe.
  - CONECTAR repetido: la misma conexión declarada dos veces.
  - SIMULAR repetido: solo se permite una instrucción SIMULAR.

Antes de simular, el intérprete valida:
  1. Identificadores únicos en la tabla de símbolos y referencias válidas.
  2. Que TIEMPO_SERVICIO y REPLICAS sean enteros estrictamente mayores a 0.
  3. Que exista al menos una FUENTE y al menos un SUMIDERO.
  4. Que las FUENTES no tengan entradas y los SUMIDEROS no tengan salidas.
  5. Que no existan ciclos en la topología (verificado mediante DFS con estados
     blanco-gris-negro).
  6. Que no existan nodos aislados: todos deben ser alcanzables desde una fuente
     y tener camino hacia un sumidero.
  7. Que exista una instrucción SIMULAR y que su cantidad sea mayor a 0.


9. SIMULACIÓN Y BALANCEO ROUND-ROBIN
--------------------------------------------------------------------------------
La simulación inyecta los eventos solicitados y los propaga por los canales:
  - Cada operador distribuye las tuplas entre sus réplicas de forma alternada.
  - Cada evento registra el camino recorrido y el tiempo de servicio acumulado.

Justificación de diseño para operadores replicados adyacentes:
El enunciado indica que la situación donde dos operadores adyacentes se
encuentran replicados simultáneamente (ej. 2 réplicas conectadas a 3 réplicas)
no está completamente especificada y debe ser resuelta y justificada por los
estudiantes en el Readme:
  - Decisión tomada: Se implementó un Round-Robin independiente por canal emisor,
    identificado por la tupla (nodo_emisor, replica_emisor, nodo_destino).
  - Justificación: En sistemas distribuidos reales (como Apache Storm o Apache Flink),
    cada réplica emisora toma decisiones de balanceo de forma local. Mantener un
    puntero independiente por cada réplica emisora evita un estado global compartido
    (que crearía un cuello de botella o condiciones de carrera), logrando una
    distribución equilibrada y uniforme de la carga a lo largo del flujo.


10. USO DE HERRAMIENTAS DE INTELIGENCIA ARTIFICIAL
--------------------------------------------------------------------------------
En conformidad con la autorización explícita emitida por el profesor al curso
vía correo electrónico, se emplearon herramientas de Inteligencia Artificial
como apoyo para la consulta de documentación, diseño de pruebas y refactorización
del código.

11. CORRECCIONES RESPECTO A LA PRIMERA ENTREGA
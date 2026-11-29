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
Definición de evento:
  Un evento es el recorrido completo de UNA tupla (con contenido sintético),
  desde la FUENTE que la genera hasta el SUMIDERO que la consume. SIMULAR n
  produce exactamente n eventos.

Funcionamiento de simular() (topology.py), por cada evento:
  1. La tupla nace en una FUENTE y el tiempo acumulado parte en 0.
  2. Mientras no llegue a un SUMIDERO, avanza por una arista del grafo
     (Topologia.adyacentes). En cada OPERADOR se elige la réplica que la
     atiende (round robin) y se suma su TIEMPO_SERVICIO al tiempo acumulado.
  3. Al llegar al SUMIDERO se imprime la traza y el tiempo total.

Formato de salida (el del enunciado, indicando además la réplica):
  Evento 1: FUENTE sensor_iot -> OPERADOR filtro_ruido [réplica 1] (T: 4) -> OPERADOR detector_anomalias [réplica 1] (T: 6) -> SUMIDERO consola_alertas
  Tiempo total acumulado: 10

  Al final se muestra cuántas tuplas atendió cada réplica, para verificar que
  el reparto es equilibrado.

Round robin:
  Todas las decisiones de reparto usan la misma función siguiente_turno(),
  que lleva un contador por cada decisión y devuelve 0, 1, ..., n-1 y vuelve
  a 0 (usando el resto de la división, turno % n). Se usa en tres casos:
  - Réplicas: cada OPERADOR replicado reparte las tuplas que le llegan entre
    sus réplicas en orden circular: la primera a la réplica 1, la segunda a la
    réplica 2, y así sucesivamente, volviendo a la réplica 1.
  - Bifurcaciones: si un nodo tiene varias aristas de salida, los eventos se
    turnan entre ellas.
  - Varias fuentes: si hay más de una FUENTE, los eventos se turnan entre ellas.

Decisiones de diseño (casos no especificados por el enunciado):
  a) Operadores replicados adyacentes (ej. 2 réplicas que alimentan a 3):
     el contador de round robin pertenece al operador destino, no a cada
     réplica emisora. Así el destino recibe 1, 2, 3, 1, 2, 3 sin importar qué
     réplica (o qué nodo) le envía la tupla.
     Justificación: en la primera entrega cada réplica emisora llevaba su propio
     contador; como todas partían desde la réplica 1, el destino recibía
     1, 1, 2, 2, 3, 3, lo que no es un reparto circular. Con un único contador
     por operador el reparto es siempre equilibrado, incluso cuando varios
     nodos alimentan al mismo operador.
  b) Bifurcaciones (un nodo con varias salidas): cada evento sigue un solo
     camino, elegido por turnos entre las salidas.
     Justificación: el enunciado define el evento como el recorrido de una
     tupla con un único tiempo total acumulado. Si la tupla se copiara hacia
     todas las salidas, un mismo evento tendría varios recorridos y varios
     tiempos.


10. USO DE HERRAMIENTAS DE INTELIGENCIA ARTIFICIAL
--------------------------------------------------------------------------------
En conformidad con la autorización explícita emitida por el profesor al curso
vía correo electrónico, se emplearon herramientas de Inteligencia Artificial
como apoyo para la consulta de documentación, diseño de pruebas y refactorización
del código.

11. CORRECCIONES RESPECTO A LA PRIMERA ENTREGA
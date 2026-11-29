// =======================================================
// TEST: Error Semántico (SIMULAR repetido)
// Descripción: Se indica SIMULAR dos veces. Solo se permite
// una instrucción SIMULAR; se informa la línea de la segunda.
// =======================================================

FUENTE sensor;
OPERADOR filtro TIEMPO_SERVICIO 3;
SUMIDERO consola;

CONECTAR sensor A filtro;
CONECTAR filtro A consola;

SIMULAR 3;
SIMULAR 5;

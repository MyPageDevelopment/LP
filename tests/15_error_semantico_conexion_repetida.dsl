// =======================================================
// TEST: Error Semántico (CONECTAR repetido)
// Descripción: La conexión sensor -> filtro se declara dos
// veces. Se informa la línea de la conexión repetida.
// =======================================================

FUENTE sensor;
OPERADOR filtro TIEMPO_SERVICIO 3;
SUMIDERO consola;

CONECTAR sensor A filtro;
CONECTAR sensor A filtro;
CONECTAR filtro A consola;

SIMULAR 2;

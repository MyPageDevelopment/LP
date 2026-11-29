// =======================================================
// TEST: Error Semántico (SIMULAR 0)
// Descripción: Se pide simular 0 eventos. La cantidad de
// eventos debe ser mayor a 0.
// =======================================================

FUENTE sensor;
OPERADOR filtro TIEMPO_SERVICIO 3;
SUMIDERO consola;

CONECTAR sensor A filtro;
CONECTAR filtro A consola;

SIMULAR 0;

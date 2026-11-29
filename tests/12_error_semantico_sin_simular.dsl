// =======================================================
// TEST: Error Semántico (Falta SIMULAR)
// Descripción: La topología es válida, pero no se indica
// cuántos eventos simular. Debe informarse el error.
// =======================================================

FUENTE sensor;
OPERADOR filtro TIEMPO_SERVICIO 3;
SUMIDERO consola;

CONECTAR sensor A filtro;
CONECTAR filtro A consola;

# =======================================================
# topology.py - Modelo de Topología, Validación y Simulación
# =======================================================

class Nodo:
    def __init__(self, nombre, tipo, linea, tiempo_servicio=0, replicas=1):
        self.nombre = nombre
        self.tipo = tipo  # 'FUENTE', 'OPERADOR' o 'SUMIDERO'
        self.linea = linea
        self.tiempo_servicio = tiempo_servicio
        self.replicas = replicas
        self.conteo_replicas = [0] * replicas
        self.tuplas_recibidas = []  # para sumideros


class Topologia:
    def __init__(self):
        self.nodos = {}
        self.adyacentes = {}      # origen -> [destinos]
        self.predecesores = {}    # destino -> [origenes]
        self.errores = []
        self.eventos_a_simular = None # Número de eventos a simular, definido por SIMULAR n

    def agregar_nodo(self, nodo):
        if nodo.nombre in self.nodos:
            previo = self.nodos[nodo.nombre]
            self.errores.append(
                f"[Error Semántico] Línea {nodo.linea}: El identificador '{nodo.nombre}' ya fue declarado en la línea {previo.linea}."
            )
            return False

        if nodo.tipo == 'OPERADOR':
            if nodo.tiempo_servicio <= 0:
                self.errores.append(
                    f"[Error Semántico] Línea {nodo.linea}: OPERADOR '{nodo.nombre}' debe tener un TIEMPO_SERVICIO mayor a 0."
                )
                return False
            if nodo.replicas <= 0:
                self.errores.append(
                    f"[Error Semántico] Línea {nodo.linea}: OPERADOR '{nodo.nombre}' debe tener al menos 1 réplica."
                )
                return False

        self.nodos[nodo.nombre] = nodo
        self.adyacentes[nodo.nombre] = []
        self.predecesores[nodo.nombre] = []
        return True

    def conectar(self, origen, destino, linea):
        if origen not in self.nodos:
            self.errores.append(f"[Error Semántico] Línea {linea}: El nodo origen '{origen}' no existe.")
            return False
        if destino not in self.nodos:
            self.errores.append(f"[Error Semántico] Línea {linea}: El nodo destino '{destino}' no existe.")
            return False
        if destino in self.adyacentes[origen]:
            self.errores.append(f"[Error Semántico] Línea {linea}: La conexión '{origen}' -> '{destino}' ya fue declarada.")
            return False

        self.adyacentes[origen].append(destino)
        self.predecesores[destino].append(origen)
        return True

    
    def definir_simulacion(self, cantidad, linea):
        if self.eventos_a_simular is not None:
            self.errores.append(f"[Error Semántico] Línea {linea}: SIMULAR ya fue indicado antes. Solo se permite una instrucción SIMULAR.")
            return False
        self.eventos_a_simular = cantidad
        return True
    
    def imprimir_tabla_simbolos(self):
        print("\nTABLA DE SÍMBOLOS")
        print(f"  {'Nombre':<20}{'Tipo':<10}{'Línea':<7}{'T. servicio':<13}{'Réplicas'}")
        print("  " + "-" * 58)
        for nombre, nodo in self.nodos.items():
            print(f"  {nombre:<20}{nodo.tipo:<10}{nodo.linea:<7}{nodo.tiempo_servicio:<13}{nodo.replicas}")  
   
    def validar(self):
        """Valida que la topología cumpla las restricciones de un DAG válido de Stream Processing."""
        fuentes = [n for n in self.nodos.values() if n.tipo == 'FUENTE']
        sumideros = [n for n in self.nodos.values() if n.tipo == 'SUMIDERO']

        # 1. Existencia mínima de fuente y sumidero
        if not fuentes:
            self.errores.append("[Error Grafo] La topología debe tener al menos una FUENTE.")
        if not sumideros:
            self.errores.append("[Error Grafo] La topología debe tener al menos un SUMIDERO.")
       
        # Debe existir SIMULAR, con una cantidad mayor a 0
        if self.eventos_a_simular is None:
            self.errores.append("[Error Semántico] Falta la instrucción SIMULAR: no se indicó cuántos eventos simular.")
        elif self.eventos_a_simular <= 0:
            self.errores.append("[Error Semántico] SIMULAR debe indicar una cantidad de eventos mayor a 0.")
        
        # 2. Fuentes sin entradas y Sumideros sin salidas
        for f in fuentes:
            if len(self.predecesores[f.nombre]) > 0:
                self.errores.append(f"[Error Grafo] La FUENTE '{f.nombre}' no puede tener conexiones de entrada.")

        for s in sumideros:
            if len(self.adyacentes[s.nombre]) > 0:
                self.errores.append(f"[Error Grafo] El SUMIDERO '{s.nombre}' no puede tener conexiones de salida.")

        # 3. Detección de ciclos con DFS (Coloreo: 0=Blanco, 1=Gris, 2=Negro)
        estado = {nombre: 0 for nombre in self.nodos}

        def hay_ciclo(actual, camino):
            estado[actual] = 1  # Marcamos como gris (en proceso)
            camino.append(actual)

            for vecino in self.adyacentes.get(actual, []):
                if estado[vecino] == 1:
                    idx = camino.index(vecino)
                    ciclo_str = " -> ".join(camino[idx:] + [vecino])
                    self.errores.append(f"[Error Grafo] Se detectó un ciclo en la topología: {ciclo_str}")
                    return True
                elif estado[vecino] == 0:
                    if hay_ciclo(vecino, camino):
                        return True

            estado[actual] = 2  # Marcamos como negro (completado)
            camino.pop()
            return False

        for nombre in self.nodos:
            if estado[nombre] == 0:
                hay_ciclo(nombre, [])

        # 4. Alcanzabilidad desde fuentes (no permitir componentes desconectados)
        alcanzables = set()
        cola = [f.nombre for f in fuentes]
        for f in fuentes:
            alcanzables.add(f.nombre)

        while cola:
            curr = cola.pop(0)
            for v in self.adyacentes.get(curr, []):
                if v not in alcanzables:
                    alcanzables.add(v)
                    cola.append(v)

        for nombre in self.nodos:
            if nombre not in alcanzables:
                self.errores.append(f"[Error Grafo] El nodo '{nombre}' no es alcanzable desde ninguna FUENTE.")

        # 5. Todo nodo debe alcanzar al menos un sumidero
        llega_sumidero = set()
        cola_rev = [s.nombre for s in sumideros]
        for s in sumideros:
            llega_sumidero.add(s.nombre)

        while cola_rev:
            curr = cola_rev.pop(0)
            for pred in self.predecesores.get(curr, []):
                if pred not in llega_sumidero:
                    llega_sumidero.add(pred)
                    cola_rev.append(pred)

        for nombre in self.nodos:
            if nombre not in llega_sumidero:
                self.errores.append(f"[Error Grafo] El nodo '{nombre}' no tiene camino hacia ningún SUMIDERO.")

        return len(self.errores) == 0

    def simular(self):
        """Ejecuta SIMULAR n: simula n eventos.
        Un evento es el viaje de UNA tupla desde una FUENTE hasta un SUMIDERO.
        Cada evento sigue un solo camino, así que tiene un solo tiempo total."""
        print("\n" + "=" * 80)
        print(f" SIMULACIÓN DE {self.eventos_a_simular} EVENTO(S)")
        print("=" * 80)

        fuentes = [n for n in self.nodos.values() if n.tipo == 'FUENTE']
        turnos = {}  # libretas de round robin: clave -> cuántas tuplas se han repartido

        def siguiente_turno(clave, cantidad):
            """Round robin: para cada clave devuelve 0, 1, ..., cantidad-1 y vuelve a 0."""
            turno = turnos.get(clave, 0)
            turnos[clave] = turno + 1
            return turno % cantidad

        for ev in range(1, self.eventos_a_simular + 1):
            # 1. Nace la tupla en una fuente (si hay varias, se turnan)
            nodo = fuentes[siguiente_turno('fuentes', len(fuentes))]
            traza = [f"FUENTE {nodo.nombre}"]
            tiempo_total = 0

            # 2. La tupla avanza por las aristas hasta llegar a un sumidero
            while nodo.tipo != 'SUMIDERO':
                salidas = self.adyacentes[nodo.nombre]
                destino = salidas[siguiente_turno(('salida', nodo.nombre), len(salidas))]
                nodo = self.nodos[destino]

                if nodo.tipo == 'OPERADOR':
                    # Round robin en la entrada del operador: reparte entre sus réplicas
                    replica = siguiente_turno(('replica', nodo.nombre), nodo.replicas)
                    nodo.conteo_replicas[replica] += 1
                    tiempo_total += nodo.tiempo_servicio
                    traza.append(f"OPERADOR {nodo.nombre} [réplica {replica + 1}] (T: {nodo.tiempo_servicio})")
                else:
                    traza.append(f"SUMIDERO {nodo.nombre}")

            # 3. La tupla llegó: se imprime su recorrido y su tiempo
            print(f"\nEvento {ev}: " + " -> ".join(traza))
            print(f"Tiempo total acumulado: {tiempo_total}")

        # Resumen del reparto round robin
        print("\n" + "-" * 80)
        print(" TUPLAS ATENDIDAS POR CADA RÉPLICA")
        print("-" * 80)
        for n in self.nodos.values():
            if n.tipo == 'OPERADOR':
                detalle = ", ".join(f"réplica {i + 1}: {c}" for i, c in enumerate(n.conteo_replicas))
                print(f"  {n.nombre}: {detalle}")
        print("\n[ÉXITO] Simulación finalizada.\n")

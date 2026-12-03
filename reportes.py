from transacciones import transaccion


# Consulta para reporte de flota, con subconsultas para viajes y mantenimientos
FLOTA = """
SELECT f.patente, COALESCE(v.cantidad, 0) AS viajes,
        COALESCE(v.ingreso, 0) AS ingreso_neto,
        COALESCE(m.costos, 0) AS mantenimiento,
        COALESCE(v.ingreso, 0) - COALESCE(m.costos, 0) AS rentabilidad
FROM flota f
LEFT JOIN (
    SELECT patente, COUNT(*) AS cantidad,
            SUM(km_recorridos * tarifa_por_km - COALESCE(penalidad, 0)) AS ingreso
    FROM viajes GROUP BY patente
) v ON v.patente = f.patente
LEFT JOIN (
    SELECT patente, SUM(costo) AS costos FROM mantenimientos GROUP BY patente
) m ON m.patente = f.patente
"""


CLIENTES = """
SELECT c.dni, c.nombre, COUNT(v.id) AS viajes,
        SUM(CASE WHEN v.penalidad > 0 THEN 1 ELSE 0 END) AS viajes_penalizados,
        COALESCE(SUM(v.penalidad), 0) AS penalidades
FROM clientes c
LEFT JOIN viajes v ON v.cliente_dni = c.dni
GROUP BY c.dni, c.nombre
"""

CARGAS = """
SELECT c.id, c.nombre, COUNT(vc.id_viaje) AS viajes,
        COALESCE(SUM(vc.peso_kg), 0) AS kilos
FROM cargas c
LEFT JOIN viaje_cargas vc ON vc.id_carga = c.id
GROUP BY c.id, c.nombre
"""

REPORTES = (
    ("Vehículos con más viajes", FLOTA + " ORDER BY viajes DESC, f.patente"),
    ("Vehículos con mayor ingreso", FLOTA + " ORDER BY ingreso_neto DESC, f.patente"),
    ("Vehículos menos rentables", FLOTA + " ORDER BY rentabilidad, f.patente"),
    ("Clientes más frecuentes", CLIENTES + " ORDER BY viajes DESC, c.dni"),
    ("Clientes con más penalidades", CLIENTES + " ORDER BY viajes_penalizados DESC, penalidades DESC, c.dni"),
    ("Cargas más transportadas", CARGAS + " ORDER BY viajes DESC, kilos DESC, c.id"),
)


def obtener_reporte(conexion, opcion):
    with transaccion(conexion) as cursor:
        cursor.execute(REPORTES[opcion][1])
        return cursor.fetchall()

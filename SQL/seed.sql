USE transporte;

START TRANSACTION;

INSERT INTO flota (
    patente, marca, modelo, tipo_vehiculo,
    cap_max_kg, estado_operativo,
    km_actual, valor_reposicion
) VALUES
    ('AB123CD', 'Iveco', 'Daily', 'Furgon', 1000, 'operativo', 25000, 35000000),
    ('AE456FG', 'Mercedes-Benz', 'Atego', 'Camion', 7000, 'operativo', 82000, 80000000),
    ('AH789JK', 'Ford', 'Transit', 'Furgon', 1500, 'en_mantenimiento', 43000, 42000000);

INSERT INTO clientes (dni, nombre, telefono, email)
VALUES
    ('30123456', 'Ana Perez', '1155550101', 'ana@example.com'),
    ('31234567', 'Martin Garcia', '1155550102', 'martin@example.com'),
    ('32345678', 'Lucia Torres', '1155550103', 'lucia@example.com');

INSERT INTO cargas (id, nombre) VALUES
    (1, 'Alimentos'),
    (2, 'Muebles'),
    (3, 'Textiles');

INSERT INTO viajes (
    id, cliente_dni, patente, origen, destino, fecha_salida,
    fecha_prevista_entrega, tarifa_por_km, fecha_real_entrega,
    km_recorridos, penalidad
) VALUES
    (1, '30123456', 'AB123CD', 'Buenos Aires', 'Rosario', '2026-11-20', '2026-11-21', 1500, '2026-11-21', 300, 0),
    (2, '31234567', 'AE456FG', 'Rosario', 'Cordoba', '2026-11-22', '2026-11-23', 2200, '2026-11-23', 410, 0),
    (3, '32345678', 'AB123CD', 'Rosario', 'Santa Fe', '2026-11-25', '2026-11-26', 1500, NULL, NULL, NULL);

INSERT INTO viaje_cargas (id_viaje, id_carga, peso_kg) VALUES
    (1, 1, 600),
    (1, 2, 400),
    (2, 2, 2500),
    (2, 3, 1200),
    (3, 3, 750);

INSERT INTO mantenimientos (patente, fecha_entrada, fecha_salida, tipo, costo)
VALUES
    ('AB123CD', '2026-11-10', '2026-11-10', 'preventivo', 85000),
    ('AE456FG', '2026-11-12', '2026-11-13', 'preventivo', 120000),
    ('AH789JK', '2026-11-24', NULL, 'correctivo', 190000);

COMMIT;

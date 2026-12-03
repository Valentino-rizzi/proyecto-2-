CREATE DATABASE IF NOT EXISTS transporte
    CHARACTER SET utf8mb4;

USE transporte;

CREATE TABLE IF NOT EXISTS flota (
    patente VARCHAR(7) PRIMARY KEY,
    marca VARCHAR(50) NOT NULL,
    modelo VARCHAR(50) NOT NULL,
    tipo_vehiculo VARCHAR(40) NOT NULL,
    cap_max_kg DECIMAL(10, 2) NOT NULL,
    estado_operativo VARCHAR(30) NOT NULL,
    km_actual DECIMAL(12, 2) NOT NULL,
    valor_reposicion DECIMAL(14, 2) NOT NULL
);

CREATE TABLE IF NOT EXISTS clientes (
    dni VARCHAR(15) PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    telefono VARCHAR(30),
    email VARCHAR(120)
);

CREATE TABLE IF NOT EXISTS cargas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS viajes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cliente_dni VARCHAR(15) NOT NULL,
    patente VARCHAR(7) NOT NULL,
    origen VARCHAR(100) NOT NULL,
    destino VARCHAR(100) NOT NULL,
    fecha_salida DATE NOT NULL,
    fecha_prevista_entrega DATE NOT NULL,
    tarifa_por_km DECIMAL(12, 2) NOT NULL,
    fecha_real_entrega DATE,
    km_recorridos DECIMAL(12, 2),
    penalidad DECIMAL(14, 2),
    FOREIGN KEY (cliente_dni) REFERENCES clientes(dni),
    FOREIGN KEY (patente) REFERENCES flota(patente),
    CHECK (fecha_prevista_entrega >= fecha_salida),
    CHECK (fecha_real_entrega >= fecha_salida),
    CHECK (tarifa_por_km >= 0),
    CHECK (km_recorridos >= 0),
    CHECK (penalidad >= 0)
);

CREATE TABLE IF NOT EXISTS mantenimientos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patente VARCHAR(7) NOT NULL,
    fecha_entrada DATE NOT NULL,
    fecha_salida DATE,
    tipo ENUM('preventivo', 'correctivo') NOT NULL,
    costo DECIMAL(14, 2) NOT NULL,
    observaciones TEXT,
    FOREIGN KEY (patente) REFERENCES flota(patente),
    CHECK (fecha_salida >= fecha_entrada),
    CHECK (costo >= 0)
);

CREATE TABLE IF NOT EXISTS viaje_cargas (
    id_viaje INT NOT NULL,
    id_carga INT NOT NULL,
    peso_kg DECIMAL(10, 2) NOT NULL,
    PRIMARY KEY (id_viaje, id_carga),
    FOREIGN KEY (id_viaje) REFERENCES viajes(id),
    FOREIGN KEY (id_carga) REFERENCES cargas(id),
    CHECK (peso_kg > 0)
);

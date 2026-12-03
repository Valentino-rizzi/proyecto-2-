CREATE DATABASE IF NOT EXISTS transporte
    CHARACTER SET utf8mb4;

USE transporte;

CREATE TABLE IF NOT EXISTS vehiculos (
    patente VARCHAR(15) PRIMARY KEY,
    marca VARCHAR(50) NOT NULL,
    modelo VARCHAR(50) NOT NULL,
    tipo_vehiculo VARCHAR(40) NOT NULL,
    cap_max_kg DECIMAL(10, 2) NOT NULL,
    estado_operativo VARCHAR(30) NOT NULL,
    km_actual DECIMAL(12, 2) NOT NULL,
    valor_reposicion DECIMAL(14, 2) NOT NULL
);
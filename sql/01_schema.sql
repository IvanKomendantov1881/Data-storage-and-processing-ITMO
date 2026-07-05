-- Схема: bk_502866_2026
-- БД: dbstud
-- Тема 7: Прокат лодок
 
DROP TABLE IF EXISTS rentals CASCADE;
DROP TABLE IF EXISTS boats CASCADE;
DROP TABLE IF EXISTS clients CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS boat_types CASCADE;
DROP TABLE IF EXISTS manufacturers CASCADE;
 
-- производители лодок
CREATE TABLE manufacturers (
    manufacturer_id SERIAL PRIMARY KEY,
    name            VARCHAR(100) NOT NULL UNIQUE,
    country         VARCHAR(50)
);
 
-- типы/категории плав.средств
CREATE TABLE boat_types (
    type_id   SERIAL PRIMARY KEY,
    type_name VARCHAR(50) NOT NULL UNIQUE,
    capacity  INT CHECK (capacity > 0)
);
 
-- клиенты
CREATE TABLE clients (
    client_id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    phone     VARCHAR(20) UNIQUE,
    email     VARCHAR(100) UNIQUE
);
 
-- сотрудники проката
CREATE TABLE employees (
    employee_id SERIAL PRIMARY KEY,
    full_name   VARCHAR(150) NOT NULL,
    position    VARCHAR(50),
    hire_date   DATE CHECK (hire_date <= CURRENT_DATE)
);
 
-- плав.средства
CREATE TABLE boats (
    boat_id         SERIAL PRIMARY KEY,
    boat_name       VARCHAR(100),
    manufacturer_id INT REFERENCES manufacturers(manufacturer_id) ON DELETE SET NULL ON UPDATE CASCADE,
    type_id         INT REFERENCES boat_types(type_id) ON DELETE SET NULL ON UPDATE CASCADE,
    color           VARCHAR(30),
    hourly_rate     NUMERIC(8,2) NOT NULL CHECK (hourly_rate > 0),
    wear_rating     NUMERIC(3,2) CHECK (wear_rating >= 0 AND wear_rating <= 1)
);
 
CREATE INDEX idx_boats_manufacturer ON boats(manufacturer_id);
CREATE INDEX idx_boats_type ON boats(type_id);
 
-- факты проката(основная таблица)
CREATE TABLE rentals (
    rental_id        SERIAL PRIMARY KEY,
    boat_id          INT NOT NULL REFERENCES boats(boat_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    client_id        INT NOT NULL REFERENCES clients(client_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    employee_id      INT NOT NULL REFERENCES employees(employee_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    start_datetime   TIMESTAMP NOT NULL,
    end_datetime     TIMESTAMP NOT NULL,
    duration_minutes NUMERIC(8,2),
    total_cost       NUMERIC(10,2),
    status           VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'completed', 'cancelled')),
 
    CHECK (start_datetime < end_datetime),
    CHECK (duration_minutes > 0)
);
 
CREATE INDEX idx_rentals_boat ON rentals(boat_id);
CREATE INDEX idx_rentals_client ON rentals(client_id);
CREATE INDEX idx_rentals_employee ON rentals(employee_id);
CREATE INDEX idx_rentals_start ON rentals(start_datetime);
 
-- триггер: автоматически считает duration_minutes и total_cost при вставке/обновлении
CREATE OR REPLACE FUNCTION calc_rental_fields()
RETURNS TRIGGER AS $$
BEGIN
    NEW.duration_minutes := EXTRACT(EPOCH FROM (NEW.end_datetime - NEW.start_datetime)) / 60;
 
    NEW.total_cost := ROUND(
        (NEW.duration_minutes / 60.0) * (SELECT hourly_rate FROM boats WHERE boat_id = NEW.boat_id),
        2
    );
 
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
 
CREATE TRIGGER trg_calc_rental_fields
    BEFORE INSERT OR UPDATE ON rentals
    FOR EACH ROW
    EXECUTE FUNCTION calc_rental_fields();
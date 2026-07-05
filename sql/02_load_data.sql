-- ============================================================
-- Заполнение базы данных из датасета
-- Схема на сервере: bk_502866_2026
-- БД: dbstud
-- ============================================================

-- Шаг 1. Создание структуры транзитной таблицы для импорта
CREATE TABLE temp_import (
    rental_id INT,
    boat_type VARCHAR(100),
    manufacturer VARCHAR(100),
    color VARCHAR(50),
    hourly_rate NUMERIC(10,2),
    client_name VARCHAR(250),
    employee_name VARCHAR(250),
    start_datetime TIMESTAMP,
    end_datetime TIMESTAMP,
    wear_rating NUMERIC(5,2),
    duration_minutes NUMERIC(10,2)
);

-- Шаг 2. Распределение импортированных данных по справочникам
INSERT INTO manufacturers (name) 
SELECT DISTINCT manufacturer FROM temp_import ON CONFLICT DO NOTHING;

INSERT INTO boat_types (type_name) 
SELECT DISTINCT boat_type FROM temp_import ON CONFLICT DO NOTHING;

INSERT INTO clients (full_name) 
SELECT DISTINCT client_name FROM temp_import ON CONFLICT DO NOTHING;

INSERT INTO employees (full_name) 
SELECT DISTINCT employee_name FROM temp_import ON CONFLICT DO NOTHING;

-- Шаг 3. Заполнение нормализованной таблицы лодок
INSERT INTO boats (boat_id, boat_name, manufacturer_id, type_id, color, hourly_rate, wear_rating)
SELECT DISTINCT 
    t.rental_id,
    t.boat_type,
    m.manufacturer_id,
    bt.type_id,
    t.color,
    t.hourly_rate,
    t.wear_rating
FROM temp_import t
JOIN manufacturers m ON m.name = t.manufacturer
JOIN boat_types bt ON bt.type_name = t.boat_type
ON CONFLICT DO NOTHING;

-- Шаг 4. Заполнение целевой таблицы транзакций(аренд) со связыванием ключей
INSERT INTO rentals (boat_id, client_id, employee_id, start_datetime, end_datetime, status)
SELECT 
    b.boat_id,
    c.client_id,
    e.employee_id,
    t.start_datetime,
    t.end_datetime,
    'completed'
FROM temp_import t
JOIN boats b ON b.boat_id = t.rental_id
JOIN clients c ON c.full_name = t.client_name
JOIN employees e ON e.full_name = t.employee_name;

-- Шаг 5. Деструктуризация транзитного окружения
DROP TABLE temp_import;


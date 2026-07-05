-- ============================================================
-- Типовые аналитические запросы к БД
-- Схема на сервере: bk_502866_2026
-- БД: dbstud
-- ============================================================

SET search_path TO bk_502866_2026;

-- Запрос 1. Поиск свободных для проката плавсредств на заданную дату и время
SELECT boat_id, boat_name, color 
FROM boats
WHERE boat_id NOT IN (
    SELECT boat_id 
    FROM rentals 
    WHERE start_datetime <= '2020-06-21 14:00:00' 
      AND end_datetime >= '2020-06-21 12:00:00'
);


-- Запрос 2. Определение коэффициента изношенности плавсредств по формуле: 
--           количество прокатов / 100
SELECT 
    b.boat_id, 
    b.boat_name, 
    COUNT(r.rental_id) AS total_rentals,
    COUNT(r.rental_id) / 100.0 AS calculated_wear_coefficient
FROM boats b
LEFT JOIN rentals r ON b.boat_id = r.boat_id
GROUP BY b.boat_id, b.boat_name;


-- Запрос 3. Определение TOP3 плавсредств с самым высоким коэффициентом 
--           изношенности на заданную дату (например, на конец 2020 года)
SELECT 
    b.boat_id, 
    b.boat_name, 
    COUNT(r.rental_id) / 100.0 AS wear_coefficient_at_date
FROM boats b
LEFT JOIN rentals r ON b.boat_id = r.boat_id AND r.start_datetime <= '2020-12-31 23:59:59'
GROUP BY b.boat_id, b.boat_name
ORDER BY wear_coefficient_at_date DESC
LIMIT 3;

-- Запрос 4. Простая выборка: список всех лодок определенного цвета (например, 'Красный')
SELECT boat_id, boat_name, hourly_rate 
FROM boats
WHERE color = 'Красный';


-- Запрос 5. Сортировка: список клиентов, отсортированный по алфавиту (ФИО)
SELECT client_id, full_name 
FROM clients
ORDER BY full_name ASC;


-- Запрос 6. Объединение таблиц (JOIN): Просмотр истории проката 
--           (имена клиентов и лодки, на которых они катались)
SELECT r.rental_id, c.full_name AS client_name, b.boat_name, r.start_datetime
FROM rentals r
JOIN clients c ON r.client_id = c.client_id
JOIN boats b ON r.boat_id = b.boat_id;


-- Запрос 7. Агрегация: общее число зарегистрированных сотрудников проката
SELECT COUNT(*) AS total_employees 
FROM employees;

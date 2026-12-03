

IF DB_ID('UberNCR') IS NULL
    CREATE DATABASE UberNCR;
GO
USE UberNCR;
GO

DROP VIEW  IF EXISTS rides_final;
DROP VIEW  IF EXISTS uber_rides_load;
DROP TABLE IF EXISTS fact_booking;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_booking_status;
DROP TABLE IF EXISTS dim_vehicle;
DROP TABLE IF EXISTS dim_location;
DROP TABLE IF EXISTS dim_payment_method;
DROP TABLE IF EXISTS dim_booking_reason;
DROP TABLE IF EXISTS dim_customer_cancel_reason;
DROP TABLE IF EXISTS dim_driver_cancel_reason;
DROP TABLE IF EXISTS dim_incomplete_reason;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_time;
DROP TABLE IF EXISTS stg_uber_bookings;
DROP TABLE IF EXISTS uber_rides;
GO

CREATE TABLE uber_rides (
    ride_date              VARCHAR(20),
    ride_time              VARCHAR(20),
    booking_id             VARCHAR(30),
    booking_status         VARCHAR(30),
    customer_id            VARCHAR(30),
    vehicle_type           VARCHAR(30),
    pickup_location        VARCHAR(100),
    drop_location          VARCHAR(100),
    avg_vtat               VARCHAR(20),
    avg_ctat               VARCHAR(20),
    cancelled_by_customer  VARCHAR(20),
    customer_cancel_reason VARCHAR(100),
    cancelled_by_driver    VARCHAR(20),
    driver_cancel_reason   VARCHAR(100),
    incomplete_ride        VARCHAR(20),
    incomplete_reason      VARCHAR(100),
    booking_value          VARCHAR(20),
    ride_distance          VARCHAR(20),
    driver_rating          VARCHAR(20),
    customer_rating        VARCHAR(20),
    payment_method         VARCHAR(30)
);
GO

BULK INSERT uber_rides
FROM 'C:\Users\InfoTech\Desktop\DEPI\Final Project DEPI\ncr_ride_bookings.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '0x0a');
GO

select * from uber_rides

-- 3dd el rows

select count(*) as Total_Rides from uber_rides


-- 3dd el rows elly fehom null 

SELECT COUNT(*) AS Total_null_rows FROM uber_rides
WHERE avg_vtat = 'null' OR avg_ctat = 'null' OR booking_value = 'null'
   OR ride_distance = 'null' OR driver_rating = 'null' OR customer_rating = 'null'
   OR payment_method = 'null';


UPDATE uber_rides SET avg_vtat               = NULL WHERE avg_vtat        = 'null';
UPDATE uber_rides SET avg_ctat               = NULL WHERE avg_ctat        = 'null';
UPDATE uber_rides SET booking_value          = NULL WHERE booking_value   = 'null';
UPDATE uber_rides SET ride_distance          = NULL WHERE ride_distance   = 'null';
UPDATE uber_rides SET driver_rating          = NULL WHERE driver_rating   = 'null';
UPDATE uber_rides SET customer_rating        = NULL WHERE customer_rating = 'null';
UPDATE uber_rides SET customer_cancel_reason = NULL WHERE customer_cancel_reason = 'null';
UPDATE uber_rides SET driver_cancel_reason   = NULL WHERE driver_cancel_reason   = 'null';
UPDATE uber_rides SET incomplete_reason      = NULL WHERE incomplete_reason      = 'null';
UPDATE uber_rides SET payment_method         = NULL WHERE payment_method         = 'null';
UPDATE uber_rides SET cancelled_by_customer  = NULL WHERE cancelled_by_customer  = 'null';
UPDATE uber_rides SET cancelled_by_driver    = NULL WHERE cancelled_by_driver    = 'null';
UPDATE uber_rides SET incomplete_ride        = NULL WHERE incomplete_ride        = 'null';
GO

-- el data type l kol column

SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'uber_rides';

ALTER TABLE uber_rides ALTER COLUMN ride_date             DATE;
ALTER TABLE uber_rides ALTER COLUMN ride_time             TIME(0);
ALTER TABLE uber_rides ALTER COLUMN avg_vtat              DECIMAL(5,1);
ALTER TABLE uber_rides ALTER COLUMN avg_ctat              DECIMAL(5,1);
ALTER TABLE uber_rides ALTER COLUMN booking_value         DECIMAL(10,2);
ALTER TABLE uber_rides ALTER COLUMN ride_distance         DECIMAL(6,2);
ALTER TABLE uber_rides ALTER COLUMN driver_rating         DECIMAL(2,1);
ALTER TABLE uber_rides ALTER COLUMN customer_rating       DECIMAL(2,1);
ALTER TABLE uber_rides ALTER COLUMN cancelled_by_customer DECIMAL(3,0);
ALTER TABLE uber_rides ALTER COLUMN cancelled_by_driver   DECIMAL(3,0);
ALTER TABLE uber_rides ALTER COLUMN incomplete_ride       DECIMAL(3,0);
GO

SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'uber_rides';

-- el ID el duplicates m3 ba3d 

SELECT * FROM uber_rides
WHERE booking_id IN (SELECT booking_id FROM uber_rides GROUP BY booking_id HAVING COUNT(*) > 1)
ORDER BY booking_id;

-- el count l kol category 

SELECT booking_status, COUNT(*) AS rides_1 FROM uber_rides GROUP BY booking_status;
SELECT vehicle_type,   COUNT(*) AS rides_2 FROM uber_rides GROUP BY vehicle_type;
SELECT payment_method, COUNT(*) AS rides_3 FROM uber_rides GROUP BY payment_method;

select * from uber_rides


SELECT COUNT(*) AS dirty_rows FROM uber_rides
WHERE payment_method LIKE ' %' OR payment_method LIKE '% ';


SELECT COUNT(*) AS bad_rows FROM uber_rides
WHERE booking_value <= 0 OR ride_distance <= 0 OR avg_vtat < 0 OR avg_ctat < 0
   OR driver_rating NOT BETWEEN 1 AND 5 OR customer_rating NOT BETWEEN 1 AND 5;

ALTER TABLE uber_rides ADD ride_key INT IDENTITY(1,1);
GO
SELECT TOP 5 ride_key, booking_id FROM uber_rides;

select top 20 *  from uber_rides
GO


-- 1. Customer Dimension

CREATE TABLE dim_customer (
    ride_key               INT NOT NULL PRIMARY KEY,
    customer_id            VARCHAR(30)
);


-- 2. Booking Status Dimension

CREATE TABLE dim_booking_status (
    ride_key               INT NOT NULL PRIMARY KEY,
    booking_status         VARCHAR(30)
);


-- 3. Vehicle Dimension

CREATE TABLE dim_vehicle (
    ride_key               INT NOT NULL PRIMARY KEY,
    vehicle_type           VARCHAR(30)
);


-- 4. Location Dimension

CREATE TABLE dim_location (
    ride_key               INT NOT NULL PRIMARY KEY,
    pickup_location        VARCHAR(100),
    drop_location          VARCHAR(100)
);


-- 5. Payment Method Dimension

CREATE TABLE dim_payment_method (
    ride_key               INT NOT NULL PRIMARY KEY,
    payment_method         VARCHAR(30)
);


-- 6. Booking Reason Dimension

CREATE TABLE dim_booking_reason (
    ride_key               INT NOT NULL PRIMARY KEY,
    cancelled_by_customer  DECIMAL(3,0),
    customer_cancel_reason VARCHAR(100),
    cancelled_by_driver    DECIMAL(3,0),
    driver_cancel_reason   VARCHAR(100),
    incomplete_ride        DECIMAL(3,0),
    incomplete_reason      VARCHAR(100)
);


-- 7. Date Dimension

CREATE TABLE dim_date (
    ride_key               INT NOT NULL PRIMARY KEY,
    ride_date              DATE,
    ride_day               TINYINT,     -- 1-31
    ride_month             TINYINT,     -- 1-12
    ride_year              SMALLINT,    -- e.g. 2024
    ride_quarter           TINYINT      -- 1-4
);


-- 8. Time Dimension

CREATE TABLE dim_time (
    ride_key               INT NOT NULL PRIMARY KEY,
    ride_time              TIME(0),
    ride_hour              TINYINT,     -- 0-23 (24-hour clock)
    ride_minute            TINYINT      -- 0-59
);


-- 9. Fact Booking

CREATE TABLE fact_booking (
    ride_key               INT NOT NULL PRIMARY KEY,
    booking_id             VARCHAR(30),
    avg_vtat               DECIMAL(5,1),
    avg_ctat               DECIMAL(5,1),
    booking_value          DECIMAL(10,2),
    ride_distance          DECIMAL(6,2),
    driver_rating          DECIMAL(2,1),
    customer_rating        DECIMAL(2,1),

    CONSTRAINT fk_fact_booking_customer       FOREIGN KEY (ride_key) REFERENCES dim_customer(ride_key),
    CONSTRAINT fk_fact_booking_status         FOREIGN KEY (ride_key) REFERENCES dim_booking_status(ride_key),
    CONSTRAINT fk_fact_booking_vehicle        FOREIGN KEY (ride_key) REFERENCES dim_vehicle(ride_key),
    CONSTRAINT fk_fact_booking_location       FOREIGN KEY (ride_key) REFERENCES dim_location(ride_key),
    CONSTRAINT fk_fact_booking_payment_method FOREIGN KEY (ride_key) REFERENCES dim_payment_method(ride_key),
    CONSTRAINT fk_fact_booking_reason         FOREIGN KEY (ride_key) REFERENCES dim_booking_reason(ride_key),
    CONSTRAINT fk_fact_booking_date           FOREIGN KEY (ride_key) REFERENCES dim_date(ride_key),
    CONSTRAINT fk_fact_booking_time           FOREIGN KEY (ride_key) REFERENCES dim_time(ride_key)
);
GO


-- Migrate an existing fact_booking table.

IF EXISTS (
    SELECT 1
    FROM sys.foreign_keys
    WHERE name = 'fk_fact_booking_staging'
      AND parent_object_id = OBJECT_ID('fact_booking')
)
    ALTER TABLE fact_booking DROP CONSTRAINT fk_fact_booking_staging;
ELSE
    SELECT 'No staging foreign key to remove' AS migration_status;
GO


select * from fact_booking

-- Add customer_rating if it is missing.

IF COL_LENGTH('fact_booking', 'customer_rating') IS NOT NULL
    SELECT 'customer_rating already exists' AS migration_status;
ELSE
    ALTER TABLE fact_booking ADD customer_rating DECIMAL(2,1) NULL;
GO


-- PART 3 — LOAD STAR SCHEMA FROM uber_rides
   

INSERT INTO dim_customer (ride_key, customer_id)
SELECT ride_key, customer_id FROM uber_rides;

INSERT INTO dim_booking_status (ride_key, booking_status)
SELECT ride_key, booking_status FROM uber_rides;

INSERT INTO dim_vehicle (ride_key, vehicle_type)
SELECT ride_key, vehicle_type FROM uber_rides;

INSERT INTO dim_location (ride_key, pickup_location, drop_location)
SELECT ride_key, pickup_location, drop_location FROM uber_rides;

INSERT INTO dim_payment_method (ride_key, payment_method)
SELECT ride_key, payment_method FROM uber_rides;

INSERT INTO dim_booking_reason (ride_key, cancelled_by_customer, customer_cancel_reason,
                                cancelled_by_driver, driver_cancel_reason,
                                incomplete_ride, incomplete_reason)
SELECT ride_key, cancelled_by_customer, customer_cancel_reason,
       cancelled_by_driver, driver_cancel_reason,
       incomplete_ride, incomplete_reason
FROM uber_rides;

INSERT INTO dim_date (ride_key, ride_date, ride_day, ride_month, ride_year, ride_quarter)
SELECT ride_key,
       ride_date,
       DAY(ride_date),
       MONTH(ride_date),
       YEAR(ride_date),
       DATEPART(QUARTER, ride_date)
FROM uber_rides;

INSERT INTO dim_time (ride_key, ride_time, ride_hour, ride_minute)
SELECT ride_key,
       ride_time,
       DATEPART(HOUR, ride_time),
       DATEPART(MINUTE, ride_time)
FROM uber_rides;
GO

INSERT INTO fact_booking (ride_key, booking_id, avg_vtat, avg_ctat, booking_value,
                          ride_distance, driver_rating, customer_rating)
SELECT ride_key, booking_id, avg_vtat, avg_ctat, booking_value,
       ride_distance, driver_rating, customer_rating
FROM uber_rides;
GO


-- Final verification

SELECT name AS table_name FROM sys.tables ORDER BY name;   -- SHOW TABLES


SELECT
    OBJECT_NAME(fkc.parent_object_id)                                  AS TABLE_NAME,
    COL_NAME(fkc.parent_object_id, fkc.parent_column_id)               AS COLUMN_NAME,
    OBJECT_NAME(fkc.referenced_object_id)                              AS REFERENCED_TABLE_NAME,
    COL_NAME(fkc.referenced_object_id, fkc.referenced_column_id)       AS REFERENCED_COLUMN_NAME

FROM sys.foreign_key_columns AS fkc
JOIN sys.foreign_keys        AS fk ON fk.object_id = fkc.constraint_object_id

ORDER BY TABLE_NAME, fk.name;


EXEC sp_help 'fact_booking';   -- SHOW CREATE TABLE fact_booking

SELECT COUNT(*) AS fact_rows FROM fact_booking;
GO


/* =====================================================================
   PART 4 — INSIGHTS
   ===================================================================== */

SELECT DB_NAME() AS current_db;

SELECT s.name AS schema_name, t.name AS table_name, c.name AS column_name
FROM sys.columns c
JOIN sys.tables t ON t.object_id = c.object_id
JOIN sys.schemas s ON s.schema_id = t.schema_id
WHERE t.name = 'fact_booking' AND c.name = 'ride_key';
GO

CREATE OR ALTER VIEW rides_final AS
SELECT
    f.ride_key,
    f.booking_id,
    c.customer_id,
    bs.booking_status,
    v.vehicle_type,
    l.pickup_location,
    l.drop_location,
    d.ride_date,
    t.ride_time,
    pm.payment_method,
    r.cancelled_by_customer,
    r.customer_cancel_reason,
    r.cancelled_by_driver,
    r.driver_cancel_reason,
    r.incomplete_ride,
    r.incomplete_reason,
    f.avg_vtat,
    f.avg_ctat,
    f.booking_value,
    f.ride_distance,
    f.driver_rating,
    f.customer_rating,
    CONVERT(CHAR(7), d.ride_date, 23) AS booking_month,
    DATEPART(HOUR, t.ride_time)       AS booking_hour,
    DATENAME(WEEKDAY, d.ride_date)    AS day_name
FROM fact_booking AS f
JOIN dim_customer       AS c  ON c.ride_key  = f.ride_key
JOIN dim_booking_status AS bs ON bs.ride_key = f.ride_key
JOIN dim_vehicle        AS v  ON v.ride_key  = f.ride_key
JOIN dim_location       AS l  ON l.ride_key  = f.ride_key
JOIN dim_payment_method AS pm ON pm.ride_key = f.ride_key
JOIN dim_booking_reason AS r  ON r.ride_key  = f.ride_key
JOIN dim_date           AS d  ON d.ride_key  = f.ride_key
JOIN dim_time           AS t  ON t.ride_key  = f.ride_key;
GO

-------------------------------------------------------------------------------
-- Overview

-- 1.(Booking Status)

SELECT
    booking_status,
    COUNT(*) AS total_rides
FROM rides_final
GROUP BY booking_status
ORDER BY total_rides DESC;

-- 2. (Vehicle Type)

SELECT
    vehicle_type,
    COUNT(*) AS ride_count
FROM rides_final
GROUP BY vehicle_type
ORDER BY ride_count DESC;

-- 3. (Payment Method)

SELECT
    payment_method,
    COUNT(*) AS usage_count
FROM rides_final
WHERE booking_status = 'Completed'
  AND payment_method IS NOT NULL
GROUP BY payment_method
ORDER BY usage_count DESC;
GO

-- 4.  (KPIs)

SELECT
    COUNT(*) AS completed_rides,
    ROUND(SUM(booking_value), 2) AS total_revenue,
    ROUND(AVG(booking_value), 2) AS avg_fare
FROM rides_final
WHERE booking_status = 'Completed';

SELECT COUNT(*) AS raw_rows FROM fact_booking;


-- 5.  (Revenue per Vehicle) 
SELECT
    vehicle_type,
    ROUND(SUM(booking_value) / 1000000.0, 2) AS revenue_million,
    ROUND(AVG(booking_value), 2)             AS avg_fare
FROM rides_final
WHERE booking_status = 'Completed'
GROUP BY vehicle_type
ORDER BY revenue_million DESC;

-- 6.  (Cancellation Rate)

SELECT
    vehicle_type,
    COUNT(*) AS total_rides,
    SUM(CASE WHEN booking_status LIKE 'Cancelled%' THEN 1 ELSE 0 END) AS cancelled_rides,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'Cancelled by Customer' THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS customer_cancel_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'Cancelled by Driver'   THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS driver_cancel_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'No Driver Found'       THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS no_driver_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status LIKE 'Cancelled%'         THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS cancel_pct
FROM rides_final
GROUP BY vehicle_type
ORDER BY cancel_pct DESC;

-- 15. (Driver Rating)

SELECT
    vehicle_type,
    ROUND(AVG(driver_rating), 2) AS avg_driver_rating
FROM rides_final
WHERE booking_status = 'Completed'
GROUP BY vehicle_type
ORDER BY avg_driver_rating DESC;


-- 7.  (Top Routes)

SELECT TOP 10
    pickup_location,
    drop_location,
    COUNT(*) AS completed_rides
FROM rides_final
WHERE booking_status = 'Completed'
GROUP BY pickup_location, drop_location
ORDER BY completed_rides DESC;

-- 13.  (Pickup Cancel Rate, min 100 rides)

SELECT TOP 10
    pickup_location,
    COUNT(*) AS total_rides,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'Cancelled by Customer' THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS customer_cancel_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'Cancelled by Driver'   THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS driver_cancel_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'No Driver Found'       THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS no_driver_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status LIKE 'Cancelled%'         THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS cancel_pct
FROM rides_final
GROUP BY pickup_location
HAVING COUNT(*) >= 100
ORDER BY cancel_pct DESC;

-- 8.  (Cancel Reasons)

SELECT
    customer_cancel_reason,
    COUNT(*) AS total
FROM rides_final
WHERE booking_status = 'Cancelled by Customer'
GROUP BY customer_cancel_reason
ORDER BY total DESC;

-- 11.  (Hourly Cancel Rate)

SELECT
    booking_hour,
    COUNT(*) AS total_rides,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'Cancelled by Customer' THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS customer_cancel_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'Cancelled by Driver'   THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS driver_cancel_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'No Driver Found'       THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS no_driver_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status LIKE 'Cancelled%'         THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS cancel_pct
FROM rides_final
GROUP BY booking_hour
ORDER BY booking_hour;


SELECT
    vehicle_type,
    CAST(ROUND(AVG(avg_vtat), 2) AS DECIMAL(5,2))  AS avg_waiting_time,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'Cancelled by Customer' THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS customer_cancel_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'Cancelled by Driver'   THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS driver_cancel_pct,
    CAST(ROUND(100.0 * SUM(CASE WHEN booking_status = 'No Driver Found'       THEN 1 ELSE 0 END) / COUNT(*), 2) AS DECIMAL(5,2)) AS no_driver_pct
FROM rides_final
GROUP BY vehicle_type
ORDER BY avg_waiting_time DESC;


-- 14. (Customer Frequency)
SELECT
    rides_count,
    COUNT(*) AS number_of_customers
FROM (
    SELECT customer_id, COUNT(*) AS rides_count
    FROM rides_final
    GROUP BY customer_id
) AS t
GROUP BY rides_count
ORDER BY rides_count;


-- 9. (Monthly Trend)

SELECT
    booking_month,
    COUNT(*) AS total_rides
FROM rides_final
GROUP BY booking_month
ORDER BY booking_month;

-- 10. (Peak Hours)

SELECT
    booking_hour,
    COUNT(*) AS total_rides
FROM rides_final
GROUP BY booking_hour
ORDER BY total_rides DESC;

-- 16. (Distance Groups)

SELECT
    distance_group,
    COUNT(*) AS completed_rides,
    CAST(ROUND(AVG(booking_value), 2) AS DECIMAL(10,2)) AS avg_fare
FROM (
    SELECT
        CASE
            WHEN ride_distance <= 5  THEN N'0-5 km'
            WHEN ride_distance <= 15 THEN N'5-15 km'
            WHEN ride_distance <= 30 THEN N'15-30 km'
            ELSE N'30+ km'
        END AS distance_group,
        booking_value
    FROM rides_final
    WHERE booking_status = 'Completed'
) AS d
GROUP BY distance_group
ORDER BY completed_rides DESC;

-- 17.  (Revenue by Day)

SELECT
    day_name,
    ROUND(SUM(booking_value), 2) AS revenue
FROM rides_final
WHERE booking_status = 'Completed'
GROUP BY day_name
ORDER BY revenue DESC;
GO

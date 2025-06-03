CREATE TABLE "Users" (
  "id" integer PRIMARY KEY,
  "username" varchar,
  "email" varchar(50),
  "password" varchar
);

CREATE TABLE "Goals" (
  "user_id" integer,
  "date" timestamp,
  "type" varchar(20) CHECK ("type" IN ('saving', 'expense', 'investment')),
  "value" decimal(5,2),
  PRIMARY KEY ("user_id", "date")
);

CREATE TABLE "Income" (
  "date" timestamp,
  "user_id" integer,
  "amount" integer,
  PRIMARY KEY ("date", "user_id")
);

CREATE TABLE "Expenses" (
  "date" timestamp,
  "user_id" integer,
  "amount" integer,
  "category" varchar,
  PRIMARY KEY ("date", "user_id")
);

CREATE TABLE "Savings" (
  "date" timestamp,
  "user_id" integer,
  "amount" integer,
  "category" varchar,
  PRIMARY KEY ("date", "user_id")
);

CREATE TABLE "Investments" (
  "date" timestamp,
  "user_id" integer,
  "amount" integer,
  "category" varchar,
  PRIMARY KEY ("date", "user_id")
);

ALTER TABLE "Goals" ADD FOREIGN KEY ("user_id") REFERENCES "Users" ("id");

ALTER TABLE "Income" ADD FOREIGN KEY ("user_id") REFERENCES "Users" ("id");

ALTER TABLE "Expenses" ADD FOREIGN KEY ("user_id") REFERENCES "Users" ("id");

ALTER TABLE "Savings" ADD FOREIGN KEY ("user_id") REFERENCES "Users" ("id");

ALTER TABLE "Investments" ADD FOREIGN KEY ("user_id") REFERENCES "Users" ("id");

select * FROM "Users";

DELETE FROM "Users";

-- Insertar usuarios
INSERT INTO "Users" ("id", "username", "email", "password") VALUES 
(1, 'juan123', 'juan@example.com', 'clave123'), -- password: clave123
(2, 'maria456', 'maria@example.com', 'pass456'), -- password: pass456
(3, 'carlos789', 'carlos@example.com', 'segura789'); -- password: segura789

-- Insertar metas financieras con fechas diferentes
INSERT INTO "Goals" ("user_id", "date", "type", "value") VALUES
-- Metas de Juan (actualizadas trimestralmente)
(1, '2025-01-01 08:00:00', 'expense', 50.00),
(1, '2025-01-02 08:00:00', 'saving', 30.00),
(1, '2025-01-03 08:00:00', 'investment', 20.00),
(1, '2025-04-01 09:15:00', 'expense', 45.00),
(1, '2025-04-02 09:15:00', 'saving', 35.00),
(1, '2025-04-03 09:15:00', 'investment', 20.00),

-- Metas de María (actualizadas mensualmente)
(2, '2025-01-01 10:30:00', 'expense', 60.00),
(2, '2025-01-02 10:30:00', 'saving', 25.00),
(2, '2025-01-03 10:30:00', 'investment', 15.00),
(2, '2025-02-01 11:45:00', 'expense', 55.00),
(2, '2025-02-02 11:45:00', 'saving', 30.00),
(2, '2025-02-03 11:45:00', 'investment', 15.00),

-- Metas de Carlos (actualizadas bimestralmente)
(3, '2025-01-01 14:20:00', 'expense', 40.00),
(3, '2025-01-02 14:20:00', 'saving', 35.00),
(3, '2025-01-03 14:20:00', 'investment', 25.00),
(3, '2025-03-01 16:10:00', 'expense', 35.00),
(3, '2025-03-02 16:10:00', 'saving', 40.00),
(3, '2025-03-03 16:10:00', 'investment', 25.00);

-- Insertar ingresos con fechas diferentes (días variables de cada mes)
INSERT INTO "Income" ("date", "user_id", "amount") VALUES
-- Ingresos de Juan (días 5-15 de cada mes)
('2025-01-05 09:00:00', 1, 250000),
('2025-02-12 09:30:00', 1, 255000),
('2025-03-08 10:00:00', 1, 260000),

-- Ingresos de María (días 10-20 de cada mes)
('2025-01-15 11:15:00', 2, 350000),
('2025-02-18 11:45:00', 2, 355000),
('2025-03-20 12:00:00', 2, 360000),

-- Ingresos de Carlos (finales de mes)
('2025-01-28 15:30:00', 3, 450000),
('2025-02-25 16:00:00', 3, 455000),
('2025-03-30 16:30:00', 3, 460000);

-- Insertar gastos con fechas distribuidas
INSERT INTO "Expenses" ("date", "user_id", "amount", "category") VALUES
-- Gastos de Juan (distribuidos semanalmente)
('2025-01-07 08:30:00', 1, 50000, 'vivienda'),
('2025-01-14 12:15:00', 1, 30000, 'alimentación'),
('2025-01-21 18:00:00', 1, 20000, 'transporte'),
('2025-02-04 09:45:00', 1, 55000, 'vivienda'),
('2025-02-11 13:30:00', 1, 35000, 'alimentación'),

-- Gastos de María (días variables)
('2025-01-03 10:00:00', 2, 80000, 'vivienda'),
('2025-01-17 14:20:00', 2, 40000, 'salud'),
('2025-02-09 16:45:00', 2, 85000, 'vivienda'),
('2025-02-22 19:10:00', 2, 45000, 'educación'),

-- Gastos de Carlos (fines de semana)
('2025-01-11 12:00:00', 3, 70000, 'vivienda'),
('2025-01-25 15:45:00', 3, 50000, 'entretenimiento'),
('2025-02-08 11:30:00', 3, 75000, 'vivienda'),
('2025-02-22 17:20:00', 3, 60000, 'ropa');

-- Insertar ahorros con fechas diferentes
INSERT INTO "Savings" ("date", "user_id", "amount", "category") VALUES
-- Ahorros de Juan (días 25-30)
('2025-01-25 16:00:00', 1, 75000, 'fondo de emergencia'),
('2025-02-27 17:15:00', 1, 80000, 'fondo de emergencia'),
('2025-03-29 18:30:00', 1, 85000, 'fondo de emergencia'),

-- Ahorros de María (días 15)
('2025-01-15 12:30:00', 2, 90000, 'jubilación'),
('2025-02-15 13:45:00', 2, 95000, 'jubilación'),
('2025-03-15 14:00:00', 2, 100000, 'jubilación'),

-- Ahorros de Carlos (días 5)
('2025-01-05 09:15:00', 3, 100000, 'vacaciones'),
('2025-02-05 10:30:00', 3, 105000, 'vacaciones'),
('2025-03-05 11:45:00', 3, 110000, 'vacaciones');

-- Insertar inversiones con fechas variables
INSERT INTO "Investments" ("date", "user_id", "amount", "category") VALUES
-- Inversiones de Juan (días 10)
('2025-01-10 14:00:00', 1, 50000, 'acciones'),
('2025-02-10 15:15:00', 1, 55000, 'acciones'),
('2025-03-10 16:30:00', 1, 60000, 'acciones'),

-- Inversiones de María (días 20)
('2025-01-20 10:45:00', 2, 60000, 'bienes raíces'),
('2025-02-20 11:00:00', 2, 65000, 'bienes raíces'),
('2025-03-20 12:15:00', 2, 70000, 'bienes raíces'),

-- Inversiones de Carlos (días 1)
('2025-01-01 08:00:00', 3, 70000, 'fondo de inversión'),
('2025-02-01 09:15:00', 3, 75000, 'fondo de inversión'),
('2025-03-01 10:30:00', 3, 80000, 'fondo de inversión');


CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE "Users" (
  "id" UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  "username" VARCHAR,
  "email" VARCHAR(50),
  "password" VARCHAR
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
select * FROM "Expenses";
select * FROM "Expenses";
select * FROM "Income";
select * FROM "Goals";

DELETE FROM "Users";
CREATE TABLE users (
 user_id BIGINT PRIMARY KEY, variant TEXT NOT NULL CHECK (variant IN ('control','treatment')),
 signup DATE NOT NULL, view BOOLEAN NOT NULL, cart BOOLEAN NOT NULL,
 checkout BOOLEAN NOT NULL, purchase BOOLEAN NOT NULL, revenue NUMERIC(12,2) NOT NULL,
 CHECK (NOT cart OR view), CHECK (NOT checkout OR cart), CHECK (NOT purchase OR checkout),
 CHECK (revenue >= 0 AND (purchase OR revenue = 0))
);
CREATE TABLE visits (user_id BIGINT REFERENCES users(user_id), visit_date DATE NOT NULL, PRIMARY KEY(user_id,visit_date));

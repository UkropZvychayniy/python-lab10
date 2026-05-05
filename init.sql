-- Орендарі
CREATE TABLE renters (
    renter_id SERIAL PRIMARY KEY,
    company_name VARCHAR(150) NOT NULL,
    director VARCHAR(100),
    phone VARCHAR(20)
);

-- Приміщення
CREATE TABLE premises (
    premise_id SERIAL PRIMARY KEY,
    area NUMERIC(8,2),
    rent_per_m2 NUMERIC(10,2),
    floor INTEGER,
    has_phone BOOLEAN,
    renovation VARCHAR(50) CHECK (renovation IN ('звичайне', 'поліпшене', 'євро'))
);

-- Договори оренди
CREATE TABLE leases (
    lease_id SERIAL PRIMARY KEY,
    start_date DATE NOT NULL,
    duration_days INTEGER,
    purpose VARCHAR(50) CHECK (purpose IN ('офіс', 'кіоск', 'склад')),
    renter_id INTEGER REFERENCES renters(renter_id),
    premise_id INTEGER REFERENCES premises(premise_id)
);
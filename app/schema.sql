-- Divas saistītas tabulas: meistari (1) --- (daudzi) pasutijumi
CREATE TABLE IF NOT EXISTS meistari (
    id              SERIAL PRIMARY KEY,
    vards           TEXT NOT NULL CHECK (length(trim(vards)) > 0),
    specializacija  TEXT NOT NULL CHECK (length(trim(specializacija)) > 0)
);

CREATE TABLE IF NOT EXISTS pasutijumi (
    id          SERIAL PRIMARY KEY,
    auto_numurs TEXT NOT NULL,
    marka       TEXT NOT NULL,
    problema    TEXT NOT NULL,
    statuss     TEXT NOT NULL CHECK (statuss IN ('atverts', 'darba', 'gaida_detalas', 'pabeigts')),
    prioritate  TEXT NOT NULL CHECK (prioritate IN ('zema', 'normala', 'augsta')),
    cena        NUMERIC(8, 2) NOT NULL CHECK (cena >= 0),
    datums      DATE NOT NULL,
    meistara_id INTEGER NOT NULL REFERENCES meistari (id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_pasutijumi_numurs ON pasutijumi (auto_numurs);
CREATE INDEX IF NOT EXISTS idx_pasutijumi_meistars ON pasutijumi (meistara_id);

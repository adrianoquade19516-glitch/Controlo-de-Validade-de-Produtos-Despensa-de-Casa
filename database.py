CREATE TABLE IF NOT EXISTS dispensa (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    categoria TEXT NOT NULL,
    quantidade INTEGER NOT NULL CHECK(quantidade >= 0),
    unidade TEXT NOT NULL DEFAULT 'un',
    data_validade TEXT NOT NULL
);

INSERT INTO dispensa(nome,categoria,quantidade,unidade, data_validade) VALUES 
('Chocapic', 'Cereais', 15, 'cx', '2026-12-31'),
('Estrelitas', 'cereais',16, 'cx','2026-11-27'), 
('Leite Meio Gordo', 'Laticínios', 24, 'L', '2026-08-15'),
('Arroz Agulha', 'Mercearia', 30, 'kg', '2027-05-20');

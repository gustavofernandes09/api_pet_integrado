-- SQLite Schema para Adoção de Pets

-- 1. Tabela de Usuários
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    perfil TEXT CHECK(perfil IN ('adotante', 'responsavel', 'admin')) NOT NULL DEFAULT 'adotante',
    telefone TEXT NOT NULL,
    cidade TEXT NOT NULL,
    tipo_moradia TEXT NULL,
    outros_animais INTEGER DEFAULT 0,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Tabela de Pets
CREATE TABLE IF NOT EXISTS pets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    responsavel_id INTEGER NOT NULL,
    nome TEXT NOT NULL,
    especie TEXT NOT NULL,
    raca TEXT DEFAULT 'SRD',
    idade_meses INTEGER NOT NULL,
    porte TEXT CHECK(porte IN ('pequeno', 'medio', 'grande')) NOT NULL,
    sexo TEXT CHECK(sexo IN ('M', 'F')) NOT NULL,
    castrado INTEGER DEFAULT 0,
    vacinas TEXT,
    descricao TEXT,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    status TEXT CHECK(status IN ('disponivel', 'em_processo', 'adotado')) DEFAULT 'disponivel',
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (responsavel_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

-- 3. Tabela de Fotos por Pet
CREATE TABLE IF NOT EXISTS pet_fotos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pet_id INTEGER NOT NULL,
    url_foto TEXT NOT NULL,
    principal INTEGER DEFAULT 0,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
);

-- 4. Tabela de Pedidos de Adoção
CREATE TABLE IF NOT EXISTS pedidos_adocao (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pet_id INTEGER NOT NULL,
    adotante_id INTEGER NOT NULL,
    mensagem TEXT NOT NULL,
    status TEXT CHECK(status IN ('pendente', 'aceito', 'recusado')) DEFAULT 'pendente',
    data_pedido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    FOREIGN KEY (adotante_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

-- 5. Tabela de Favoritos
CREATE TABLE IF NOT EXISTS favoritos (
    usuario_id INTEGER,
    pet_id INTEGER,
    PRIMARY KEY (usuario_id, pet_id),
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
);
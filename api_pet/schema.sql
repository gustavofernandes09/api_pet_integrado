CREATE DATABASE IF NOT EXISTS adocao_pets 
CHARACTER SET utf8mb4 --salvar qualquer caractere. Acentos, símbolos e emojis. --
COLLATE utf8mb4_unicode_ci; --Define as regras de ordenação e comparação de texto, não diferencia maiúsculas de minúsculas nas comparações. --
USE adocao_pets;

-- 1. Tabela de Usuários (Adotantes, Responsáveis e Admin)
CREATE TABLE usuarios 
(
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    perfil ENUM('adotante', 'responsavel', 'admin') NOT NULL DEFAULT 'adotante', 
    telefone VARCHAR(20) NOT NULL,
    cidade VARCHAR(100) NOT NULL,
    tipo_moradia VARCHAR(50) NULL,
    outros_animais BOOLEAN DEFAULT FALSE,
);

-- 2. Tabela de Pets
CREATE TABLE pets 
(
    id INT AUTO_INCREMENT PRIMARY KEY,
    responsavel_id INT NOT NULL,
    nome VARCHAR(80) NOT NULL,
    especie VARCHAR(50) NOT NULL,
    raca VARCHAR(80) DEFAULT 'SRD',
    idade_meses INT NOT NULL,
    porte ENUM('pequeno', 'medio', 'grande') NOT NULL,
    sexo ENUM('M', 'F') NOT NULL,
    castrado BOOLEAN DEFAULT FALSE,
    vacinas VARCHAR(255),
    descricao TEXT,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    status ENUM('disponivel', 'em_processo', 'adotado') DEFAULT 'disponivel',
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (responsavel_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

-- 3. Tabela de Fotos por Pet 
CREATE TABLE pet_fotos 
(
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    url_foto VARCHAR(255) NOT NULL,
    principal BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
);

-- 4. Tabela de Pedidos de Adoção (Relacionamento N:N com atributos)
CREATE TABLE pedidos_adocao 
(
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    adotante_id INT NOT NULL,
    mensagem TEXT NOT NULL,
    status ENUM('pendente', 'aceito', 'recusado') DEFAULT 'pendente',
    data_pedido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    FOREIGN KEY (adotante_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

-- 5. Tabela de Favoritos (Relacionamento N:N puro)
CREATE TABLE favoritos 
(
    usuario_id INT NOT NULL,
    pet_id INT NOT NULL,
    PRIMARY KEY (usuario_id, pet_id),
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
);
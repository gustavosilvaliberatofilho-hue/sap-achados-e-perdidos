-- =====================================================================
-- SAP — Sistema de Achados e Perdidos / Gestão de Itens e Pertences
-- SADI — IFMA Campus Caxias (SQLite 3)
-- Alinhado ao Documento de Visão v2.0 (F01–F07 / RN01–RN12)
-- =====================================================================

PRAGMA foreign_keys = ON;

-- ---------- Perfis e Usuários (F01, RN01, RN02, RN03) ----------
CREATE TABLE perfil (
    id_perfil INTEGER PRIMARY KEY AUTOINCREMENT,
    nome      TEXT NOT NULL UNIQUE
              CHECK (nome IN ('COMUNIDADE', 'ADMIN_SADI')) -- RN01
);

CREATE TABLE usuario (
    id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
    nome       TEXT NOT NULL,
    matricula  TEXT NOT NULL UNIQUE,
    email      TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    ativo      INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1)),
    id_perfil  INTEGER NOT NULL REFERENCES perfil(id_perfil)
);

-- ---------- Locais do Campus (RN01) ----------
CREATE TABLE local (
    id_local  INTEGER PRIMARY KEY AUTOINCREMENT,
    nome      TEXT NOT NULL UNIQUE,
    descricao TEXT
);

-- ---------- Objetos Encontrados (F02, F03, F05, F07 / RN01–RN04, RN07, RN09, RN12) ----------
CREATE TABLE objeto (
    id_objeto            INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao            TEXT NOT NULL,
    data_encontrado      TEXT NOT NULL, -- Formato ISO: AAAA-MM-DD (RN01)
    observacoes          TEXT,
    status_atual         TEXT NOT NULL DEFAULT 'PENDENTE_CONFIRMACAO'
                         CHECK (status_atual IN ('PENDENTE_CONFIRMACAO', 'DISPONIVEL', 'SOLICITADO', 'RETIRADO', 'RECUSADO')), -- RN04, RN07, RN10
    id_usuario_cadastro  INTEGER NOT NULL REFERENCES usuario(id_usuario),
    id_usuario_validador INTEGER REFERENCES usuario(id_usuario), -- Confirmado pelo SADI (F03, F05)
    id_local             INTEGER NOT NULL REFERENCES local(id_local),
    criado_em            TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ---------- Mídias / Fotos e Vídeos (F03 / RN01) ----------
CREATE TABLE midia (
    id_midia        INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo_midia      TEXT NOT NULL CHECK (tipo_midia IN ('FOTO', 'VIDEO')),
    caminho_arquivo TEXT NOT NULL,
    data_envio      TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_objeto       INTEGER NOT NULL REFERENCES objeto(id_objeto) ON DELETE CASCADE
);

-- ---------- Avisos de Perda pela Comunidade (Visão: avisar perda / RN01) ----------
CREATE TABLE aviso_perda (
    id_aviso       INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao      TEXT NOT NULL,
    data_perda     TEXT NOT NULL, -- Formato ISO: AAAA-MM-DD
    data_registro  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    situacao_aviso TEXT NOT NULL DEFAULT 'ABERTO'
                   CHECK (situacao_aviso IN ('ABERTO', 'LOCALIZADO', 'ENCERRADO')),
    id_usuario     INTEGER NOT NULL REFERENCES usuario(id_usuario),
    id_local       INTEGER REFERENCES local(id_local),
    id_objeto      INTEGER REFERENCES objeto(id_objeto)
);

-- ---------- Solicitações e Retiradas / Devoluções (F04, F05, F06 / RN05–RN07) ----------
CREATE TABLE solicitacao_retirada (
    id_solicitacao         INTEGER PRIMARY KEY AUTOINCREMENT,
    data_solicitacao       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status_solicitacao     TEXT NOT NULL DEFAULT 'PENDENTE'
                           CHECK (status_solicitacao IN ('PENDENTE', 'APROVADA', 'RECUSADA', 'CONCLUIDA')),
    observacoes            TEXT,
    id_objeto              INTEGER NOT NULL REFERENCES objeto(id_objeto),
    id_usuario_solicitando INTEGER NOT NULL REFERENCES usuario(id_usuario),
    id_usuario_analista    INTEGER REFERENCES usuario(id_usuario)
);

CREATE TABLE retirada (
    id_retirada         INTEGER PRIMARY KEY AUTOINCREMENT,
    data_hora_retirada  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    observacao          TEXT,
    id_solicitacao      INTEGER NOT NULL UNIQUE REFERENCES solicitacao_retirada(id_solicitacao),
    id_objeto           INTEGER NOT NULL REFERENCES objeto(id_objeto),
    matricula_retirante TEXT NOT NULL, -- Vincula à matrícula da pessoa que retirou (RN05, RN06)
    id_usuario_sadi     INTEGER NOT NULL REFERENCES usuario(id_usuario)
);

-- ---------- Histórico de Alterações (F06, F07 / RN06, RN12) ----------
CREATE TABLE historico_alteracao (
    id_historico   INTEGER PRIMARY KEY AUTOINCREMENT,
    data_hora      TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    campo_alterado TEXT NOT NULL,
    valor_anterior TEXT,
    valor_novo     TEXT,
    id_usuario     INTEGER NOT NULL REFERENCES usuario(id_usuario),
    id_objeto      INTEGER REFERENCES objeto(id_objeto),
    id_retirada    INTEGER REFERENCES retirada(id_retirada),
    CHECK (id_objeto IS NOT NULL OR id_retirada IS NOT NULL)
);

-- Garante que o histórico não seja adulterado ou apagado (RN12, RN16)
CREATE TRIGGER trg_historico_sem_update
BEFORE UPDATE ON historico_alteracao
BEGIN
    SELECT RAISE(ABORT, 'historico_alteracao é imutável (RN12, RN16)');
END;

CREATE TRIGGER trg_historico_sem_delete
BEFORE DELETE ON historico_alteracao
BEGIN
    SELECT RAISE(ABORT, 'historico_alteracao é imutável (RN12, RN16)');
END;

-- ---------- Índices para Consultas e Desempenho (RN06, RN10, RN11) ----------
CREATE INDEX idx_objeto_status   ON objeto (status_atual);
CREATE INDEX idx_objeto_local    ON objeto (id_local);
CREATE INDEX idx_midia_objeto    ON midia (id_objeto);
CREATE INDEX idx_solicitacao_obj ON solicitacao_retirada (id_objeto);
CREATE INDEX idx_retirada_mat    ON retirada (matricula_retirante);
CREATE INDEX idx_historico_obj   ON historico_alteracao (id_objeto);
import json
import re
import shutil
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

from config import APP_DATA_DIR, BACKUP_DIR, DB_PATH, LEGACY_DB_PATH


ClienteTuple = Tuple[
    int,
    str,
    Optional[str],
    Optional[str],
    Optional[str],
    Optional[str],
    Optional[str],
    Optional[str],
    Optional[str],
    str,
]


@dataclass
class Cliente:
    id: int
    nome: str
    empresa: Optional[str]
    telefone: Optional[str]
    whatsapp: Optional[str]
    email: Optional[str]
    instagram: Optional[str]
    cidade: Optional[str]
    observacao: Optional[str]
    criado_em: str

    def __iter__(self):
        return iter(
            (
                self.id,
                self.nome,
                self.empresa,
                self.telefone,
                self.whatsapp,
                self.email,
                self.instagram,
                self.cidade,
                self.observacao,
                self.criado_em,
            )
        )

    def __getitem__(self, index):
        return (
            self.id,
            self.nome,
            self.empresa,
            self.telefone,
            self.whatsapp,
            self.email,
            self.instagram,
            self.cidade,
            self.observacao,
            self.criado_em,
        )[index]

    def __len__(self):
        return 10


@dataclass
class Produto:
    id: int
    nome: str
    valor_unitario: float
    criado_em: str


@dataclass
class Orcamento:
    id: int
    numero: str
    cliente_id: int
    cliente_nome: str
    descricao: Optional[str]
    servicos: List[dict]
    quantidade: int
    valor_unitario: float
    desconto: float
    valor_total: float
    prazo: Optional[str]
    validade: Optional[str]
    forma_pagamento: Optional[str]
    observacoes: Optional[str]
    status: str
    criado_em: str
    versao: int = 1
    aceito_por: Optional[str] = None
    aceito_em: Optional[str] = None


@dataclass
class Pedido:
    id: int
    pedido_numero: str
    orcamento_id: Optional[int]
    orcamento_numero: Optional[str]
    cliente_id: int
    cliente_nome: str
    descricao: Optional[str]
    servicos: List[dict]
    valor_total: float
    valor_recebido: float
    saldo_pendente: float
    data_inicio: Optional[str]
    prazo: Optional[str]
    prioridade: Optional[str]
    status: str
    observacoes: Optional[str]
    checklist: List[dict]
    criado_em: str


@dataclass
class OrcamentoVersao:
    id: int
    orcamento_id: int
    versao: int
    dados: dict
    criado_em: str


@dataclass
class Pagamento:
    id: int
    pedido_id: int
    valor: float
    forma: str
    data_pagamento: str
    observacao: Optional[str]
    criado_em: str


@dataclass
class Usuario:
    id: int
    nome: str
    usuario: str
    senha_hash: str
    senha_salt: str
    recuperacao_hash: str
    recuperacao_salt: str
    perfil: str
    ativo: bool
    criado_em: str
    ultimo_acesso: Optional[str]


@dataclass
class PersonalizacaoLote:
    id: int
    pedido_id: Optional[int]
    pedido_numero: Optional[str]
    cliente_nome: Optional[str]
    nome: str
    status: str
    pasta_saida: Optional[str]
    criado_em: str
    atualizado_em: str


@dataclass
class PersonalizacaoItem:
    id: int
    lote_id: int
    ordem: int
    nome: str
    numero: str
    tamanho: Optional[str]
    status: str
    arquivo_cdr: Optional[str]
    arquivo_pdf: Optional[str]
    arquivo_png: Optional[str]
    erro: Optional[str]
    criado_em: str


def _ensure_database_dir() -> None:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)


def _ensure_app_dirs() -> None:
    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)


def _migrate_legacy_db() -> None:
    if LEGACY_DB_PATH.exists() and not Path(DB_PATH).exists():
        _ensure_app_dirs()
        shutil.copy2(LEGACY_DB_PATH, DB_PATH)


def init_db() -> None:
    _ensure_app_dirs()
    _migrate_legacy_db()
    _ensure_database_dir()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                telefone TEXT,
                whatsapp TEXT,
                email TEXT,
                instagram TEXT,
                empresa TEXT,
                cidade TEXT,
                observacao TEXT,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL COLLATE NOCASE UNIQUE,
                valor_unitario REAL NOT NULL DEFAULT 0.0,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS orcamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero TEXT NOT NULL UNIQUE,
                cliente_id INTEGER NOT NULL,
                descricao TEXT,
                servicos TEXT NOT NULL,
                quantidade INTEGER NOT NULL,
                valor_unitario REAL NOT NULL,
                desconto REAL NOT NULL,
                valor_total REAL NOT NULL,
                prazo TEXT,
                validade TEXT,
                forma_pagamento TEXT,
                observacoes TEXT,
                status TEXT NOT NULL DEFAULT 'Rascunho',
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(cliente_id) REFERENCES clientes(id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pedido_numero TEXT NOT NULL UNIQUE,
                orcamento_id INTEGER,
                orcamento_numero TEXT,
                cliente_id INTEGER NOT NULL,
                cliente_nome TEXT NOT NULL,
                descricao TEXT,
                servicos TEXT NOT NULL,
                valor_total REAL NOT NULL,
                valor_recebido REAL NOT NULL DEFAULT 0.0,
                saldo_pendente REAL NOT NULL DEFAULT 0.0,
                data_inicio TEXT,
                prazo TEXT,
                prioridade TEXT,
                status TEXT NOT NULL DEFAULT 'Aguardando pagamento',
                observacoes TEXT,
                checklist TEXT,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(cliente_id) REFERENCES clientes(id),
                FOREIGN KEY(orcamento_id) REFERENCES orcamentos(id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS orcamento_versoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                orcamento_id INTEGER NOT NULL,
                versao INTEGER NOT NULL,
                dados TEXT NOT NULL,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(orcamento_id) REFERENCES orcamentos(id),
                UNIQUE(orcamento_id, versao)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS pagamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pedido_id INTEGER NOT NULL,
                valor REAL NOT NULL,
                forma TEXT NOT NULL,
                data_pagamento TEXT NOT NULL,
                observacao TEXT,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(pedido_id) REFERENCES pedidos(id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                usuario TEXT NOT NULL COLLATE NOCASE UNIQUE,
                senha_hash TEXT NOT NULL,
                senha_salt TEXT NOT NULL,
                recuperacao_hash TEXT NOT NULL,
                recuperacao_salt TEXT NOT NULL,
                perfil TEXT NOT NULL DEFAULT 'Administrador',
                ativo INTEGER NOT NULL DEFAULT 1,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                ultimo_acesso TEXT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS personalizacao_lotes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pedido_id INTEGER,
                nome TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Rascunho',
                pasta_saida TEXT,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                atualizado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(pedido_id) REFERENCES pedidos(id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS personalizacao_itens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lote_id INTEGER NOT NULL,
                ordem INTEGER NOT NULL,
                nome TEXT NOT NULL,
                numero TEXT NOT NULL,
                tamanho TEXT,
                status TEXT NOT NULL DEFAULT 'Pendente',
                arquivo_cdr TEXT,
                arquivo_pdf TEXT,
                arquivo_png TEXT,
                erro TEXT,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(lote_id)
                    REFERENCES personalizacao_lotes(id)
                    ON DELETE CASCADE
            )
            """
        )

        cursor.execute("PRAGMA table_info(clientes)")
        columns = [row[1] for row in cursor.fetchall()]
        for column_name, column_type in (
            ("telefone", "TEXT"),
            ("whatsapp", "TEXT"),
            ("email", "TEXT"),
            ("instagram", "TEXT"),
            ("empresa", "TEXT"),
            ("cidade", "TEXT"),
            ("observacao", "TEXT"),
        ):
            if column_name not in columns:
                cursor.execute(
                    f"ALTER TABLE clientes "
                    f"ADD COLUMN {column_name} {column_type}"
                )
        if "criado_em" not in columns:
            cursor.execute("ALTER TABLE clientes ADD COLUMN criado_em TEXT")

        cursor.execute("PRAGMA table_info(orcamentos)")
        columns = [row[1] for row in cursor.fetchall()]
        if "cliente_id" not in columns:
            cursor.execute(
                "ALTER TABLE orcamentos ADD COLUMN cliente_id INTEGER"
            )
        if "descricao" not in columns:
            cursor.execute(
                "ALTER TABLE orcamentos ADD COLUMN descricao TEXT"
            )
        if "numero" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN numero TEXT")
        if "servicos" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN servicos TEXT")
        if "quantidade" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN quantidade INTEGER")
        if "valor_unitario" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN valor_unitario REAL")
        if "desconto" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN desconto REAL")
        if "valor_total" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN valor_total REAL")
        if "prazo" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN prazo TEXT")
        if "validade" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN validade TEXT")
        if "forma_pagamento" not in columns:
            cursor.execute(
                "ALTER TABLE orcamentos "
                "ADD COLUMN forma_pagamento TEXT"
            )
        if "observacoes" not in columns:
            cursor.execute(
                "ALTER TABLE orcamentos ADD COLUMN observacoes TEXT"
            )
        if "status" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN status TEXT")
        if "criado_em" not in columns:
            cursor.execute("ALTER TABLE orcamentos ADD COLUMN criado_em TEXT")
        if "versao" not in columns:
            cursor.execute(
                "ALTER TABLE orcamentos "
                "ADD COLUMN versao INTEGER NOT NULL DEFAULT 1"
            )
        if "aceito_por" not in columns:
            cursor.execute(
                "ALTER TABLE orcamentos ADD COLUMN aceito_por TEXT"
            )
        if "aceito_em" not in columns:
            cursor.execute(
                "ALTER TABLE orcamentos ADD COLUMN aceito_em TEXT"
            )

        cursor.execute("PRAGMA table_info(pedidos)")
        columns = [row[1] for row in cursor.fetchall()]
        if "orcamento_id" not in columns:
            cursor.execute(
                "ALTER TABLE pedidos ADD COLUMN orcamento_id INTEGER"
            )
        if "pedido_numero" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN pedido_numero TEXT")
        if "orcamento_numero" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN orcamento_numero TEXT")
        if "cliente_id" not in columns:
            cursor.execute(
                "ALTER TABLE pedidos ADD COLUMN cliente_id INTEGER"
            )
        if "cliente_nome" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN cliente_nome TEXT")
        if "descricao" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN descricao TEXT")
        if "servicos" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN servicos TEXT")
        if "valor_total" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN valor_total REAL")
        if "valor_recebido" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN valor_recebido REAL DEFAULT 0.0")
        if "saldo_pendente" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN saldo_pendente REAL DEFAULT 0.0")
        if "data_inicio" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN data_inicio TEXT")
        if "prazo" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN prazo TEXT")
        if "prioridade" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN prioridade TEXT")
        if "status" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN status TEXT")
        if "observacoes" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN observacoes TEXT")
        if "checklist" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN checklist TEXT")
        if "criado_em" not in columns:
            cursor.execute("ALTER TABLE pedidos ADD COLUMN criado_em TEXT")

        # Os índices precisam ser criados somente depois das migrações.
        # Em bancos antigos, colunas como email ainda não existem quando
        # o aplicativo começa a atualização.
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_clientes_nome "
            "ON clientes(nome)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_clientes_email "
            "ON clientes(email)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_clientes_telefone "
            "ON clientes(telefone)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_clientes_whatsapp "
            "ON clientes(whatsapp)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_produtos_nome "
            "ON produtos(nome)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_orcamentos_numero "
            "ON orcamentos(numero)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_orcamentos_status "
            "ON orcamentos(status)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_pedidos_numero "
            "ON pedidos(pedido_numero)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_orcamento_versoes_orcamento "
            "ON orcamento_versoes(orcamento_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_pagamentos_pedido "
            "ON pagamentos(pedido_id)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_usuarios_login "
            "ON usuarios(usuario COLLATE NOCASE)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_personalizacao_lotes_pedido "
            "ON personalizacao_lotes(pedido_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_personalizacao_itens_lote "
            "ON personalizacao_itens(lote_id)"
        )

        cursor.execute(
            "UPDATE clientes SET criado_em = CURRENT_TIMESTAMP WHERE criado_em IS NULL"
        )
        cursor.execute(
            """
            SELECT
                id, cliente_id, descricao, servicos, quantidade,
                valor_unitario, desconto, valor_total, prazo,
                validade, forma_pagamento, observacoes, status,
                criado_em, COALESCE(versao, 1), aceito_por, aceito_em
            FROM orcamentos
            """
        )
        for row in cursor.fetchall():
            snapshot = {
                "cliente_id": row[1],
                "descricao": row[2],
                "servicos": _parse_servicos(row[3]),
                "quantidade": row[4],
                "valor_unitario": row[5],
                "desconto": row[6],
                "valor_total": row[7],
                "prazo": row[8],
                "validade": row[9],
                "forma_pagamento": row[10],
                "observacoes": row[11],
                "status": row[12],
                "criado_em": row[13],
                "aceito_por": row[15],
                "aceito_em": row[16],
            }
            cursor.execute(
                """
                INSERT OR IGNORE INTO orcamento_versoes
                    (orcamento_id, versao, dados)
                VALUES (?, ?, ?)
                """,
                (
                    row[0],
                    int(row[14] or 1),
                    json.dumps(snapshot, ensure_ascii=False),
                ),
            )
        cursor.execute("PRAGMA user_version = 4")
        conn.commit()


def add_produto(
    nome: str,
    valor_unitario: float,
) -> int:
    init_db()

    nome_limpo = nome.strip()
    if not nome_limpo:
        raise ValueError("Informe o nome do produto.")

    if valor_unitario < 0:
        raise ValueError(
            "O valor do produto não pode ser negativo."
        )

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO produtos (
                nome,
                valor_unitario
            )
            VALUES (?, ?)
            """,
            (
                nome_limpo,
                float(valor_unitario),
            ),
        )
        conn.commit()
        return cursor.lastrowid


def update_produto(
    produto_id: int,
    nome: str,
    valor_unitario: float,
) -> int:
    init_db()

    nome_limpo = nome.strip()
    if not nome_limpo:
        raise ValueError("Informe o nome do produto.")

    if valor_unitario < 0:
        raise ValueError(
            "O valor do produto não pode ser negativo."
        )

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE produtos
            SET nome = ?, valor_unitario = ?
            WHERE id = ?
            """,
            (
                nome_limpo,
                float(valor_unitario),
                produto_id,
            ),
        )
        conn.commit()
        return cursor.rowcount


def delete_produto(produto_id: int) -> int:
    init_db()

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM produtos WHERE id = ?",
            (produto_id,),
        )
        conn.commit()
        return cursor.rowcount


def get_produtos(
    search: Optional[str] = None,
) -> Iterable[Produto]:
    init_db()

    query = """
        SELECT
            id,
            nome,
            valor_unitario,
            criado_em
        FROM produtos
    """
    parameters: Tuple = ()

    if search:
        query += " WHERE nome LIKE ?"
        parameters = (f"%{search.strip()}%",)

    query += " ORDER BY nome COLLATE NOCASE"

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(query, parameters)
        rows = cursor.fetchall()

        return [
            Produto(
                id=row[0],
                nome=row[1],
                valor_unitario=float(row[2] or 0.0),
                criado_em=row[3] or "",
            )
            for row in rows
        ]


def get_produto_por_id(
    produto_id: int,
) -> Optional[Produto]:
    init_db()

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                id,
                nome,
                valor_unitario,
                criado_em
            FROM produtos
            WHERE id = ?
            """,
            (produto_id,),
        )
        row = cursor.fetchone()

        if row is None:
            return None

        return Produto(
            id=row[0],
            nome=row[1],
            valor_unitario=float(row[2] or 0.0),
            criado_em=row[3] or "",
        )


def add_cliente(
    nome: str,
    empresa: Optional[str] = None,
    telefone: Optional[str] = None,
    whatsapp: Optional[str] = None,
    email: Optional[str] = None,
    instagram: Optional[str] = None,
    cidade: Optional[str] = None,
    observacao: Optional[str] = None,
) -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO clientes (nome, empresa, telefone, whatsapp, email, instagram, cidade, observacao)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                nome,
                empresa,
                telefone,
                whatsapp,
                email,
                instagram,
                cidade,
                observacao,
            ),
        )
        conn.commit()


def get_clientes(
    search: Optional[str] = None,
) -> Iterable[Cliente]:
    init_db()
    query = (
        "SELECT id, nome, empresa, telefone, whatsapp, email, instagram, cidade, observacao, criado_em "
        "FROM clientes"
    )
    parameters: Tuple = ()
    if search:
        query += (
            " WHERE nome LIKE ? OR telefone LIKE ? OR whatsapp LIKE ? OR email LIKE ? "
            "OR instagram LIKE ? OR empresa LIKE ? OR cidade LIKE ? OR observacao LIKE ?"
        )
        term = f"%{search.strip()}%"
        parameters = (term, term, term, term, term, term, term, term)
    query += " ORDER BY id DESC"

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(query, parameters)
        rows = cursor.fetchall()
        return [Cliente(*row) for row in rows]


def get_cliente_por_id(cliente_id: int) -> Optional[Cliente]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nome, empresa, telefone, whatsapp, email, instagram, cidade, observacao, criado_em "
            "FROM clientes WHERE id = ?",
            (cliente_id,),
        )
        row = cursor.fetchone()
        return Cliente(*row) if row else None


def update_cliente(
    cliente_id: int,
    nome: str,
    empresa: Optional[str] = None,
    telefone: Optional[str] = None,
    whatsapp: Optional[str] = None,
    email: Optional[str] = None,
    instagram: Optional[str] = None,
    cidade: Optional[str] = None,
    observacao: Optional[str] = None,
) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE clientes SET nome = ?, empresa = ?, telefone = ?, whatsapp = ?, email = ?, instagram = ?, cidade = ?, observacao = ? WHERE id = ?",
            (
                nome,
                empresa,
                telefone,
                whatsapp,
                email,
                instagram,
                cidade,
                observacao,
                cliente_id,
            ),
        )
        conn.commit()
        return cursor.rowcount


def delete_cliente(cliente_id: int) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
        conn.commit()
        return cursor.rowcount


def _parse_servicos(servicos_text: str) -> List[dict]:
    try:
        return json.loads(servicos_text)
    except (ValueError, TypeError):
        return []


def _registrar_versao_orcamento(
    cursor: sqlite3.Cursor,
    orcamento_id: int,
    versao: int,
) -> None:
    cursor.execute(
        """
        SELECT
            cliente_id, descricao, servicos, quantidade,
            valor_unitario, desconto, valor_total, prazo,
            validade, forma_pagamento, observacoes, status,
            criado_em, aceito_por, aceito_em
        FROM orcamentos
        WHERE id = ?
        """,
        (orcamento_id,),
    )
    row = cursor.fetchone()
    if row is None:
        return

    snapshot = {
        "cliente_id": row[0],
        "descricao": row[1],
        "servicos": _parse_servicos(row[2]),
        "quantidade": row[3],
        "valor_unitario": row[4],
        "desconto": row[5],
        "valor_total": row[6],
        "prazo": row[7],
        "validade": row[8],
        "forma_pagamento": row[9],
        "observacoes": row[10],
        "status": row[11],
        "criado_em": row[12],
        "aceito_por": row[13],
        "aceito_em": row[14],
    }
    cursor.execute(
        """
        INSERT OR REPLACE INTO orcamento_versoes
            (orcamento_id, versao, dados)
        VALUES (?, ?, ?)
        """,
        (
            orcamento_id,
            versao,
            json.dumps(snapshot, ensure_ascii=False),
        ),
    )


def get_next_orcamento_numero() -> str:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT numero FROM orcamentos ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
    if not row or not row[0]:
        return "ORC-0001"

    last = row[0]
    match = re.search(r"(\d+)$", last)
    if not match:
        return "ORC-0001"
    next_number = int(match.group(1)) + 1
    return f"ORC-{next_number:04d}"


def get_next_pedido_numero() -> str:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT pedido_numero FROM pedidos ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
    if not row or not row[0]:
        return "PED-0001"

    last = row[0]
    match = re.search(r"(\d+)$", last)
    if not match:
        return "PED-0001"
    next_number = int(match.group(1)) + 1
    return f"PED-{next_number:04d}"


def add_orcamento(
    numero: str,
    cliente_id: int,
    servicos: List[dict],
    descricao: Optional[str] = None,
    quantidade: int = 0,
    valor_unitario: float = 0.0,
    desconto: float = 0.0,
    valor_total: float = 0.0,
    prazo: Optional[str] = None,
    validade: Optional[str] = None,
    forma_pagamento: Optional[str] = None,
    observacoes: Optional[str] = None,
    status: str = "Rascunho",
) -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orcamentos (numero, cliente_id, descricao, servicos, quantidade, valor_unitario, desconto, valor_total, prazo, validade, forma_pagamento, observacoes, status)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                numero,
                cliente_id,
                descricao,
                json.dumps(servicos, ensure_ascii=False),
                quantidade,
                valor_unitario,
                desconto,
                valor_total,
                prazo,
                validade,
                forma_pagamento,
                observacoes,
                status,
            ),
        )
        orcamento_id = int(cursor.lastrowid)
        _registrar_versao_orcamento(
            cursor,
            orcamento_id=orcamento_id,
            versao=1,
        )
        conn.commit()
        return orcamento_id


def get_orcamentos(search: Optional[str] = None) -> Iterable[Orcamento]:
    init_db()
    query = (
        "SELECT o.id, o.numero, o.cliente_id, c.nome, o.descricao, o.servicos, o.quantidade, o.valor_unitario, "
        "o.desconto, o.valor_total, o.prazo, o.validade, o.forma_pagamento, o.observacoes, o.status, o.criado_em, "
        "COALESCE(o.versao, 1), o.aceito_por, o.aceito_em "
        "FROM orcamentos o "
        "LEFT JOIN clientes c ON c.id = o.cliente_id"
    )
    parameters: Tuple = ()
    if search:
        query += (
            " WHERE o.numero LIKE ? OR c.nome LIKE ? OR o.status LIKE ? OR o.forma_pagamento LIKE ? "
            "OR o.prazo LIKE ? OR o.validade LIKE ? OR o.observacoes LIKE ?"
        )
        term = f"%{search.strip()}%"
        parameters = (term, term, term, term, term, term, term)
    query += " ORDER BY o.id DESC"

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(query, parameters)
        rows = cursor.fetchall()
        return [
            Orcamento(
                id=row[0],
                numero=row[1],
                cliente_id=row[2],
                cliente_nome=row[3] or "",
                descricao=row[4],
                servicos=_parse_servicos(row[5]),
                quantidade=row[6],
                valor_unitario=row[7],
                desconto=row[8],
                valor_total=row[9],
                prazo=row[10],
                validade=row[11],
                forma_pagamento=row[12],
                observacoes=row[13],
                status=row[14],
                criado_em=row[15],
                versao=int(row[16] or 1),
                aceito_por=row[17],
                aceito_em=row[18],
            )
            for row in rows
        ]


def get_orcamento_por_id(orcamento_id: int) -> Optional[Orcamento]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT o.id, o.numero, o.cliente_id, c.nome, o.descricao, o.servicos, o.quantidade, o.valor_unitario, "
            "o.desconto, o.valor_total, o.prazo, o.validade, o.forma_pagamento, o.observacoes, o.status, o.criado_em, "
            "COALESCE(o.versao, 1), o.aceito_por, o.aceito_em "
            "FROM orcamentos o "
            "LEFT JOIN clientes c ON c.id = o.cliente_id "
            "WHERE o.id = ?",
            (orcamento_id,),
        )
        row = cursor.fetchone()
        if not row:
            return None
        return Orcamento(
            id=row[0],
            numero=row[1],
            cliente_id=row[2],
            cliente_nome=row[3] or "",
            descricao=row[4],
            servicos=_parse_servicos(row[5]),
            quantidade=row[6],
            valor_unitario=row[7],
            desconto=row[8],
            valor_total=row[9],
            prazo=row[10],
            validade=row[11],
            forma_pagamento=row[12],
            observacoes=row[13],
            status=row[14],
            criado_em=row[15],
            versao=int(row[16] or 1),
            aceito_por=row[17],
            aceito_em=row[18],
        )


def add_pedido(
    pedido_numero: str,
    orcamento_id: Optional[int],
    orcamento_numero: Optional[str],
    cliente_id: int,
    cliente_nome: str,
    descricao: Optional[str],
    servicos: List[dict],
    valor_total: float,
    valor_recebido: float = 0.0,
    saldo_pendente: float = 0.0,
    data_inicio: Optional[str] = None,
    prazo: Optional[str] = None,
    prioridade: Optional[str] = None,
    status: str = "Aguardando pagamento",
    observacoes: Optional[str] = None,
    checklist: Optional[List[dict]] = None,
) -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO pedidos (pedido_numero, orcamento_id, orcamento_numero, cliente_id, cliente_nome, descricao, servicos, valor_total, valor_recebido, saldo_pendente, data_inicio, prazo, prioridade, status, observacoes, checklist)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                pedido_numero,
                orcamento_id,
                orcamento_numero,
                cliente_id,
                cliente_nome,
                descricao,
                json.dumps(servicos, ensure_ascii=False),
                valor_total,
                valor_recebido,
                saldo_pendente,
                data_inicio,
                prazo,
                prioridade,
                status,
                observacoes,
                json.dumps(checklist or [], ensure_ascii=False),
            ),
        )
        conn.commit()
        return cursor.lastrowid


def get_pedidos(search: Optional[str] = None) -> Iterable[Pedido]:
    init_db()
    query = (
        "SELECT id, pedido_numero, orcamento_id, orcamento_numero, cliente_id, cliente_nome, descricao, servicos, valor_total, valor_recebido, saldo_pendente, data_inicio, prazo, prioridade, status, observacoes, checklist, criado_em "
        "FROM pedidos"
    )
    parameters: Tuple = ()
    if search:
        query += (
            " WHERE pedido_numero LIKE ? OR orcamento_numero LIKE ? OR cliente_nome LIKE ? OR status LIKE ? "
            "OR prioridade LIKE ? OR data_inicio LIKE ? OR prazo LIKE ?"
        )
        term = f"%{search.strip()}%"
        parameters = (term, term, term, term, term, term, term)
    query += " ORDER BY id DESC"

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(query, parameters)
        rows = cursor.fetchall()
        return [
            Pedido(
                id=row[0],
                pedido_numero=row[1],
                orcamento_id=row[2],
                orcamento_numero=row[3],
                cliente_id=row[4],
                cliente_nome=row[5],
                descricao=row[6],
                servicos=_parse_servicos(row[7]),
                valor_total=row[8],
                valor_recebido=row[9] or 0.0,
                saldo_pendente=row[10] or 0.0,
                data_inicio=row[11],
                prazo=row[12],
                prioridade=row[13],
                status=row[14],
                observacoes=row[15],
                checklist=_parse_servicos(row[16]) if row[16] else [],
                criado_em=row[17],
            )
            for row in rows
        ]


def get_pedido_por_id(pedido_id: int) -> Optional[Pedido]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, pedido_numero, orcamento_id, orcamento_numero, cliente_id, cliente_nome, descricao, servicos, valor_total, valor_recebido, saldo_pendente, data_inicio, prazo, prioridade, status, observacoes, checklist, criado_em "
            "FROM pedidos WHERE id = ?",
            (pedido_id,),
        )
        row = cursor.fetchone()
        if not row:
            return None
        return Pedido(
            id=row[0],
            pedido_numero=row[1],
            orcamento_id=row[2],
            orcamento_numero=row[3],
            cliente_id=row[4],
            cliente_nome=row[5],
            descricao=row[6],
            servicos=_parse_servicos(row[7]),
            valor_total=row[8],
            valor_recebido=row[9] or 0.0,
            saldo_pendente=row[10] or 0.0,
            data_inicio=row[11],
            prazo=row[12],
            prioridade=row[13],
            status=row[14],
            observacoes=row[15],
            checklist=_parse_servicos(row[16]) if row[16] else [],
            criado_em=row[17],
        )


def update_pedido(
    pedido_id: int,
    orcamento_id: Optional[int],
    orcamento_numero: Optional[str],
    cliente_id: int,
    cliente_nome: str,
    descricao: Optional[str],
    servicos: List[dict],
    valor_total: float,
    valor_recebido: float,
    saldo_pendente: float,
    data_inicio: Optional[str],
    prazo: Optional[str],
    prioridade: Optional[str],
    status: str,
    observacoes: Optional[str],
    checklist: Optional[List[dict]] = None,
) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE pedidos SET orcamento_id = ?, orcamento_numero = ?, cliente_id = ?, cliente_nome = ?, descricao = ?, servicos = ?, valor_total = ?, valor_recebido = ?, saldo_pendente = ?, data_inicio = ?, prazo = ?, prioridade = ?, status = ?, observacoes = ?, checklist = ? WHERE id = ?",
            (
                orcamento_id,
                orcamento_numero,
                cliente_id,
                cliente_nome,
                descricao,
                json.dumps(servicos, ensure_ascii=False),
                valor_total,
                valor_recebido,
                saldo_pendente,
                data_inicio,
                prazo,
                prioridade,
                status,
                observacoes,
                json.dumps(checklist or [], ensure_ascii=False),
                pedido_id,
            ),
        )
        conn.commit()
        return cursor.rowcount


def delete_pedido(pedido_id: int) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM pedidos WHERE id = ?", (pedido_id,))
        conn.commit()
        return cursor.rowcount


def duplicate_orcamento(orcamento: Orcamento) -> int:
    new_numero = get_next_orcamento_numero()
    return add_orcamento(
        new_numero,
        orcamento.cliente_id,
        orcamento.servicos,
        orcamento.descricao,
        orcamento.quantidade,
        orcamento.valor_unitario,
        orcamento.desconto,
        orcamento.valor_total,
        orcamento.prazo,
        orcamento.validade,
        orcamento.forma_pagamento,
        orcamento.observacoes,
        "Rascunho",
    )


def update_orcamento(
    orcamento_id: int,
    cliente_id: int,
    servicos: List[dict],
    descricao: Optional[str] = None,
    quantidade: int = 0,
    valor_unitario: float = 0.0,
    desconto: float = 0.0,
    valor_total: float = 0.0,
    prazo: Optional[str] = None,
    validade: Optional[str] = None,
    forma_pagamento: Optional[str] = None,
    observacoes: Optional[str] = None,
    status: str = "Rascunho",
) -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COALESCE(versao, 1) FROM orcamentos WHERE id = ?",
            (orcamento_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return 0
        nova_versao = int(row[0] or 1) + 1
        cursor.execute(
            "UPDATE orcamentos SET cliente_id = ?, descricao = ?, servicos = ?, quantidade = ?, valor_unitario = ?, desconto = ?, valor_total = ?, prazo = ?, validade = ?, forma_pagamento = ?, observacoes = ?, status = ?, versao = ? WHERE id = ?",
            (
                cliente_id,
                descricao,
                json.dumps(servicos, ensure_ascii=False),
                quantidade,
                valor_unitario,
                desconto,
                valor_total,
                prazo,
                validade,
                forma_pagamento,
                observacoes,
                status,
                nova_versao,
                orcamento_id,
            ),
        )
        updated = cursor.rowcount
        if updated:
            _registrar_versao_orcamento(
                cursor,
                orcamento_id=orcamento_id,
                versao=nova_versao,
            )
        conn.commit()
        return updated


def delete_orcamento(orcamento_id: int) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM orcamentos WHERE id = ?", (orcamento_id,))
        conn.commit()
        return cursor.rowcount


def get_orcamento_versoes(
    orcamento_id: int,
) -> List[OrcamentoVersao]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, orcamento_id, versao, dados, criado_em
            FROM orcamento_versoes
            WHERE orcamento_id = ?
            ORDER BY versao DESC
            """,
            (orcamento_id,),
        )
        rows = cursor.fetchall()

    versions: List[OrcamentoVersao] = []
    for row in rows:
        try:
            data = json.loads(row[3] or "{}")
        except (TypeError, ValueError):
            data = {}
        versions.append(
            OrcamentoVersao(
                id=row[0],
                orcamento_id=row[1],
                versao=row[2],
                dados=data,
                criado_em=row[4],
            )
        )
    return versions


def registrar_aceite_orcamento(
    orcamento_id: int,
    aceito_por: str,
) -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COALESCE(versao, 1) FROM orcamentos WHERE id = ?",
            (orcamento_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return 0

        nova_versao = int(row[0] or 1) + 1
        cursor.execute(
            """
            UPDATE orcamentos
            SET
                status = 'Aprovado',
                aceito_por = ?,
                aceito_em = CURRENT_TIMESTAMP,
                versao = ?
            WHERE id = ?
            """,
            (
                (aceito_por or "").strip() or "Cliente",
                nova_versao,
                orcamento_id,
            ),
        )
        updated = cursor.rowcount
        if updated:
            _registrar_versao_orcamento(
                cursor,
                orcamento_id=orcamento_id,
                versao=nova_versao,
            )
        conn.commit()
        return updated


def get_pedido_por_orcamento_id(
    orcamento_id: int,
) -> Optional[Pedido]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id
            FROM pedidos
            WHERE orcamento_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (orcamento_id,),
        )
        row = cursor.fetchone()
    if row is None:
        return None
    return get_pedido_por_id(int(row[0]))


def add_pagamento(
    pedido_id: int,
    valor: float,
    forma: str,
    data_pagamento: str,
    observacao: Optional[str] = None,
) -> int:
    init_db()
    valor = round(float(valor), 2)
    if valor <= 0:
        raise ValueError("O valor do pagamento deve ser maior que zero.")

    forma = (forma or "").strip()
    if not forma:
        raise ValueError("Informe a forma de pagamento.")

    data_pagamento = (data_pagamento or "").strip()
    if not data_pagamento:
        raise ValueError("Informe a data do pagamento.")

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                valor_total,
                COALESCE(valor_recebido, 0),
                COALESCE(status, '')
            FROM pedidos
            WHERE id = ?
            """,
            (pedido_id,),
        )
        row = cursor.fetchone()
        if row is None:
            raise ValueError("Pedido não encontrado.")

        total = max(0.0, float(row[0] or 0.0))
        recebido_atual = max(0.0, float(row[1] or 0.0))
        saldo = max(0.0, total - recebido_atual)
        if valor > saldo + 0.009:
            raise ValueError(
                "O pagamento não pode ser maior que o saldo pendente."
            )

        cursor.execute(
            """
            INSERT INTO pagamentos
                (pedido_id, valor, forma, data_pagamento, observacao)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                pedido_id,
                valor,
                forma,
                data_pagamento,
                (observacao or "").strip() or None,
            ),
        )
        pagamento_id = int(cursor.lastrowid)

        novo_recebido = round(recebido_atual + valor, 2)
        novo_saldo = round(max(0.0, total - novo_recebido), 2)
        status_atual = str(row[2] or "").strip()
        status_normalizado = status_atual.casefold()
        if novo_saldo <= 0.009 and status_normalizado in {
            "",
            "aguardando pagamento",
            "pagamento pendente",
            "pagamento parcial",
            "pendente",
        }:
            novo_status = "Pago"
        elif novo_saldo > 0.009 and status_normalizado in {
            "",
            "aguardando pagamento",
            "pagamento pendente",
            "pendente",
        }:
            novo_status = "Pagamento parcial"
        else:
            novo_status = status_atual

        cursor.execute(
            """
            UPDATE pedidos
            SET
                valor_recebido = ?,
                saldo_pendente = ?,
                status = ?
            WHERE id = ?
            """,
            (
                novo_recebido,
                novo_saldo,
                novo_status,
                pedido_id,
            ),
        )
        conn.commit()
        return pagamento_id


def get_pagamentos(
    pedido_id: Optional[int] = None,
) -> List[Pagamento]:
    init_db()
    query = (
        "SELECT id, pedido_id, valor, forma, data_pagamento, "
        "observacao, criado_em FROM pagamentos"
    )
    params: Tuple = ()
    if pedido_id is not None:
        query += " WHERE pedido_id = ?"
        params = (pedido_id,)
    query += " ORDER BY data_pagamento DESC, id DESC"

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
    return [
        Pagamento(
            id=row[0],
            pedido_id=row[1],
            valor=float(row[2] or 0.0),
            forma=row[3] or "",
            data_pagamento=row[4] or "",
            observacao=row[5],
            criado_em=row[6] or "",
        )
        for row in rows
    ]


def add_usuario(
    nome: str,
    usuario: str,
    senha_hash: str,
    senha_salt: str,
    recuperacao_hash: str,
    recuperacao_salt: str,
    perfil: str = "Administrador",
) -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO usuarios (
                nome,
                usuario,
                senha_hash,
                senha_salt,
                recuperacao_hash,
                recuperacao_salt,
                perfil,
                ativo
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                nome.strip(),
                usuario.strip(),
                senha_hash,
                senha_salt,
                recuperacao_hash,
                recuperacao_salt,
                perfil.strip() or "Administrador",
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def get_usuario_por_login(usuario: str) -> Optional[Usuario]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                id,
                nome,
                usuario,
                senha_hash,
                senha_salt,
                recuperacao_hash,
                recuperacao_salt,
                perfil,
                ativo,
                criado_em,
                ultimo_acesso
            FROM usuarios
            WHERE usuario = ? COLLATE NOCASE
            LIMIT 1
            """,
            (usuario.strip(),),
        )
        row = cursor.fetchone()
    if row is None:
        return None
    return Usuario(
        id=int(row[0]),
        nome=row[1] or "",
        usuario=row[2] or "",
        senha_hash=row[3] or "",
        senha_salt=row[4] or "",
        recuperacao_hash=row[5] or "",
        recuperacao_salt=row[6] or "",
        perfil=row[7] or "Administrador",
        ativo=bool(row[8]),
        criado_em=row[9] or "",
        ultimo_acesso=row[10],
    )


def get_usuario_por_id(usuario_id: int) -> Optional[Usuario]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT usuario FROM usuarios WHERE id = ? LIMIT 1",
            (usuario_id,),
        )
        row = cursor.fetchone()
    if row is None:
        return None
    return get_usuario_por_login(row[0])


def count_usuarios_ativos() -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM usuarios WHERE ativo = 1"
        )
        row = cursor.fetchone()
    return int(row[0] if row else 0)


def atualizar_ultimo_acesso(usuario_id: int) -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            UPDATE usuarios
            SET ultimo_acesso = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (usuario_id,),
        )
        conn.commit()


def atualizar_senha_usuario(
    usuario_id: int,
    senha_hash: str,
    senha_salt: str,
) -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE usuarios
            SET senha_hash = ?, senha_salt = ?
            WHERE id = ? AND ativo = 1
            """,
            (senha_hash, senha_salt, usuario_id),
        )
        conn.commit()
        return cursor.rowcount


def atualizar_recuperacao_usuario(
    usuario_id: int,
    recuperacao_hash: str,
    recuperacao_salt: str,
) -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE usuarios
            SET recuperacao_hash = ?, recuperacao_salt = ?
            WHERE id = ? AND ativo = 1
            """,
            (
                recuperacao_hash,
                recuperacao_salt,
                usuario_id,
            ),
        )
        conn.commit()
        return cursor.rowcount


def salvar_personalizacao_lote(
    pedido_id: Optional[int],
    nome: str,
    itens: List[dict],
    lote_id: Optional[int] = None,
) -> int:
    init_db()
    nome = nome.strip()
    if not nome:
        raise ValueError("Informe um nome para o lote.")
    if not itens:
        raise ValueError("Adicione pelo menos uma camisa ao lote.")

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.cursor()

        if lote_id is None:
            cursor.execute(
                """
                INSERT INTO personalizacao_lotes
                    (pedido_id, nome, status)
                VALUES (?, ?, 'Rascunho')
                """,
                (pedido_id, nome),
            )
            lote_id = int(cursor.lastrowid)
        else:
            cursor.execute(
                """
                UPDATE personalizacao_lotes
                SET
                    pedido_id = ?,
                    nome = ?,
                    status = 'Rascunho',
                    atualizado_em = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (pedido_id, nome, lote_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("O lote selecionado não foi encontrado.")
            cursor.execute(
                "DELETE FROM personalizacao_itens WHERE lote_id = ?",
                (lote_id,),
            )

        for ordem, item in enumerate(itens, start=1):
            cursor.execute(
                """
                INSERT INTO personalizacao_itens
                    (
                        lote_id, ordem, nome, numero, tamanho,
                        status
                    )
                VALUES (?, ?, ?, ?, ?, 'Pendente')
                """,
                (
                    lote_id,
                    ordem,
                    str(item.get("nome", "")).strip(),
                    str(item.get("numero", "")).strip(),
                    str(item.get("tamanho", "")).strip() or None,
                ),
            )

        conn.commit()
        return int(lote_id)


def get_personalizacao_lotes() -> List[PersonalizacaoLote]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                l.id,
                l.pedido_id,
                p.pedido_numero,
                p.cliente_nome,
                l.nome,
                l.status,
                l.pasta_saida,
                l.criado_em,
                l.atualizado_em
            FROM personalizacao_lotes l
            LEFT JOIN pedidos p ON p.id = l.pedido_id
            ORDER BY l.id DESC
            """
        )
        rows = cursor.fetchall()

    return [
        PersonalizacaoLote(
            id=row[0],
            pedido_id=row[1],
            pedido_numero=row[2],
            cliente_nome=row[3],
            nome=row[4] or "",
            status=row[5] or "Rascunho",
            pasta_saida=row[6],
            criado_em=row[7] or "",
            atualizado_em=row[8] or "",
        )
        for row in rows
    ]


def get_personalizacao_lote_por_id(
    lote_id: int,
) -> Optional[PersonalizacaoLote]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                l.id,
                l.pedido_id,
                p.pedido_numero,
                p.cliente_nome,
                l.nome,
                l.status,
                l.pasta_saida,
                l.criado_em,
                l.atualizado_em
            FROM personalizacao_lotes l
            LEFT JOIN pedidos p ON p.id = l.pedido_id
            WHERE l.id = ?
            """,
            (lote_id,),
        )
        row = cursor.fetchone()

    if row is None:
        return None

    return PersonalizacaoLote(
        id=row[0],
        pedido_id=row[1],
        pedido_numero=row[2],
        cliente_nome=row[3],
        nome=row[4] or "",
        status=row[5] or "Rascunho",
        pasta_saida=row[6],
        criado_em=row[7] or "",
        atualizado_em=row[8] or "",
    )


def get_personalizacao_itens(
    lote_id: int,
) -> List[PersonalizacaoItem]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                id, lote_id, ordem, nome, numero, tamanho,
                status, arquivo_cdr, arquivo_pdf, arquivo_png,
                erro, criado_em
            FROM personalizacao_itens
            WHERE lote_id = ?
            ORDER BY ordem, id
            """,
            (lote_id,),
        )
        rows = cursor.fetchall()

    return [
        PersonalizacaoItem(
            id=row[0],
            lote_id=row[1],
            ordem=row[2],
            nome=row[3] or "",
            numero=row[4] or "",
            tamanho=row[5],
            status=row[6] or "Pendente",
            arquivo_cdr=row[7],
            arquivo_pdf=row[8],
            arquivo_png=row[9],
            erro=row[10],
            criado_em=row[11] or "",
        )
        for row in rows
    ]


def atualizar_personalizacao_lote(
    lote_id: int,
    status: str,
    pasta_saida: Optional[str] = None,
) -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE personalizacao_lotes
            SET
                status = ?,
                pasta_saida = COALESCE(?, pasta_saida),
                atualizado_em = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (status, pasta_saida, lote_id),
        )
        conn.commit()


def atualizar_personalizacao_item(
    item_id: int,
    status: str,
    arquivo_cdr: Optional[str] = None,
    arquivo_pdf: Optional[str] = None,
    arquivo_png: Optional[str] = None,
    erro: Optional[str] = None,
) -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE personalizacao_itens
            SET
                status = ?,
                arquivo_cdr = ?,
                arquivo_pdf = ?,
                arquivo_png = ?,
                erro = ?
            WHERE id = ?
            """,
            (
                status,
                arquivo_cdr,
                arquivo_pdf,
                arquivo_png,
                erro,
                item_id,
            ),
        )
        conn.commit()


def excluir_personalizacao_lote(lote_id: int) -> int:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM personalizacao_itens WHERE lote_id = ?",
            (lote_id,),
        )
        cursor.execute(
            "DELETE FROM personalizacao_lotes WHERE id = ?",
            (lote_id,),
        )
        conn.commit()
        return cursor.rowcount

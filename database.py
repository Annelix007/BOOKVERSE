import sqlite3
from pathlib import Path

# Configuração do caminho do arquivo DB
DB_PATH = str(Path(__file__).parent / "database.db")

# --- FUNÇÃO DE CONEXÃO ---
def get_conn():
    """Retorna uma conexão aberta com o banco de dados."""
    # A linha abaixo garante que os resultados voltem como dicionários, facilitando o acesso por nome da coluna (ex: usuario['nome'])
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

# --- FUNÇÃO DE INICIALIZAÇÃO DA ESTRUTURA ---
def init_db():
    """Cria todas as tabelas (schema) do aplicativo."""
    conn = get_conn()
    c = conn.cursor()

    # Tabela 1: USUARIOS (Guarda o perfil do jogador e o progresso)
    c.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL,
            xp INTEGER DEFAULT 0,
            nivel_global INTEGER DEFAULT 1,
            data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Tabela 2: ILHAS (Os módulos principais do jogo)
    c.execute("""
        CREATE TABLE IF NOT EXISTS ilhas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            periodo TEXT,
            descricao TEXT,
            imagem TEXT,
            ordem INTEGER UNIQUE
        );
    """)

    # Tabela 3: NIVEIS (As fases dentro de cada Ilha)
    c.execute("""
        CREATE TABLE IF NOT EXISTS niveis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ilha_id INTEGER,
            numero INTEGER,
            titulo TEXT,
            tipo TEXT,
            descricao TEXT,
            recompensa_xp INTEGER DEFAULT 10,
            FOREIGN KEY (ilha_id) REFERENCES ilhas(id)
        );
    """)

    # Tabela 4: PERGUNTAS (O conteúdo do Quiz)
    c.execute("""
        CREATE TABLE IF NOT EXISTS perguntas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nivel_id INTEGER,
            enunciado TEXT,
            alternativa_a TEXT,
            alternativa_b TEXT,
            alternativa_c TEXT,
            alternativa_d TEXT,
            resposta_certa TEXT,
            FOREIGN KEY (nivel_id) REFERENCES niveis(id)
        );
    """)

    conn.commit()
    conn.close()
    print("Banco de dados inicializado com todas as tabelas.")


# ===============================================
# --- FUNÇÕES CRUD (CREATE: Inserção de Dados) ---
# ===============================================

def inserir_usuario(nome, email, senha):
    """Insere um novo usuário na tabela 'usuarios'."""
    conn = get_conn()
    c = conn.cursor()
    
    try:
        c.execute("""
            INSERT INTO usuarios (nome, email, senha) 
            VALUES (?, ?, ?)
        """, (nome, email, senha))
        
        conn.commit()
        return c.lastrowid
    except sqlite3.IntegrityError:
        return False 
    finally:
        conn.close()

def inserir_ilha(nome, ordem, periodo=None, descricao=None, imagem=None):
    """Insere uma nova ilha na tabela 'ilhas'."""
    conn = get_conn()
    c = conn.cursor()
    
    try:
        c.execute("""
            INSERT INTO ilhas (nome, ordem, periodo, descricao, imagem) 
            VALUES (?, ?, ?, ?, ?)
        """, (nome, ordem, periodo, descricao, imagem))
        
        conn.commit()
        return c.lastrowid
    except sqlite3.IntegrityError:
        return False 
    finally:
        conn.close()

def inserir_nivel(ilha_id, numero, titulo, tipo, descricao, recompensa_xp=10):
    """Insere um novo nível em uma ilha específica."""
    conn = get_conn()
    c = conn.cursor()
    
    try:
        c.execute("""
            INSERT INTO niveis (ilha_id, numero, titulo, tipo, descricao, recompensa_xp) 
            VALUES (?, ?, ?, ?, ?, ?)
        """, (ilha_id, numero, titulo, tipo, descricao, recompensa_xp))
        
        conn.commit()
        return c.lastrowid
    except sqlite3.IntegrityError as e:
        print(f"Erro ao inserir nível: {e}")
        return False 
    finally:
        conn.close()

def inserir_pergunta(nivel_id, enunciado, alt_a, alt_b, alt_c, alt_d, resposta_certa):
    """Insere uma nova pergunta em um nível específico."""
    conn = get_conn()
    c = conn.cursor()
    
    try:
        c.execute("""
            INSERT INTO perguntas (nivel_id, enunciado, alternativa_a, alternativa_b, alternativa_c, alternativa_d, resposta_certa) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (nivel_id, enunciado, alt_a, alt_b, alt_c, alt_d, resposta_certa))
        
        conn.commit()
        return c.lastrowid
    except sqlite3.IntegrityError as e:
        print(f"Erro ao inserir pergunta: {e}")
        return False 
    finally:
        conn.close()


# ===========================================
# --- FUNÇÕES CRUD (READ: Leitura de Dados) ---
# ===========================================

def buscar_usuario_por_email(email):
    """Busca um único usuário pelo email, usado para login."""
    conn = get_conn()
    c = conn.cursor()
    
    c.execute("SELECT * FROM usuarios WHERE email = ? LIMIT 1", (email,))
    
    usuario = c.fetchone()
    
    conn.close()
    
    return usuario

def listar_ilhas():
    """Retorna todas as ilhas, ordenadas pela ordem."""
    conn = get_conn()
    c = conn.cursor()
    
    c.execute("SELECT * FROM ilhas ORDER BY ordem ASC")
    
    ilhas = c.fetchall()
    
    conn.close()
    
    return ilhas

def buscar_niveis_por_ilha(ilha_id):
    """Busca todos os níveis de uma ilha específica, ordenados pelo número."""
    conn = get_conn()
    c = conn.cursor()
    
    c.execute("""
        SELECT * FROM niveis 
        WHERE ilha_id = ? 
        ORDER BY numero ASC
    """, (ilha_id,))
    
    niveis = c.fetchall()
    
    conn.close()
    
    return niveis
    
def buscar_perguntas_por_nivel(nivel_id):
    """Busca todas as perguntas de um nível específico e as retorna aleatoriamente."""
    conn = get_conn()
    c = conn.cursor()
    
    # ORDER BY RANDOM() garante que as perguntas venham em uma ordem aleatória
    c.execute("""
        SELECT * FROM perguntas 
        WHERE nivel_id = ? 
        ORDER BY RANDOM()
    """, (nivel_id,))
    
    perguntas = c.fetchall()
    
    conn.close()
    
    return perguntas

# ===============================================
# --- FUNÇÕES CRUD (UPDATE: Atualização de Dados) ---
# ===============================================

def atualizar_xp_usuario(usuario_id, xp_ganho):
    """Adiciona XP ao usuário e atualiza o campo 'xp'."""
    conn = get_conn()
    c = conn.cursor()
    
    try:
        # A sintaxe 'xp = xp + ?' soma o valor atual de xp com o xp_ganho
        c.execute("""
            UPDATE usuarios
            SET xp = xp + ?
            WHERE id = ?
        """, (xp_ganho, usuario_id))
        
        conn.commit()
        
        # O rowcount nos diz quantas linhas foram afetadas (deve ser 1)
        return c.rowcount > 0 
        
    except Exception as e:
        print(f"Erro ao atualizar XP do usuário {usuario_id}: {e}")
        return False
    finally:
        conn.close()


# ===============================================
# --- BLOCO DE TESTE PRINCIPAL (APENAS UM) ---
# ===============================================


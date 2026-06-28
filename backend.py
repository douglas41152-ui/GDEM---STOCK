from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

app = FastAPI(title="GDEM Stock API")

# Configuração correta de CORS para permitir comunicação com o Front-End
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base de dados simulada em memória sincronizada com as necessidades do Front
DB_USUARIOS = [
    {"id": 1, "nome": "Marcos Leal", "email": "admin@gdem.com", "senha": "admin123", "cargo": "admin", "data_cadastro": "2026-01-01"},
    {"id": 2, "nome": "Operador Padrão", "email": "operador@gdem.com", "senha": "op123", "cargo": "operador", "data_cadastro": "2026-01-02"}
]

DB_PRODUTOS = [
    {"id": 1, "nome_produto": "Notebook Dell", "descricao": "Core i5, 8GB RAM, 256GB SSD", "categoria": "Eletrônicos", "preco": 3500.00, "quantidade_estoque": 10, "status": "disponível"},
    {"id": 2, "nome_produto": "Smartphone Samsung", "descricao": "Galaxy S23 128GB", "categoria": "Eletrônicos", "preco": 4200.00, "quantidade_estoque": 2, "status": "disponível"},
    {"id": 3, "nome_produto": "Cadeira de Escritório", "descricao": "Ergonômica com regulagem", "categoria": "Papelaria", "preco": 850.00, "quantidade_estoque": 0, "status": "indisponível"}
]

DB_CLIENTES = [
    {"id": 1, "nome": "João Silva", "cpf_cnpj": "123.456.789-00", "telefone": "(61) 98888-8888", "email": "joao@email.com", "endereco": "Rua 1, Apt 101"},
    {"id": 2, "nome": "Maria Souza", "cpf_cnpj": "98.765.432/0001-99", "telefone": "(11) 97777-7777", "email": "contato@maria.com", "endereco": "Av. Central, 500"}
]

DB_PEDIDOS = [
    {"id": 1, "id_cliente": 1, "id_usuario": 1, "data_pedido": "2026-06-20", "valor_total": 3500.00, "forma_pagamento": "Pix", "status_pedido": "finalizado"}
]

DB_MOVIMENTACOES = [
    {"id": 1, "id_produto": 1, "tipo_movimentacao": "entrada", "quantidade": 10, "data_movimentacao": "2026-06-15", "observacao": "Carga inicial"},
    {"id": 2, "id_produto": 1, "tipo_movimentacao": "saída", "quantidade": 1, "data_movimentacao": "2026-06-20", "observacao": "Venda pedido #1"}
]

# Modelos Pydantic para Validação
class LoginRequest(BaseModel):
    email: str
    senha: str

class UsuarioSchema(BaseModel):
    nome: str
    email: str
    cargo: str
    senha: str

class ProdutoSchema(BaseModel):
    nome_produto: str
    descricao: str
    categoria: str
    preco: float
    quantidade_estoque: int
    status: str

class ClienteSchema(BaseModel):
    nome: str
    cpf_cnpj: str
    telefone: str
    email: str
    endereco: str

class ItemPedido(BaseModel):
    produto_id: int
    preco_unitario: float
    quantidade: int

class PedidoSchema(BaseModel):
    cliente_id: int
    forma_pagamento: str
    produtos: List[ItemPedido]

class MovimentacaoSchema(BaseModel):
    produto_id: int
    tipo_movimentacao: str
    quantidade: int
    observacao: str

# --- ROTAS DE USUÁRIOS ---
@app.post("/usuarios/login")
def login(payload: LoginRequest):
    user = next((u for u in DB_USUARIOS if u["email"].lower() == payload.email.lower() and u["senha"] == payload.senha), None)
    if not user:
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
    return user

@app.get("/usuarios/listar")
def listar_usuarios():
    return DB_USUARIOS

@app.post("/usuarios/cadastro")
def cadastrar_usuario(u: UsuarioSchema):
    novo_id = max([user["id"] for user in DB_USUARIOS]) + 1 if DB_USUARIOS else 1
    novo_user = {"id": novo_id, "nome": u.nome, "email": u.email, "cargo": u.cargo, "senha": u.senha, "data_cadastro": "2026-06-28"}
    DB_USUARIOS.append(novo_user)
    return {"message": "Usuário cadastrado com sucesso", "usuario": novo_user}

# --- ROTAS DE PRODUTOS ---
@app.get("/produtos/listar")
def listar_produtos():
    return DB_PRODUTOS

@app.post("/produtos/cadastro")
def cadastrar_produto(p: ProdutoSchema):
    novo_id = max([prod["id"] for prod in DB_PRODUTOS]) + 1 if DB_PRODUTOS else 1
    novo_prod = {"id": novo_id, "nome_produto": p.nome_produto, "descricao": p.descricao, "categoria": p.categoria, "preco": p.preco, "quantidade_estoque": p.quantidade_estoque, "status": p.status}
    DB_PRODUTOS.append(novo_prod)
    return {"message": "Produto criado com sucesso", "produto": novo_prod}

@app.put("/produtos/atualizar/{id}")
def atualizar_produto(id: int, p: ProdutoSchema):
    prod = next((prod for prod in DB_PRODUTOS if prod["id"] == id), None)
    if not prod:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    prod.update({"nome_produto": p.nome_produto, "descricao": p.descricao, "categoria": p.categoria, "preco": p.preco, "quantidade_estoque": p.quantidade_estoque, "status": p.status})
    return {"message": "Produto atualizado com sucesso", "produto": prod}

@app.delete("/produtos/deletar/{id}")
def deletar_produto(id: int, isAdmin: bool = Query(False)):
    if not isAdmin:
        raise HTTPException(status_code=403, detail="Acesso exclusivo para administradores")
    global DB_PRODUTOS
    prod = next((prod for prod in DB_PRODUTOS if prod["id"] == id), None)
    if not prod:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    DB_PRODUTOS = [p for p in DB_PRODUTOS if p["id"] != id]
    return {"message": "Produto eliminado com sucesso"}

# --- ROTAS DE CLIENTES ---
@app.get("/clientes/listar")
def listar_clientes():
    return DB_CLIENTES

@app.post("/clientes/cadastro")
def cadastrar_cliente(c: ClienteSchema):
    novo_id = max([cli["id"] for cli in DB_CLIENTES]) + 1 if DB_CLIENTES else 1
    novo_cli = {"id": novo_id, "nome": c.nome, "cpf_cnpj": c.cpf_cnpj, "telefone": c.telefone, "email": c.email, "endereco": c.endereco}
    DB_CLIENTES.append(novo_cli)
    return {"message": "Cliente cadastrado com sucesso", "dados": novo_cli}

# --- ROTAS DE PEDIDOS ---
@app.get("/pedidos/listar")
def listar_pedidos():
    return DB_PEDIDOS

@app.post("/criar_pedidos")
def criar_pedido(p: PedidoSchema):
    total = 0
    for item in p.produtos:
        prod = next((prod for prod in DB_PRODUTOS if prod["id"] == item.produto_id), None)
        if not prod:
            raise HTTPException(status_code=404, detail=f"Produto {item.produto_id} não encontrado")
        if prod["quantidade_estoque"] < item.quantidade:
            raise HTTPException(status_code=400, detail=f"Estoque insuficiente para {prod['nome_produto']}")
        total += item.preco_unitario * item.quantidade
        prod["quantidade_estoque"] -= item.quantidade
        if prod["quantidade_estoque"] == 0:
            prod["status"] = "indisponível"
        
        # Gera movimentação de saída automática do pedido
        mov_id = max([m["id"] for m in DB_MOVIMENTACOES]) + 1 if DB_MOVIMENTACOES else 1
        DB_MOVIMENTACOES.append({"id": mov_id, "id_produto": item.produto_id, "tipo_movimentacao": "saída", "quantidade": item.quantidade, "data_movimentacao": "2026-06-28", "observacao": f"Venda pedido automático"})

    novo_id = max([ped["id"] for ped in DB_PEDIDOS]) + 1 if DB_PEDIDOS else 1
    novo_ped = {"id": novo_id, "id_cliente": p.cliente_id, "id_usuario": 1, "data_pedido": "2026-06-28", "valor_total": total, "forma_pagamento": p.forma_pagamento, "status_pedido": "finalizado"}
    DB_PEDIDOS.append(novo_ped)
    return {"message": "Pedido criado com sucesso", "dados": novo_ped}

# --- ROTAS DE MOVIMENTAÇÕES ---
@app.get("/movimentacoes/listar")
def listar_movimentacoes():
    return DB_MOVIMENTACOES

@app.post("/estoque/movimentacoes")
def criar_movimentacao(m: MovimentacaoSchema):
    prod = next((prod for prod in DB_PRODUTOS if prod["id"] == m.produto_id), None)
    if not prod:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    
    if m.tipo_movimentacao == "saída":
        if prod["quantidade_estoque"] < m.quantidade:
            raise HTTPException(status_code=400, detail="Estoque insuficiente")
        prod["quantidade_estoque"] -= m.quantidade
    elif m.tipo_movimentacao in ["entrada", "devolução"]:
        prod["quantidade_estoque"] += m.quantidade

    if prod["quantidade_estoque"] == 0:
        prod["status"] = "indisponível"
    elif prod["quantidade_estoque"] > 0 and prod["status"] == "indisponível":
        prod["status"] = "disponível"

    novo_id = max([mov["id"] for mov in DB_MOVIMENTACOES]) + 1 if DB_MOVIMENTACOES else 1
    nova_mov = {"id": novo_id, "id_produto": m.produto_id, "tipo_movimentacao": m.tipo_movimentacao, "quantidade": m.quantidade, "data_movimentacao": "2026-06-28", "observacao": m.observacao}
    DB_MOVIMENTACOES.append(nova_mov)
    return {"message": "Movimentação registrada com sucesso", "dados": nova_mov}
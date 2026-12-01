import os
import secrets
import sqlite3
from pathlib import Path
from functools import wraps
from uuid import uuid4
from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image, UnidentifiedImageError

app = Flask(__name__)
base = Path(__file__).resolve().parent
instance = base / 'instance'
instance.mkdir(exist_ok=True)
key = instance / 'secret.key'
if not key.exists():
    key.write_text(secrets.token_hex(32))
app.config.update(SECRET_KEY=os.environ.get('SECRET_KEY') or key.read_text(), DATABASE=str(instance / 'pets.db'), MAX_CONTENT_LENGTH=8*1024*1024, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')


def db():
    if 'db' not in g:
        g.db = sqlite3.connect(app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys=ON')
    return g.db

@app.teardown_appcontext
def close_db(error):
    conn = g.pop('db', None)
    if conn is not None:
        conn.close()


def init_db():
    db().executescript((base / 'schema.sql').read_text(encoding='utf-8'))

@app.before_request
def prepare():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(32)
    if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
        if not secrets.compare_digest(session['csrf'], request.form.get('csrf', '') or request.headers.get('X-CSRF-Token', '')):
            abort(400, 'Token de formulário inválido. Recarregue a página.')
    g.user = db().execute('SELECT id,nome,email,perfil FROM usuarios WHERE id=?', (session.get('usuario_id'),)).fetchone()


def login_obrigatorio(perfil=None):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not g.user:
                flash('Entre na sua conta para continuar.')
                return redirect(url_for('index'))
            if perfil and g.user['perfil'] != perfil:
                abort(403, 'Seu perfil não permite esta operação.')
            return fn(*args, **kwargs)
        return wrapper
    return decorator

@app.errorhandler(400)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(409)
@app.errorhandler(413)
def erro(e):
    return render_template('erro.html', erro=e), e.code

@app.get('/ping')
def ping():
    return 'pong'

@app.get('/')
@app.get('/index.html')
def index():
    return render_template('index.html')

@app.post('/login')
def login():
    u = db().execute('SELECT * FROM usuarios WHERE email=?', (request.form.get('email','').strip().lower(),)).fetchone()
    if not u or not check_password_hash(u['senha_hash'], request.form.get('senha','')):
        flash('E-mail ou senha inválidos.')
        return redirect(url_for('index'))
    session.clear()
    session['usuario_id'] = u['id']
    return redirect(url_for('procurar'))

@app.route('/cadastro', methods=['GET','POST'])
def cadastro():
    if request.method == 'GET':
        return render_template('cadastro.html')
    nome = request.form.get('nome','').strip()
    email = request.form.get('email','').strip().lower()
    senha = request.form.get('senha','')
    perfil = request.form.get('perfil','')
    if not nome or '@' not in email or len(senha)<8 or perfil not in ('responsavel','adotante'):
        abort(400,'Preencha os dados corretamente; senha com pelo menos 8 caracteres.')
    try:
        with db():
            db().execute('INSERT INTO usuarios(nome,email,senha_hash,perfil) VALUES(?,?,?,?)', (nome,email,generate_password_hash(senha),perfil))
    except sqlite3.IntegrityError:
        abort(409,'E-mail já cadastrado.')
    flash('Conta criada. Faça login.')
    return redirect(url_for('index'))

@app.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.get('/api/pets')
@app.get('/conteudo.html')
def procurar():
    sql = "SELECT * FROM pets WHERE status!='adotado'"
    params = []
    for campo in ('especie','porte','cidade'):
        valor = request.args.get(campo,'').strip()
        if valor:
            sql += f' AND {campo} COLLATE NOCASE = ?'
            params.append(valor)
    idade = request.args.get('idade_max','')
    if idade:
        if not idade.isdigit(): abort(400,'Idade máxima deve ser em meses.')
        sql += ' AND idade<=?'; params.append(int(idade))
    return render_template('conteudo.html', pets=db().execute(sql+' ORDER BY id DESC',params).fetchall(), filtros=request.args)

@app.get('/formulario.html')
@login_obrigatorio('responsavel')
def formulario():
    return render_template('formulario.html', pet=None)


def campos():
    c = {k: request.form.get(k,'').strip() for k in ('nome','especie','raca','porte','sexo','temperamento','descricao','cidade','vacinas')}
    if not c['nome'] or not c['cidade'] or c['especie'] not in ('Cão','Gato','Outro') or c['porte'] not in ('Pequeno','Médio','Grande'):
        abort(400,'Nome, espécie, porte e cidade são obrigatórios.')
    try:
        c['idade'] = int(request.form.get('idade',''))
        if not 0 <= c['idade'] <= 1200: raise ValueError()
    except ValueError:
        abort(400,'Informe uma idade válida em meses.')
    c['castrado'] = int(request.form.get('castrado') == '1')
    return c


def salvar_foto():
    f = request.files.get('foto')
    if not f or not f.filename: return None
    try:
        with Image.open(f.stream) as im:
            if im.format not in ('JPEG','PNG','WEBP'): abort(400,'Use JPEG, PNG ou WEBP.')
            im.thumbnail((1600,1600))
            nome = 'uploads/'+uuid4().hex+'.jpg'
            destino = base / 'static' / nome
            destino.parent.mkdir(exist_ok=True)
            im.convert('RGB').save(destino,'JPEG',quality=88)
            return nome
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        abort(400,'Imagem inválida.')

@app.post('/api/pets')
@app.post('/cadastrar-pet')
@login_obrigatorio('responsavel')
def novo_pet():
    c = campos(); c['foto'] = salvar_foto(); c['responsavel_id'] = g.user['id']
    with db():
        db().execute('INSERT INTO pets ('+','.join(c)+') VALUES ('+','.join('?' for _ in c)+')', tuple(c.values()))
    flash('Pet cadastrado com sucesso.')
    return redirect(url_for('procurar'))


def obter_pet(id):
    pet = db().execute('SELECT * FROM pets WHERE id=?',(id,)).fetchone()
    if not pet: abort(404,'Pet não encontrado.')
    return pet

@app.route('/api/pets/<int:id>', methods=['GET','POST','PUT'])
@login_obrigatorio('responsavel')
def pet_especifico(id):
    pet = obter_pet(id)
    if pet['responsavel_id'] != g.user['id']: abort(403)
    if request.method == 'GET': return render_template('formulario.html',pet=pet)
    c = campos(); c['foto'] = salvar_foto() or pet['foto']
    with db():
        db().execute('UPDATE pets SET '+','.join(k+'=?' for k in c)+' WHERE id=?', (*c.values(),id))
    flash('Pet atualizado.')
    return redirect(url_for('meus_pets'))

@app.get('/meus-pets')
@login_obrigatorio('responsavel')
def meus_pets():
    return render_template('conteudo.html', pets=db().execute('SELECT * FROM pets WHERE responsavel_id=? ORDER BY id DESC',(g.user['id'],)).fetchall(), filtros={}, meus=True)

@app.get('/mapa.html')
@app.get('/mapa/<int:id>')
def mapa(id=None):
    return render_template('mapa.html',pet=obter_pet(id) if id else None)

@app.post('/api/pets/<int:id>/pedidos')
@login_obrigatorio('adotante')
def pedidos_pet(id):
    conn = db()
    with conn:
        conn.execute('BEGIN IMMEDIATE')
        pet = obter_pet(id)
        if pet['status']=='adotado': abort(409,'Pet já adotado.')
        if conn.execute("SELECT id FROM pedidos_adocao WHERE pet_id=? AND adotante_id=? AND status='pendente'",(id,g.user['id'])).fetchone(): abort(409,'Já existe um pedido pendente.')
        conn.execute('INSERT INTO pedidos_adocao(pet_id,adotante_id,mensagem) VALUES(?,?,?)',(id,g.user['id'],request.form.get('mensagem','').strip()))
        conn.execute("UPDATE pets SET status='em_processo' WHERE id=?",(id,))
    flash('Pedido enviado.')
    return redirect(url_for('listar_pedidos'))

@app.get('/pedidos')
@login_obrigatorio()
def listar_pedidos():
    campo = 'p.responsavel_id' if g.user['perfil']=='responsavel' else 'pa.adotante_id'
    rows = db().execute('SELECT pa.*,p.nome AS pet_nome,u.nome AS adotante FROM pedidos_adocao pa JOIN pets p ON p.id=pa.pet_id JOIN usuarios u ON u.id=pa.adotante_id WHERE '+campo+'=? ORDER BY pa.id DESC',(g.user['id'],)).fetchall()
    return render_template('pedidos.html',pedidos=rows)

@app.route('/api/pedidos/<int:id>', methods=['POST','PATCH'])
@login_obrigatorio('responsavel')
def pedidos(id):
    decisao = request.form.get('status')
    if decisao not in ('aceito','recusado'): abort(400,'Decisão inválida.')
    conn = db()
    with conn:
        conn.execute('BEGIN IMMEDIATE')
        p = conn.execute('SELECT pa.*,p.responsavel_id FROM pedidos_adocao pa JOIN pets p ON p.id=pa.pet_id WHERE pa.id=?',(id,)).fetchone()
        if not p: abort(404)
        if p['responsavel_id'] != g.user['id']: abort(403)
        if p['status']!='pendente': abort(409,'Pedido já respondido.')
        conn.execute('UPDATE pedidos_adocao SET status=? WHERE id=?',(decisao,id))
        if decisao=='aceito':
            conn.execute("UPDATE pets SET status='adotado' WHERE id=?",(p['pet_id'],))
            conn.execute("UPDATE pedidos_adocao SET status='recusado' WHERE pet_id=? AND status='pendente'",(p['pet_id'],))
        elif not conn.execute("SELECT id FROM pedidos_adocao WHERE pet_id=? AND status='pendente'",(p['pet_id'],)).fetchone():
            conn.execute("UPDATE pets SET status='disponivel' WHERE id=?",(p['pet_id'],))
    flash('Pedido atualizado.')
    return redirect(url_for('listar_pedidos'))

with app.app_context():
    init_db()

if __name__=='__main__':
    app.run(debug=False)

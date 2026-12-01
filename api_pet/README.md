# Adote um Pet — projeto integrado

Aplicação Flask + HTML/Jinja + CSS + SQLite. O Flask serve tanto as telas quanto as rotas: não use Live Server para abrir os HTML diretamente.

## Instalação (Windows / PowerShell)

Abra a pasta que contém app.py no VS Code. Python 3.10 ou superior.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Abra http://127.0.0.1:5000 no navegador. Para Linux/macOS, use `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt` e `.venv/bin/python app.py`.

O banco e a chave de sessão são criados automaticamente em `instance/`. As fotos enviadas ficam em `static/uploads/`. O banco começa vazio: os cards antigos eram exemplos fixos, não registros reais. As imagens originais continuam em static e podem ser usadas para cadastrar pets de teste.

## Teste manual

1. Crie uma conta com perfil responsável e faça login.
2. Cadastre um pet, de preferência com uma das fotos originais. Informe a idade em meses e a cidade com UF.
3. Confira a listagem, os filtros, a edição em Meus pets e o mapa por cidade.
4. Saia e crie outra conta, desta vez com perfil adotante.
5. Solicite a adoção do pet. Veja o status em Pedidos.
6. Saia e retorne à conta responsável. Abra Pedidos e aceite ou recuse.
7. Ao aceitar, o pet sai da busca pública e continua em Meus pets. Ao recusar o último pedido pendente, volta a disponível.

Teste automatizado (usa banco temporário):

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_app
```

## Contrato de rotas

| Método | Rota | Função |
|---|---|---|
| GET | /, /index.html | Página inicial |
| GET/POST | /cadastro | Cadastro de conta |
| POST | /login | Autenticação |
| POST | /logout | Encerrar sessão |
| GET | /api/pets, /conteudo.html | Busca pública por espécie, porte, cidade e idade_max |
| GET | /formulario.html | Formulário de cadastro (responsável) |
| POST | /api/pets, /cadastrar-pet | Inserir pet (responsável) |
| GET/POST/PUT | /api/pets/<id> | Formulário e atualização pelo dono |
| GET | /meus-pets | Pets do responsável |
| GET | /mapa.html, /mapa/<id> | Mapa geral ou por pet |
| POST | /api/pets/<id>/pedidos | Solicitar adoção (adotante) |
| GET | /pedidos | Pedidos próprios ou recebidos |
| POST/PATCH | /api/pedidos/<id> | Aceitar ou recusar (dono do pet) |
| GET | /ping | Diagnóstico |

As rotas retornam HTML ou redirecionamentos, como planejado no código original; não são uma API REST JSON. Os formulários usam POST e os métodos PUT/PATCH permanecem disponíveis para clientes HTTP que enviem campos de formulário e token CSRF. Para testar com Postman mantenha o cookie da sessão e envie o token extraído do campo csrf do HTML, no formulário ou no cabeçalho X-CSRF-Token.

## Alterações e decisões

- Removida duplicidade de GET /api/pets; implementadas todas as funções antes inexistentes.
- SQLite substitui o SQL de estilo MySQL sem configuração ou schema no ZIP original.
- Templates usam url_for e dados reais; campos do formulário e banco alinhados.
- Login verdadeiro, cadastro de usuários, senha com hash, sessão, perfis, proteção CSRF e autorização por dono.
- Upload validado com Pillow e nomes únicos; imagens originais e identidade visual preservadas.
- Idade em meses; mapa usa cidade, sem coordenadas exatas (não fornecidas no projeto). Google Maps requer internet.
- Status de adoção controlado pelos pedidos para impedir inconsistências; não editável diretamente no formulário.
- Projeto destinado a laboratório local, não homologado para produção. Antes de publicar, configure HTTPS, servidor WSGI, backups, limites de autenticação e política de privacidade.

## Validação realizada na entrega

Sintaxe Python, parsing Jinja, referências de endpoints e schema SQLite verificados estaticamente. A instalação de Flask não foi possível no ambiente de revisão; execute os testes automatizados acima para validar o fluxo HTTP completo. Não foi realizado teste visual em navegador nem de carregamento do mapa externo.

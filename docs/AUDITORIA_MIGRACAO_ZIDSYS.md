# ZIDSYS — Auditoria técnica e preparação para migração
**Fase 1: só auditoria e diagnóstico.** Não foi alterado código, configuração nem dados.
Análise feita sobre o repositório real (`/app`), as dependências instaladas e a base MongoDB em execução (só leitura).
Nenhum valor de credencial ou segredo é reproduzido neste documento.

---

## 1. Arquitetura atual

### 1.1 Estrutura do repositório (ficheiros relevantes)
```
/app
├── .emergent/                 # PLATAFORMA Emergent (emergent.yml, cron/, markers/) — não migrar
├── .gitignore                 # ignora .env, *.env, test_credentials.md
├── README.md                  # vazio (29 bytes)
├── auth_testing.md, test_result.md, design_guidelines.json   # artefactos do processo Emergent
├── memory/                    # PRD.md, test_credentials.md (ignorado no git)
├── test_reports/              # relatórios de testes (iteration_1..5.json, pytest/*.xml)
├── tests/__init__.py
├── backend/
│   ├── server.py              # app FastAPI, todas as rotas /api, CORS, scheduler, startup
│   ├── auth.py                # JWT HS256 + bcrypt, seed do admin
│   ├── ingest.py              # pipeline RSS/arXiv/PubMed → Gemini → MongoDB
│   ├── trends.py              # cálculo de tendências (Science Radar)
│   ├── image_library.py       # biblioteca de imagens Unsplash + seleção automática
│   ├── emailer.py             # e-mail transacional (proxy Emergent)
│   ├── prerender.py           # HTML para crawlers
│   ├── seed_data.py           # categorias, fontes, 36 artigos demo
│   ├── requirements.txt       # 130 pacotes fixos (pip freeze)
│   ├── pytest.ini, tests/     # 5 ficheiros de testes de integração
│   └── .env                   # não versionado
└── frontend/
    ├── package.json, yarn.lock, craco.config.js, jsconfig.json
    ├── tailwind.config.js, postcss.config.js, components.json (shadcn)
    ├── plugins/health-check/  # plugin de dev server (Emergent)
    ├── public/ index.html, robots.txt, sitemap.xml (estático, desatualizado)
    └── src/
        ├── index.js, App.js (routing), App.css, index.css
        ├── setupProxy.js      # middleware de bots (SÓ no dev server)
        ├── lib/ api.js, format.js, seo.js, utils.js
        ├── context/ AuthContext.jsx, ThemeContext.jsx
        ├── components/ (Navbar, Footer, Layout, ArticleCard, ScienceRadar, Newsletter, ...) + ui/ (shadcn)
        ├── pages/ 12 páginas públicas + admin/ (AdminLogin, AdminDashboard, ArticleEditor)
        ├── hooks/use-toast.js, constants/testIds/
```

### 1.2 Tecnologias e versões
| Camada | Tecnologia | Versão |
|---|---|---|
| Frontend | React / React DOM | 19.0.0 |
| | **Create React App** (react-scripts) + CRACO | 5.0.1 / 7.1.0 (**não é Vite**) |
| | React Router DOM | 7.15.0 (BrowserRouter) |
| | TanStack Query, axios | 5.56.2 / 1.18.0 |
| | Tailwind CSS, shadcn/ui (Radix), lucide-react, sonner | 3.4.17 / várias / 0.516 / 2.0.3 |
| | Gestor de pacotes | yarn 1.22.22, Node 24 no ambiente |
| Backend | Python | 3.11.18 |
| | FastAPI / Starlette / Uvicorn | 0.110.1 / 0.37.2 / 0.25.0 |
| | Motor / PyMongo | 3.3.1 / 4.6.3 |
| | Pydantic | 2.13.5 |
| | PyJWT, bcrypt | 2.13.0 / 4.1.3 |
| | APScheduler | 3.11.3 |
| | feedparser, requests, httpx | 6.0.14 / 2.34.2 / 0.28.1 |
| | **emergentintegrations** (proprietário) | 0.2.0 |
| | litellm (wheel alojada pela Emergent) | 1.80.0 |
| Base de dados | MongoDB (local no pod) | `mongodb://localhost:27017`, shell 2.14.3 |

### 1.3 Ligações entre componentes
- Frontend → Backend: `axios` com `baseURL = ${REACT_APP_BACKEND_URL}/api` (`src/lib/api.js`). O token JWT vai no cabeçalho `Authorization: Bearer` (guardado em `localStorage.zidsys_token`).
- Na Emergent, o ingress encaminha `/api/*` para a porta 8001 e o resto para a 3000, **no mesmo domínio**.
- Backend → MongoDB: `AsyncIOMotorClient(MONGO_URL)`, base `DB_NAME`.
- Backend → externos: feeds RSS/Atom, arXiv, NCBI E-utilities (PubMed), Gemini (através do proxy Emergent), e-mail (através do proxy Emergent).
- Browser → externos: imagens `images.unsplash.com`, Google Fonts, script `assets.emergent.sh`, PostHog `ap.emergent.sh`.

---

## 2. Auditoria do frontend

| Ponto | Situação atual | Impacto na migração |
|---|---|---|
| Ferramenta de build | CRA + CRACO (`craco build`), webpack 5 | Para Vite é preciso migrar (secção 7.3) |
| Extensões | JSX em ficheiros `.js` (`App.js`, `index.js`) | Vite exige `.jsx` ou config do esbuild |
| Alias `@/` | definido em `craco.config.js` e `jsconfig.json` | replicar em `vite.config.js` (`resolve.alias`) |
| Variáveis de ambiente | `process.env.REACT_APP_BACKEND_URL` (2 sítios: `lib/api.js`, `setupProxy.js`) | passar para `import.meta.env.VITE_API_URL` |
| `index.html` | em `public/`, usa comentários CRA | passa para a raiz do projeto, com `<script type="module" src="/src/index.jsx">` |
| Scripts injetados | `https://assets.emergent.sh/scripts/emergent-main.js` + **PostHog** com chave e host Emergent (`ap.emergent.sh`) | **remover**: dependência e envio de telemetria para a Emergent (questão de RGPD) |
| devDependencies Emergent | `@emergentbase/overlay`, `@emergentbase/visual-edits` (tarballs em assets.emergent.sh) | remover |
| `plugins/health-check` | específico do dev server Emergent | remover |
| `setupProxy.js` (prerender de bots) | **só funciona no dev server**; não existe em alojamento estático | substituir por regras `.htaccess` (7.5) |
| Routing | `BrowserRouter`; rotas `/`, `/latest`, `/discoveries(/:slug)`, `/explained(/:slug)`, `/trending`, `/topics`, `/science/:slug`, `/search`, `/sources`, `/about`, `/contact`, `/admin/login`, `/admin` (protegida), `/admin/articles/...` | precisa de fallback SPA para `index.html` (`.htaccess`) |
| Fallback SPA | não existe (a Emergent trata disto) | **obrigatório** na Amen |
| CORS | o frontend não tem config própria; depende do `CORS_ORIGINS` do backend | com `api.zidsys.me` o pedido passa a ser cross-origin → lista explícita de origens |
| SEO | `lib/seo.js` (meta, canonical, OG, JSON-LD dinâmico); JSON-LD estático no `index.html`; `SITE_URL` fixo em `seo.js` | passar para variável de build |
| `robots.txt` | aponta para `https://zidsys.me/sitemap.xml` (estático, **desatualizado**) e `https://zidsys.me/api/sitemap.xml` | com API em subdomínio, `/api/sitemap.xml` deixa de existir em zidsys.me → reescrever ou apontar para `api.zidsys.me` |
| Imagens e recursos | **sem ficheiros locais**; todas as imagens são URLs Unsplash; fontes Google (`index.css` @import + `index.html`) | não há storage a migrar. Considerar alojar as fontes localmente (RGPD) |
| Documentos/uploads | não há funcionalidade de upload | — |

**Conclusão:** o código da aplicação (páginas e componentes) é portável. Todo o trabalho fica na camada de build/configuração (CRA→Vite), em remover scripts Emergent e em criar `.htaccess` para o fallback SPA e o encaminhamento de bots.

---

## 3. Auditoria do backend

### 3.1 Módulos e arranque
- Aplicação única `server:app` (FastAPI) com `APIRouter(prefix="/api")`.
- Arranque ASGI: na Emergent é o supervisor que corre `uvicorn server:app --host 0.0.0.0 --port 8001 --reload`. Não existe Dockerfile, Procfile nem pyproject.
- O evento `startup` (`@app.on_event`, já obsoleto mas funcional) faz o seguinte:
  - cria índices (`users.email` único, `articles.slug`, `articles.dedupe_hash`);
  - faz o seed do admin;
  - faz o seed do conteúdo (idempotente: só insere categorias/fontes se as coleções estiverem vazias e atualiza fontes conhecidas);
  - recalcula as tendências;
  - preenche imagens em falta;
  - arranca o APScheduler (ingestão a cada 6 h).

### 3.2 Endpoints (45 rotas, todas em `/api`)
- **Públicos:** `/`, `/sitemap.xml`, `/categories`, `/categories/{slug}`, `/topics`, `/trends`, `/sources`, `/articles`, `/articles/featured`, `/articles/{slug}`, `/articles/{slug}/related`, `/prerender`, `/search`, `POST /newsletter`, `POST /contact`, `POST /auth/login`, `GET /auth/me`, `POST /auth/logout`.
- **Admin:** 27 rotas, todas com `Depends(require_admin)`: stats, CRUD de artigos e ações (aprovar/rejeitar/publicar), fontes (toggle, auto-publish), categorias, tópicos, tendências (listar, apagar, recompute), newsletter, mensagens, ingestão (`run`, `runs`), `images/refresh`.
- **OpenAPI:** valores por omissão do FastAPI (`/docs`, `/redoc`, `/openapi.json`) **fora** do prefixo `/api`, por isso não são acessíveis na Emergent. Fora da Emergent ficam públicos se não forem desativados.

### 3.3 Dependências Python
- O `requirements.txt` tem 130 pacotes. Muitos não são usados pelo código: `google-api-python-client`, `google-generativeai`, `google-ai-generativelanguage`, `passlib`, `python-jose`, `requests-oauthlib`, entre outros.
- O **`litellm`** está fixado a uma wheel alojada em `customer-assets.emergentagent.com`. Fora da Emergent, `pip install` pode falhar se esse URL deixar de estar acessível.
- O **`emergentintegrations`** vem de um índice privado da Emergent.
- O que o código realmente importa é: fastapi, uvicorn, motor, pymongo, pydantic, email-validator, python-dotenv, PyJWT, bcrypt, apscheduler, feedparser, requests, httpx e emergentintegrations. É aqui que se recomenda substituir `emergentintegrations` por `google-genai`.

### 3.4 Variáveis de ambiente lidas pelo código
| Variável | Ficheiro | Obrigatória | Observação |
|---|---|---|---|
| `MONGO_URL`, `DB_NAME` | server.py | sim | |
| `JWT_SECRET` | auth.py | sim | |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | auth.py | não | **valores por omissão no código**, incluindo uma password fraca |
| `CORS_ORIGINS` | server.py | não | por omissão `*` |
| `SITE_URL` | server.py, prerender.py, emailer.py | sim (por omissão no sitemap) | |
| `EMERGENT_LLM_KEY` | ingest.py | sim | **chave Emergent**, injetada pela plataforma (não está no `.env`) |
| `EMERGENT_EMAIL_KEY` | emailer.py | sim | **chave Emergent** |
| `EMAIL_FROM_NAME`, `EMAIL_REPLY_TO`, `CONTACT_INBOX` | emailer.py, server.py | sim/não/sim | |

### 3.5 Autenticação e sessões
- O login devolve um JWT HS256 com 12 h de validade (`sub` = ObjectId do utilizador, `type: access`). É aceite por cookie `access_token` (httpOnly, Secure, SameSite=None) **ou** por Bearer. O frontend usa só o Bearer, guardado em `localStorage`.
- **Pontos a corrigir:**
  - Não há rate-limit nem bloqueio contra força bruta no login.
  - Não há refresh token nem revogação: o logout só apaga o token do lado do cliente.
  - `seed_admin` **repõe a password do admin para o valor do env em cada arranque**. É aceitável se o env for a fonte de verdade, mas é perigoso com os valores por omissão.
  - Só existe um papel (`admin`). Não há gestão de utilizadores na interface.
- Autorização: `require_admin` verifica `role == "admin"` em todas as rotas `/admin/*`. Está correto.

### 3.6 CORS, logs e erros
- O CORS usa `allow_origins` a partir do env (por omissão `*`) com `allow_credentials=True`. O Starlette, nesse caso, devolve a origem do pedido, o que é **permissivo de mais** para produção.
- Logging: `logging.basicConfig(INFO)`. Erros de ingestão ficam isolados por fonte e por entrada e são guardados em `ingestion_runs`. Os erros de e-mail ficam registados no próprio registo, com o estado da entrega.
- Não há handler global de exceções, nem logs estruturados, nem endpoint de health dedicado (`GET /api/` responde e pode servir).

### 3.7 Agendamento
- O APScheduler corre **dentro do processo web**, e há uma flag global `_running` em memória.
- Funciona com **1 processo**. Com vários workers ou réplicas, a ingestão corre em duplicado.
- Em plataformas serverless, ou que adormecem o serviço (por exemplo, planos gratuitos do Render), o agendamento não corre.
- A ingestão manual usa `asyncio.create_task` dentro do processo web.

---

## 4. Auditoria da base de dados

### 4.1 Coleções (contagens atuais, só leitura)
| Coleção | Docs | Índices | Campos principais |
|---|---|---|---|
| `articles` | 76 (36 demo, 18 reais publicados, 21 pendentes, 1 rejeitado) | `_id`, `slug`, `dedupe_hash` | id, slug, title, subtitle, summary, tldr, content{what_happened, why_it_matters, the_science, what_comes_next, limitations}, category_slug, category_name, source_name, source_url, image_url, image_tag, authors[], topics[], published_at, discovered_at, reading_time, scores, status, is_featured, is_explained, is_demo, auto_ingested, dedupe_hash, created_at, updated_at |
| `categories` | 10 | `_id` | id(=slug), name, slug, icon, accent, description, order |
| `sources` | 17 (9 rss, 1 pubmed, 7 sem `kind` = rss/preparadas) | `_id` | id, name, website, rss_url, api_url, kind, query, category(nome), active, auto_publish, reliability_score, default_image, last_checked, last_error |
| `topics` | 12 | `_id` | id, name, slug |
| `trends` | 15 | `_id` | id, slug, topic, trend_score, article_count, growth, indicator, related[], rank |
| `ingestion_runs` | 4 | `_id` | id, trigger, started_at, finished_at, fetched, created, skipped, errors[], error_count |
| `newsletter_subscribers` | 3 | `_id` | id, email, confirmation_email{status}, created_at |
| `contact_messages` | 3 | `_id` | id, name, email, reason, message, status, notification_email, autoreply_email |
| `users` | 1 (admin) | `_id`, `email` (único) | email, password_hash (bcrypt), name, role |

O volume total é de cerca de 240 KB de dados, pelo que cabe no tier gratuito M0 do Atlas.

### 4.2 Relações
- As relações são desnormalizadas e feitas por *slug*/nome, não por ObjectId:
  - `articles.category_slug` → `categories.slug`, com cópia de `category_name`;
  - `articles.source_name` → `sources.name`;
  - `sources.category` → `categories.name`.
- `articles.topics[]` são strings livres. `trends` é derivada dos artigos e pode ser recalculada.
- Os IDs aplicacionais são strings (`id`). Só `users._id` (ObjectId) é usado, como `sub` do JWT.

### 4.3 Validação e índices
- **Não há validadores de esquema** em nenhuma coleção. A validação é feita só por Pydantic na entrada da API.
- Índices em falta recomendados:
  - `articles`: `slug` **único**, `{status, published_at}`, `{category_slug, status}`, `topics`, `source_url`;
  - `newsletter_subscribers.email` único;
  - `sources.id`;
  - `contact_messages.created_at`.

### 4.4 Storage e dependências de infraestrutura
- Não há GridFS, uploads nem object storage. As imagens são URLs externas. **Não há dependência do Emergent Storage.**
- A única dependência da infraestrutura Emergent é o MongoDB local do pod (`localhost`). A migração para o Atlas é direta: basta trocar `MONGO_URL` e `DB_NAME`.

### 4.5 Procedimento de exportação e migração (a executar na fase seguinte)
1. Exportar a partir do ambiente atual: `mongodump --uri="$MONGO_URL" --db="$DB_NAME" --out=./dump_zidsys_$(date +%F)`. Opcionalmente, fazer também `mongoexport` por coleção, em JSON, para inspeção.
2. Verificar: contar documentos por coleção e comparar com a tabela 4.1.
3. Preparar o Atlas:
   - criar o cluster na região UE (por exemplo, Frankfurt/eu-central-1, por RGPD);
   - criar um utilizador da base com permissões `readWrite` só na base da ZIDSYS;
   - configurar a Network Access com o IP de saída do backend (evitar `0.0.0.0/0`).
4. Importar: `mongorestore --uri="mongodb+srv://<user>:<pass>@<cluster>/" --nsFrom="$DB_NAME.*" --nsTo="zidsys.*" ./dump_zidsys_<data>/$DB_NAME`.
5. Validar:
   - contagens iguais;
   - `users` com o hash bcrypt preservado (o login funciona com a mesma password);
   - criar os índices de 4.3.
6. **Atenção ao arranque:** `seed_content` não duplica dados (as coleções já têm conteúdo). Já `seed_admin` repõe a password do admin para `ADMIN_PASSWORD`, por isso tem de ser definida antes do primeiro arranque contra o Atlas.
7. **Não apagar a origem** até os critérios de aceitação (secção 9) serem cumpridos.

> Nota: a Emergent pode não expor `mongodump` para a base de produção. Se for o caso, pode-se exportar a partir da base de preview (os dados atuais auditados), ou criar um endpoint admin temporário de exportação JSON (fase 2, com aprovação).

---

## 5. Auditoria das funcionalidades

| Funcionalidade | Estado | Funciona fora da Emergent sem alterações? |
|---|---|---|
| Website público (12 páginas, tema claro/escuro, SEO) | OK | **Sim**, depois do build Vite e do fallback SPA |
| Painel admin (stats, artigos, fontes, categorias, tópicos, tendências, newsletter, mensagens, ingestão) | OK | Sim |
| Gestão de utilizadores | **Não existe** (1 admin via env/seed) | n/a |
| Gestão de artigos e editor completo | OK | Sim |
| Categorias e etiquetas (tópicos) | OK | Sim |
| Pesquisa (regex MongoDB) | OK | Sim (ver segurança: regex sem escape) |
| Integração RSS/Atom, arXiv, PubMed | OK | Sim (HTTP direto às fontes) |
| Processamento automático e deduplicação | OK | Sim, se houver um processo persistente |
| **Integração Gemini** (classificação e resumos) | OK | **Não**: usa `emergentintegrations` + `EMERGENT_LLM_KEY` (proxy Emergent). Reescrever com `google-genai` e `GEMINI_API_KEY` |
| Sistema de publicação (auto-publish por fonte, revisão) | OK | Sim |
| **Agendamento a cada 6 h** | OK (APScheduler em processo) | Só com um processo persistente e único; caso contrário, usar um cron externo |
| Gestão de imagens (biblioteca Unsplash) | OK | Sim (hotlink Unsplash; ver licença) |
| **E-mail** (boas-vindas, notificação, auto-resposta) | Código OK; envio bloqueado por créditos | **Não**: proxy `integrations.emergentagent.com` + `EMERGENT_EMAIL_KEY`. Substituir por Resend próprio ou SMTP |
| **Prerender para bots** | OK no preview | **Não** em alojamento estático (`setupProxy.js` só corre no dev server). Precisa de `.htaccess` |
| Sitemap dinâmico | OK | Sim, se o `robots.txt` for ajustado ao domínio da API |
| Estatísticas e analytics | Só stats internas do admin | O **PostHog do `index.html` é da Emergent**, não do cliente: remover e, se necessário, configurar analytics próprio |
| Segurança e permissões | JWT + `role` | Sim (ver secção 6) |

---

## 6. Auditoria de segurança (sem valores)

| # | Severidade | Constatação | Recomendação |
|---|---|---|---|
| S1 | Alta | `auth.py` tem valores por omissão para `ADMIN_EMAIL`/`ADMIN_PASSWORD` (password fraca) | remover os valores por omissão e falhar se faltarem |
| S2 | Alta | CORS `*` com credentials | lista explícita: `https://zidsys.me,https://www.zidsys.me` |
| S3 | Alta | Login sem rate-limit nem bloqueio | limitar por IP e por e-mail (por exemplo, slowapi ou contador em Mongo) |
| S4 | Média | Pesquisa com `$regex` a partir do input do utilizador **sem `re.escape`** (risco de ReDoS ou consultas pesadas) | escapar e limitar o tamanho; idealmente usar um índice de texto |
| S5 | Média | `/newsletter` e `/contact` sem rate-limit por IP (a auto-resposta tem limite de 3/h por e-mail) | rate-limit por IP e captcha leve (por exemplo, Cloudflare Turnstile) |
| S6 | Média | JWT em `localStorage` (exposto a XSS); sem revogação | aceitável a curto prazo; a médio prazo, cookie httpOnly com SameSite=Lax no subdomínio |
| S7 | Média | `/docs` e `/openapi.json` públicos fora da Emergent | desativar em produção (`docs_url=None`) ou proteger |
| S8 | Média | Telemetria PostHog para a Emergent e script `emergent-main.js` | remover (RGPD e independência) |
| S9 | Baixa | Sem cabeçalhos de segurança (HSTS, CSP, X-Frame-Options, etc.) | adicionar no `.htaccess` e no proxy da API |
| S10 | Baixa | Sitemap gerado sem XML-escape | escapar (os slugs atuais são seguros) |
| S11 | Info | `.env` e `test_credentials.md` estão no `.gitignore` | OK. Confirmar que nenhum segredo entra no histórico git antes de publicar no GitHub |
| S12 | Info | A chave PostHog está em claro no `index.html` (chave pública da Emergent) | remover com S8 |
| S13 | Info | Há segredos guardados no `.env` local do preview | **rodar o `JWT_SECRET` e a password do admin na migração**. As chaves Emergent deixam de ser usadas |

**HTTPS:** hoje é a Emergent que o garante. Na Amen é preciso SSL (Let's Encrypt) para `zidsys.me` e `www`. No serviço da API, TLS no subdomínio `api.zidsys.me`. O cookie Secure/SameSite=None exige HTTPS.

**RGPD (dados pessoais: e-mails de subscritores, nome, e-mail e mensagem de contacto, e-mail do admin):**
- Não há página de **Política de Privacidade** nem aviso de cookies/analytics.
- A newsletter não tem **link de cancelamento** nem dupla confirmação (double opt-in).
- Não há política de retenção nem forma de apagar subscritores ou mensagens a pedido (apagar existe para outras entidades, não para estas).
- As Google Fonts são carregadas a partir dos servidores da Google (transferência de IP): recomenda-se alojá-las localmente.
- O Atlas e o backend devem ficar na UE. É preciso um DPA com o fornecedor de e-mail e com a Google (Gemini). Só se envia ao Gemini conteúdo público das fontes, não dados pessoais (verificado em `ingest.py`).

---

## 7. Preparação para migração (propostas — não foram criados ficheiros)

### 7.1 Estrutura recomendada do repositório GitHub
```
zidsys/
├── README.md
├── .gitignore                 # .env*, node_modules, dist, __pycache__, dumps/
├── docs/ (MIGRACAO.md, OPERACAO.md, BACKUP.md)
├── backend/
│   ├── app/ (main.py, auth.py, ingest.py, trends.py, image_library.py, emailer.py, prerender.py, seed_data.py)
│   ├── scripts/ (run_ingestion.py, create_indexes.py)
│   ├── tests/
│   ├── requirements.txt       # mínimo, sem pacotes Emergent
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── index.html, vite.config.js, package.json, tailwind/postcss config
│   ├── public/ (robots.txt, .htaccess, favicon)
│   ├── src/ (mesmo código; .js com JSX → .jsx)
│   └── .env.example
└── .github/workflows/ (ci.yml, ingest-cron.yml opcional)
```
Não migrar: `.emergent/`, `test_reports/`, `test_result.md`, `auth_testing.md`, `memory/`, `frontend/plugins/health-check/`.

### 7.2 Dockerfile do backend (proposta)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
# 1 worker: o scheduler corre em processo (ver 7.8)
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--proxy-headers"]
```
`requirements.txt` mínimo proposto:
```
fastapi==0.110.1
uvicorn[standard]==0.25.0
motor==3.3.1
pymongo==4.6.3
pydantic==2.13.5
email-validator==2.3.0
python-dotenv==1.2.3
PyJWT==2.13.0
bcrypt==4.1.3
APScheduler==3.11.3
feedparser==6.0.14
requests==2.34.2
httpx==0.28.1
google-genai==2.23.0
```

### 7.3 Frontend React + Vite (proposta)
- `yarn remove react-scripts @craco/craco @emergentbase/overlay @emergentbase/visual-edits` e `yarn add -D vite @vitejs/plugin-react`.
- `vite.config.js`: `plugins:[react()]`, `resolve.alias {'@': path.resolve(__dirname,'src')}`, `build.outDir 'dist'`.
- Renomear `src/index.js` → `index.jsx` e `App.js` → `App.jsx`, e mover `public/index.html` para a raiz:
  - remover o script `emergent-main.js`, o bloco PostHog e o handler de erros `PerformanceServerTiming`;
  - adicionar `<script type="module" src="/src/index.jsx"></script>`.
- Substituir `process.env.REACT_APP_BACKEND_URL` por `import.meta.env.VITE_API_URL`, e o `SITE_URL` fixo em `seo.js` por `import.meta.env.VITE_SITE_URL`.
- Apagar `src/setupProxy.js` (passa para o `.htaccess`).
- Scripts: `"dev": "vite"`, `"build": "vite build"`, `"preview": "vite preview"`. O resultado é `dist/`, para enviar por FTP/SFTP para o `public_html` da Amen.

### 7.4 `.env.example`
**backend/.env.example**
```
MONGO_URL=mongodb+srv://<utilizador>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
DB_NAME=zidsys
JWT_SECRET=<gerar 64+ caracteres aleatórios>
ADMIN_EMAIL=<email do administrador>
ADMIN_PASSWORD=<password forte>
CORS_ORIGINS=https://zidsys.me,https://www.zidsys.me
SITE_URL=https://zidsys.me
GEMINI_API_KEY=<chave Google AI Studio>
GEMINI_MODEL=gemini-3-flash-preview
EMAIL_PROVIDER=resend
RESEND_API_KEY=<chave Resend>
EMAIL_FROM=ZIDSYS <noreply@zidsys.me>
EMAIL_REPLY_TO=info@zidsys.me
CONTACT_INBOX=info@zidsys.me
CRON_SECRET=<token para o endpoint de ingestão agendada>
ENABLE_SCHEDULER=true
```
**frontend/.env.example**
```
VITE_API_URL=https://api.zidsys.me
VITE_SITE_URL=https://zidsys.me
```
Com o fim do prefixo `/api` partilhado, o `lib/api.js` passa a usar `${VITE_API_URL}/api`. O prefixo mantém-se no backend.

### 7.5 `.htaccess` para a Amen (Apache — confirmar no plano contratado)
```apache
RewriteEngine On
# HTTPS + domínio canónico
RewriteCond %{HTTPS} off
RewriteRule ^ https://zidsys.me%{REQUEST_URI} [L,R=301]
# Sitemap dinâmico da API
RewriteRule ^sitemap\.xml$ https://api.zidsys.me/api/sitemap.xml [L,R=302]
# Prerender para crawlers (requer mod_proxy; se indisponível usar R=302 — menos ideal)
RewriteCond %{HTTP_USER_AGENT} (googlebot|bingbot|duckduckbot|yandex|baiduspider|applebot|facebookexternalhit|twitterbot|linkedinbot|slackbot|discordbot|whatsapp|telegrambot) [NC]
RewriteCond %{REQUEST_URI} ^/($|latest|discoveries|explained|trending|topics|sources|about|contact|science/) 
RewriteRule ^(.*)$ https://api.zidsys.me/api/prerender?path=/$1 [P,L,QSA]
# Fallback SPA
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^ /index.html [L]
Header always set Strict-Transport-Security "max-age=31536000; includeSubDomains"
Header always set X-Content-Type-Options "nosniff"
Header always set X-Frame-Options "DENY"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
```
**Risco:** o alojamento partilhado da Amen pode não permitir `[P]` (mod_proxy). Nesse caso há três alternativas:
- (a) Cloudflare à frente do domínio, com um Worker que encaminha os bots;
- (b) alojar o frontend no mesmo serviço do backend;
- (c) aceitar o render JS do Google: a Google executa JS, e o JSON-LD e as meta tags dinâmicas já existem.

### 7.6 MongoDB Atlas
- Cluster M0/M10 na região UE, com utilizador dedicado `readWrite` na base `zidsys` e IP allowlist do backend.
- Backups: o M0 não tem backups automáticos, por isso fazer `mongodump` agendado (7.9). O M10+ tem snapshots contínuos.
- Criar os índices de 4.3.

### 7.7 Domínio, DNS e CORS (Amen)
| Registo | Valor |
|---|---|
| `zidsys.me` A/ALIAS | alojamento web Amen |
| `www` CNAME | `zidsys.me` (redireciona 301 para o domínio raiz) |
| `api` CNAME/A | serviço do backend (Render, Railway, Fly.io, VPS, etc.) |
| MX / SPF / DKIM / DMARC | caixa info@zidsys.me e registos do fornecedor de e-mail (Resend) |

`CORS_ORIGINS=https://zidsys.me,https://www.zidsys.me`. `SITE_URL=https://zidsys.me`.

### 7.8 Processamento automático independente
Opção A (simples): manter o APScheduler, com um único processo/réplica sempre ligado (VPS, Railway, Fly com `min_machines=1`).

Opção B (recomendada para robustez):
- `ENABLE_SCHEDULER=false` na web;
- um cron externo (GitHub Actions `schedule: '0 */6 * * *'`, cron-job.org ou cron do VPS) chama `POST https://api.zidsys.me/api/cron/ingest` com `Authorization: Bearer $CRON_SECRET`, ou corre `python scripts/run_ingestion.py`;
- precisa de um pequeno endpoint ou script novo (fase 2);
- a flag `_running` deve passar a lock em Mongo para evitar execuções concorrentes.

### 7.9 Instalação, build e execução
```bash
# Backend
cd backend && python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && cp .env.example .env   # preencher
uvicorn server:app --host 0.0.0.0 --port 8000             # dev
docker build -t zidsys-api . && docker run --env-file .env -p 8000:8000 zidsys-api   # prod
# Frontend
cd frontend && yarn install && cp .env.example .env.production
yarn build            # gera dist/
# enviar dist/* + .htaccess para public_html na Amen (SFTP/FTP)
```

### 7.10 Backup e recuperação
- **Diário:** `mongodump --uri="$MONGO_URL" --db=zidsys --gzip --archive=zidsys_$(date +%F).gz`, por exemplo num GitHub Action com upload para storage privado. Reter 30 dias.
- **Antes de cada deploy:** fazer um dump manual.
- **Recuperação:** `mongorestore --uri="$MONGO_URL" --gzip --archive=<ficheiro> --drop` (só depois de confirmar o ficheiro). Validar contagens e login.
- **Código:** a tag git de cada release é o ponto de reposição.

### 7.11 Rollback
1. Durante a migração, **manter a app Emergent ativa** até aos critérios de aceitação.
2. DNS com TTL baixo (300 s) nas 48 h antes da troca; para voltar atrás, repor os registos anteriores.
3. Backend: redeploy da tag anterior (imagem Docker versionada).
4. Frontend: guardar o `dist/` anterior em `public_html_backup_<data>` e repô-lo.
5. Dados: restaurar o último dump. Os artigos ingeridos depois da troca podem ser reingeridos, porque a deduplicação evita duplicados.

---

## 8. Testes de independência

| Dependência Emergent | Onde | Resultado sem ela | Alteração necessária |
|---|---|---|---|
| **Emergent Runtime** (supervisor, ingress `/api`, hot-reload) | execução de backend/frontend | sem gestor de processo nem routing | Dockerfile/uvicorn; subdomínio da API; `VITE_API_URL` |
| **Emergent Database** (Mongo local do pod) | `MONGO_URL` | sem dados | Atlas + `mongodump`/`mongorestore` |
| **Emergent Authentication** | **não é usada** (JWT próprio) | funciona | só rodar segredos e corrigir S1/S3 |
| **Emergent Storage** | **não é usado** | funciona | nenhuma |
| **Emergent LLM (Universal Key) via `emergentintegrations`** | `ingest.py` | a ingestão falha na fase de IA (as entradas ficam em erro, mas nada é guardado) | reescrever `classify_and_summarize` com `google-genai` + `GEMINI_API_KEY` (cerca de 20 linhas) |
| **Emergent Email** (`integrations.emergentagent.com`) | `emailer.py` | os e-mails ficam com estado `failed`, mas os formulários continuam a funcionar | trocar `send_email` por Resend próprio (domínio zidsys.me verificado) ou SMTP Amen |
| **Pacotes privados** (`emergentintegrations`, wheel `litellm`, `@emergentbase/*`) | requirements, package.json | o `pip`/`yarn install` pode falhar | remover |
| **Scripts e telemetria** (`emergent-main.js`, PostHog `ap.emergent.sh`) | `index.html` | carregam recursos externos da Emergent | remover |
| **Cron Emergent** (`.emergent/cron/*`) | não usado pela app (o agendamento é APScheduler) | — | não migrar |
| **Prerender via dev server** | `setupProxy.js` | os bots recebem a SPA | `.htaccess`, Worker ou alternativa (7.5) |

**Conclusão:** hoje o projeto **não arranca de forma independente** sem as alterações acima. Mesmo assim, as dependências estão bem localizadas em 2 ficheiros de backend (`ingest.py`, `emailer.py`), na configuração de build do frontend e no `index.html`.

---

## 9. Relatório final

### 9.1 Arquitetura atual
SPA em CRA servida pelo dev server da Emergent, FastAPI com scheduler em processo e MongoDB local, tudo no mesmo pod e domínio. A IA e o e-mail passam por proxies Emergent.

### 9.2 Arquitetura proposta
```
Browser ──► zidsys.me (Amen, estático: React+Vite dist + .htaccess)
   │            └─ bots ─► api.zidsys.me/api/prerender
   └──XHR──► api.zidsys.me (FastAPI em Docker; Render/Railway/Fly/VPS, região UE)
                 ├─► MongoDB Atlas (UE)
                 ├─► Gemini API (google-genai)
                 ├─► Resend / SMTP (domínio zidsys.me)
                 └─► Feeds RSS / arXiv / PubMed
Cron externo (GitHub Actions) ──► POST /api/cron/ingest (Bearer CRON_SECRET)
GitHub: código + CI; backups mongodump diários
```

### 9.3 Inventário de dependências
Ver 1.2 (versões), 3.3 (Python) e 2 (npm). Serviços externos:
- feeds RSS de 9+ publicações;
- arXiv API;
- NCBI E-utilities;
- Gemini (hoje via proxy Emergent);
- e-mail (hoje via proxy Emergent);
- Unsplash (hotlink de imagens);
- Google Fonts;
- PostHog/Emergent (telemetria, a remover).

### 9.4 Problemas encontrados
1. Frontend em CRA, não em Vite.
2. IA presa ao `emergentintegrations` e à chave Emergent.
3. E-mail preso ao proxy Emergent (e hoje bloqueado por créditos).
4. Prerender só funciona no dev server.
5. Scripts e telemetria Emergent no `index.html`.
6. Pacotes privados Emergent no requirements e no package.json; requirements inchado.
7. Scheduler em processo, sem lock distribuído.
8. Segurança: S1–S5 e S7.
9. RGPD: sem política de privacidade, sem cancelamento da newsletter, sem retenção definida, Google Fonts remotas.
10. `robots.txt` e sitemap estático desatualizados; `SITE_URL` fixo no frontend.
11. Faltam índices (incluindo `slug` único) e validação de esquema.
12. Não existe gestão de utilizadores (só um admin via env).

### 9.5 Alterações necessárias (fase 2)
| # | Alteração | Ficheiros |
|---|---|---|
| A1 | Gemini direto (`google-genai`, `GEMINI_API_KEY`, `GEMINI_MODEL`) | `ingest.py`, requirements |
| A2 | E-mail com fornecedor próprio | `emailer.py`, `.env` |
| A3 | Remover os valores por omissão do admin; CORS explícito; rate-limit no login e nos formulários; escape do regex; desativar `/docs` em produção | `auth.py`, `server.py` |
| A4 | Endpoint/script de ingestão para cron externo + lock em Mongo + `ENABLE_SCHEDULER` | `server.py`, `ingest.py`, `scripts/` |
| A5 | Migração CRA→Vite, variáveis `VITE_*`, limpar o `index.html`, remover `setupProxy`, `.htaccess` | frontend |
| A6 | requirements mínimo, Dockerfile, `.env.example`, README | raiz/backend |
| A7 | Índices (`create_indexes.py`) | backend |
| A8 | RGPD: página de privacidade, link e endpoint de cancelamento da newsletter, apagar subscritores/mensagens no admin, fontes locais | frontend + backend |
| A9 | `robots.txt` e sitemap para o novo domínio da API; remover o `sitemap.xml` estático | frontend/public |

### 9.6 Riscos de migração
| Risco | Probabilidade | Mitigação |
|---|---|---|
| A Amen não suporta `mod_proxy` ou `.htaccess` avançado | Média | confirmar o plano; Cloudflare Worker; ou aceitar o render JS |
| Exportar a base de produção Emergent não é possível diretamente | Média | exportar do preview ou endpoint admin temporário de exportação |
| Serviço do backend adormece (planos grátis) e o scheduler falha | Alta em planos grátis | cron externo (A4) + plano sempre ligado |
| Mudança do modelo/SDK Gemini altera o formato JSON | Baixa | o parser `_extract_json` é tolerante; testar 1 execução |
| CORS/HTTPS mal configurados bloqueiam o admin | Média | checklist 9.9; testar a partir de `zidsys.me` real |
| Entregabilidade do e-mail (SPF/DKIM) | Média | verificar o domínio no fornecedor antes da troca |
| Perda de dados na troca | Baixa | dump antes e depois, comparar contagens, manter a origem ativa |

### 9.7 Funcionalidades não migráveis sem alterações
- Resumos e classificação por IA (A1).
- Envio de e-mails (A2).
- Prerender para bots (A5/7.5).
- Agendamento fiável em plataformas que adormecem ou têm várias réplicas (A4).
- Build do frontend fora da Emergent: hoje funciona com CRA depois de remover os pacotes `@emergentbase`, mas o objetivo é Vite (A5).

### 9.8 Plano faseado e complexidade
| Fase | Âmbito | Complexidade | Esforço estimado |
|---|---|---|---|
| 0 | Preparar contas: GitHub, Atlas (UE), Google AI Studio, fornecedor de e-mail, serviço do backend, confirmar as capacidades da Amen | Baixa | 0,5 dia |
| 1 | Backend independente: A1, A2, A3, A6, A7 + testes locais contra o Atlas | Média | 1–1,5 dias |
| 2 | Frontend Vite: A5, A9 + build + teste local | Média | 1 dia |
| 3 | Agendamento externo (A4) + RGPD (A8) | Média | 1 dia |
| 4 | Migração de dados (4.5) para o Atlas + validação | Baixa | 0,5 dia |
| 5 | Deploy: API em `api.zidsys.me`, frontend na Amen, DNS/SSL, smoke tests | Média | 0,5–1 dia |
| 6 | Período paralelo (48–72 h), monitorização, desligar a Emergent | Baixa | — |
| **Total** | | **Média** | **≈ 4,5–6 dias de trabalho técnico** |

### 9.9 Critérios de aceitação
1. `pip install -r requirements.txt` e `yarn install && yarn build` correm sem nenhum URL `emergent*`. `grep -ri emergent` no código devolve 0 resultados (exceto documentação).
2. `https://zidsys.me` serve a SPA. O refresh em `/discoveries/<slug>`, `/science/physics` e `/admin` não dá 404.
3. `https://api.zidsys.me/api/` responde. Pedidos a partir de outras origens são bloqueados por CORS.
4. O login de admin funciona com a password migrada ou rodada. O login falhado repetido é limitado.
5. As contagens das 9 coleções no Atlas são iguais às da origem (tabela 4.1).
6. Uma ingestão manual e uma agendada (cron externo) criam artigos com resumo Gemini, imagem e tópicos, sem duplicados.
7. A newsletter e o contacto enviam e-mails reais (estado `sent`), com SPF/DKIM válidos.
8. Um pedido com User-Agent Googlebot a um artigo devolve HTML completo, ou a alternativa aprovada está documentada.
9. `/sitemap.xml` e `robots.txt` são válidos no novo domínio. O Search Console aceita o sitemap.
10. Os cabeçalhos HTTPS/HSTS estão presentes. `/docs` não é público. Não há segredos no repositório nem no histórico git.
11. Existe uma política de privacidade e um link de cancelamento da newsletter.
12. Um backup diário foi gerado e uma restauração foi testada num ambiente temporário.

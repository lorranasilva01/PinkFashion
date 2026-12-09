# 🌸 Pink Fashion — Equipe 12

**Sistema de Loja de Roupas e Calçados (Vendas, Grade e Trocas)**
Trabalho escolar desenvolvido em **Python + Streamlit**, com persistência em arquivos
`.csv` e regras de negócio testadas automaticamente.

> **Roda em Windows, macOS e Linux.** Na primeira execução o próprio projeto cria o
> ambiente virtual e instala tudo o que precisa. Depois é só abrir.

---

## ✅ O que o sistema faz

| Módulo | Recursos |
|---|---|
| 🏠 **Início** | Visão geral (peças, vendas, receita), categorias, radar de estoque com alertas de esgotados e últimas vendas |
| 👕 **Inventário** | Cadastro por **grade** (P/M/G/GG e numeração 34–44), soma automática de item repetido, ajuste de quantidade/preço, filtros por nome, cor, categoria, tamanho e status |
| 🛒 **Terminal de vendas** | Comanda com vários itens, **desconto progressivo automático**, resumo (subtotal, desconto, total), baixa de estoque e recibo da última venda |
| 🔁 **Trocas e devoluções** | Seleção de venda anterior, item/quantidade a devolver, troca por outro item da grade com validação de estoque, diferença de valor e histórico |
| 📊 **Relatórios** | Estoque filtrado + gráfico, lista de **esgotados**, histórico de vendas com detalhes e histórico de trocas, com download em CSV |

### Regra de desconto

| Peças na venda | Desconto |
|---|---|
| 1 a 2 | sem desconto |
| **3 a 4** | **5%** |
| **5 ou mais** | **15%** |

O percentual é aplicado sobre o **subtotal bruto** da venda, somando **todas** as peças
da comanda. A regra completa fica sempre disponível no botão **⚡ Regras de desconto**,
em qualquer módulo do sistema.

### Navegação

O menu lateral mostra cada módulo com **ícone, nome e uma descrição curta**; o módulo
aberto fica destacado em pink. Na tela inicial há atalhos diretos para o terminal de
vendas e para o cadastro na grade.

### Persistência

- `estoque.csv` — uma linha por **artigo + cor + tamanho** (a grade)
- `vendas.csv` — uma venda por linha, com itens em JSON, desconto e total
- `trocas.csv` — cada devolução/troca com itens devolvidos, novos e diferença de valor

Os arquivos são criados automaticamente com dados de exemplo no primeiro uso.
Toda alteração é salva na hora; a barra lateral ainda oferece:

- **💾 Salvar agora** — grava o estado atual nos CSVs
- **🔄 Recarregar dos CSVs** — lê novamente os arquivos
- **♻️ Restaurar dados de exemplo** — reinicia a demonstração

---

## 🚀 Como rodar em qualquer computador

### Requisito único

Ter o **Python 3.11 ou superior** instalado ([python.org/downloads](https://www.python.org/downloads/)).
Recomendamos o **Python 3.12**, que é a versão usada e testada pela equipe.

> No Windows, marque **“Add Python to PATH”** durante a instalação.

### O jeito mais fácil

| Sistema | Como abrir |
|---|---|
| **Windows** | Dê **duplo clique em `run.bat`** |
| **macOS** | Dê **duplo clique em `run.command`** (ou `./run.sh` no Terminal) |
| **Linux** | No Terminal: `./run.sh` |
| **Qualquer sistema** | `python run.py` (ou `python3 run.py`) |

> No **macOS/Linux**, se o projeto veio de um `.zip`, libere os atalhos uma vez:
> `chmod +x run.sh run.command`.

O launcher faz tudo sozinho:

1. cria a pasta `.venv` (ambiente isolado do projeto);
2. instala as dependências de `requirements.txt` — só quando necessário;
3. inicia o Streamlit e abre o navegador.

Na primeira execução pode levar alguns minutos por causa da instalação. Depois o
app abre em poucos segundos. A aplicação fica em **http://localhost:8501**
(se a porta estiver ocupada, o launcher escolhe a próxima livre e mostra o endereço).
Para parar: **Ctrl+C** ou feche a janela.

### Opções úteis do launcher

```bash
python run.py --test            # instala dependências de teste e roda o pytest
python run.py --reinstall       # força reinstalar as dependências
python run.py --no-browser      # não abre o navegador automaticamente
python run.py --server.port 8502  # usa outra porta
```

### Windows — PowerShell

Se preferir PowerShell:

```powershell
.\run.ps1
```

> Se aparecer *“a execução de scripts foi desabilitada neste sistema”*, use o
> `run.bat` (duplo clique) ou rode apenas nesta chamada:
>
> ```powershell
> powershell -ExecutionPolicy Bypass -File .\run.ps1
> ```

### macOS / Linux

```bash
chmod +x run.sh run.command   # só na primeira vez (se necessário)
./run.sh
```

Se preferir chamar o Python direto:

```bash
python3 run.py
```

### Modo manual (sem o launcher)

```bash
# 1) criar o ambiente
python -m venv .venv

# 2) instalar as dependências
# Windows:
.venv\Scripts\python -m pip install -r requirements.txt
# macOS/Linux:
.venv/bin/python -m pip install -r requirements.txt

# 3) iniciar o app
# Windows:
.venv\Scripts\python -m streamlit run app.py
# macOS/Linux:
.venv/bin/python -m streamlit run app.py
```

### Problemas comuns

| Sintoma | Solução |
|---|---|
| “Python não encontrado” | Instale o Python 3.11+ e marque **Add Python to PATH** |
| Scripts bloqueados no PowerShell | Use `run.bat` ou `powershell -ExecutionPolicy Bypass -File .\run.ps1` |
| Erro ao criar `.venv` no Linux | `sudo apt install python3-venv` e tente de novo |
| Dependências quebradas | `python run.py --reinstall` |
| Mudei a pasta do projeto e parou de funcionar | Apague a pasta `.venv` e rode o launcher novamente |
| Porta 8501 ocupada | O launcher troca sozinho; ou use `python run.py --server.port 8502` |
| Navegador não abriu | Acesse o endereço mostrado no terminal (ex.: `http://localhost:8501`) |

---

## 🧪 Testes

As regras de negócio têm testes automatizados (desconto, baixa de estoque,
duplicidade na grade, devolução, troca e limites).

Maneira mais fácil (instala as dependências de teste automaticamente):

```bash
python run.py --test
```

Resultado esperado: **21 testes aprovados**.

Ou manualmente:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

> O GitHub Actions também roda esses testes em **Windows, macOS e Linux**
> a cada `push` (veja `.github/workflows/ci.yml`).

---

## 🗂️ Estrutura do projeto

```text
app.py                    # entrada: configuração, tema, navegação e roteamento
run.py                    # inicializador universal (Windows/macOS/Linux)
run.bat / run.ps1         # atalhos para Windows
run.sh / run.command      # atalhos para macOS/Linux

core/
  schema.py               # colunas dos CSVs, categorias e tamanhos
  utils.py                # moeda, datas, normalização, ids e ErroDeNegocio
  sales.py                # desconto progressivo, carrinho e finalização da venda
  inventory.py            # cadastro/soma de grade, ajustes e filtros
  exchanges.py            # devoluções e trocas com validação de estoque
  storage.py              # leitura/escrita dos CSVs e inicialização
  seed.py                 # catálogo e vendas de exemplo
  ui.py                   # componentes e navegação da interface

telas/
  inicio.py               # dashboard
  inventario.py           # cadastro + consulta
  vendas.py               # terminal de vendas
  trocas.py               # trocas e devoluções
  relatorios.py           # relatórios e filtros

tests/test_regras_negocio.py
APRESENTACAO.md           # briefing da apresentação (para gerar o PDF)
.streamlit/config.toml    # tema pink nativo do Streamlit
.github/workflows/ci.yml  # testes automáticos em 3 sistemas
requirements.txt          # dependências do app
requirements-dev.txt      # dependências de teste (pytest)
estoque.csv / vendas.csv / trocas.csv
empacotar.ps1             # gera o .zip de entrega sem a .venv
```

---

## 🐙 Publicar no GitHub

O `.gitignore` já impede o envio da `.venv`, caches e arquivos de segredo. Os CSVs
ficam versionados de propósito, para a demonstração abrir com dados prontos.

### Primeira publicação (repositório novo)

1. Crie um repositório em [github.com/new](https://github.com/new) **sem** marcar
   “Add a README” nem “Add .gitignore” (o projeto já tem os dois).
2. Na pasta do projeto, rode:

```bash
git init
git add .
git commit -m "Pink Fashion - Equipe 12"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/PinkFashion.git
git push -u origin main
```

Troque `SEU-USUARIO` pelo seu usuário do GitHub.

### Atualizações depois

```bash
git add .
git commit -m "Descreva o que mudou"
git push
```

### Este projeto já tem repositório configurado

O remoto atual é `https://github.com/lorranasilva01/PinkFashion.git`. Para conferir
ou trocar:

```bash
git remote -v
git remote set-url origin https://github.com/lorranasilva01/PinkFashion.git
git push -u origin main
```

> **Nunca envie a `.venv`.** Ela é específica de cada computador.
> Se ela aparecer no `git status`, confira se o `.gitignore` está sendo respeitado.

### Colocar online (opcional — funciona em qualquer navegador)

Com o projeto no GitHub, dá para publicar de graça no **Streamlit Community Cloud**:

1. Acesse [share.streamlit.io](https://share.streamlit.io) e entre com o GitHub.
2. Clique em **New app** e escolha o repositório `PinkFashion`.
3. Branch: `main` · Main file path: `app.py`.
4. Clique em **Deploy**.

Assim qualquer pessoa abre o sistema por um link, sem instalar nada.

> No Streamlit Cloud os arquivos CSV são temporários: ao reiniciar o app, os dados
> voltam ao exemplo. Para a demonstração completa com persistência, rode localmente.

---

## 🌸 Apresentação

O arquivo **`APRESENTACAO.md`** é o briefing completo da apresentação: contexto,
dados reais do projeto, roteiro slide a slide, trechos de código e instruções de
design. Ele foi escrito para ser enviado ao **Gemini**, que gera o PDF final.

## 🎤 Roteiro de apresentação (sugestão)

1. **Início** — indicadores, categorias e radar de estoque; abra **⚡ Regras de
   desconto** no canto para apresentar a regra.
2. **Inventário** — cadastre um item e repita o mesmo artigo/cor/tamanho para
   mostrar que o sistema **soma** em vez de duplicar; use também o modo grade.
3. **Vendas** — monte comandas com 2, 3 e 5 peças para mostrar 0%, 5% e 15%.
   Finalize e mostre a baixa no estoque e o recibo.
4. **Trocas** — selecione a venda, devolva uma unidade e faça uma troca por outro
   tamanho; mostre as duas linhas do estoque atualizadas.
5. **Relatórios** — filtre por categoria/tamanho, abra os esgotados e os detalhes
   das vendas. Baixe um CSV.
6. **Persistência** — clique em “Salvar agora”, recarregue o navegador (F5) e
   prove que os dados continuam nos arquivos.

---

## 📦 Entrega em `.zip`

```powershell
.\empacotar.ps1
```

Gera `Equipe12_Loja_PinkFashion.zip` **sem** a pasta `.venv` e sem `__pycache__`.
O zip já inclui os launchers `run.py`, `run.bat`, `run.ps1`, `run.sh` e
`run.command`, então quem receber só precisa ter o Python instalado e abrir o
arquivo correspondente ao seu sistema.

> O PDF da apresentação não é gerado pelo projeto. Use o briefing
> `APRESENTACAO.md` no Gemini e salve o PDF resultante na pasta da entrega.

---

## 🧠 Observações técnicas

- Desenvolvido e testado com **Python 3.12.10** + **Streamlit** (versões mínimas em
  `requirements.txt`, compatíveis com Python 3.11+).
- Interface com fontes Playfair Display + Inter, paleta pink e componentes nativos
  do Streamlit (`st.metric`, `st.container`, `st.popover`, `st.dataframe`) e tema
  pink em `.streamlit/config.toml`.
- Validações impedem: nome/cor vazios, preço ou quantidade ≤ 0, venda acima do
  estoque, devolução acima do vendido e troca sem disponibilidade do item novo.
- Valores monetários usam arredondamento `ROUND_HALF_UP` (centavos previsíveis).
- O `app.py` separa regras de negócio (pasta `core/`) da interface (pasta `telas/`),
  o que facilita explicar e testar cada parte na apresentação.

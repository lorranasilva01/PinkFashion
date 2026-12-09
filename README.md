# 🌸 Pink Fashion — Equipe 12

**Sistema de Loja de Roupas e Calçados (Vendas, Grade e Trocas)**  
Trabalho escolar desenvolvido em **Python + Streamlit**, com persistência em arquivos
`.csv` e regras de negócio testadas automaticamente.

---

## ✅ O que o sistema faz

| Módulo | Recursos |
|---|---|
| 🏠 **Início** | Visão geral (peças, vendas, receita), categorias, radar de estoque com alertas de esgotados e últimas vendas |
| 👕 **Inventário** | Cadastro por **grade** (P/M/G/GG e numeração 34–44), soma automática de item repetido, ajuste de quantidade/preço, filtros por nome, cor, categoria, tamanho e status |
| 🛒 **Terminal de vendas** | Comanda com vários itens, **desconto progressivo automático**, resumo (subtotal, desconto, total), baixa de estoque e recibo da última venda |
| 🔁 **Trocas e devoluções** | Seleção de venda anterior, item/quantidade a devolver, troca por outro item da grade com validação de estoque, diferença de valor e histórico |
| 📊 **Relatórios** | Estoque filtrado + gráfico, lista de **esgotados**, histórico de vendas com detalhes e histórico de trocas, com download em CSV |

### Regra de desconto (explícita na tela)

| Peças na venda | Desconto |
|---|---|
| 1 a 2 | sem desconto |
| **3 a 4** (“acima de 2”) | **5%** |
| **5 ou mais** (“acima de 4”) | **15%** |

O percentual é aplicado sobre o **subtotal bruto** da venda, somando **todas** as peças da comanda.
A regra completa fica sempre disponível na **bola flutuante ⚡** no canto inferior
direito da tela, em qualquer módulo do sistema.

### Navegação

O menu lateral mostra cada módulo com **ícone, nome e uma descrição curta** do que
ele faz; o módulo aberto fica destacado em pink. Na tela inicial há atalhos diretos
para o terminal de vendas e para o cadastro na grade.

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

## 🚀 Como rodar

**Forma mais simples (funciona mesmo com PowerShell bloqueado):**

- Dê **duplo clique em `run.bat`**, ou no terminal:

```powershell
.\run.bat
```

A aplicação abre em **http://localhost:8501**.

**Com PowerShell liberado:**

```powershell
.\run.ps1
```

> Se aparecer *“a execução de scripts foi desabilitada neste sistema”*, você tem
> três opções:
>
> 1. Usar `run.bat` (recomendado — não depende de política de script);
> 2. Rodar o `.ps1` apenas nesta chamada, sem mudar o sistema:
>    `powershell -ExecutionPolicy Bypass -File .\run.ps1`
> 3. Liberar scripts locais para o seu usuário (não precisa de administrador):
>    `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

Também funciona com a venv ativada:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

Ou chamando o Python da venv diretamente (sem ativar nada):

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Recriar o ambiente do zero

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## 🧪 Testes

As regras de negócio têm testes automatizados (desconto, baixa de estoque,
duplicidade na grade, devolução, troca e limites):

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Resultado esperado: **21 testes aprovados**.

---

## 🗂️ Estrutura do projeto

```
app.py                  # entrada: configuração, tema, navegação e roteamento
core/
  schema.py             # colunas dos CSVs, categorias e tamanhos
  utils.py              # moeda, datas, normalização, ids e ErroDeNegocio
  sales.py              # desconto progressivo, carrinho e finalização da venda
  inventory.py          # cadastro/soma de grade, ajustes e filtros
  exchanges.py          # devoluções e trocas com validação de estoque
  storage.py            # leitura/escrita dos CSVs e inicialização
  seed.py               # catálogo e vendas de exemplo
  ui.py                 # componentes e navegação da interface
telas/
  inicio.py             # dashboard
  inventario.py         # cadastro + consulta
  vendas.py             # terminal de vendas
  trocas.py             # trocas e devoluções
  relatorios.py         # relatórios e filtros
.streamlit/config.toml  # tema pink nativo do Streamlit
tests/test_regras_negocio.py
estoque.csv / vendas.csv / trocas.csv
requirements.txt
run.ps1 / run.bat
empacotar.ps1           # gera o .zip de entrega sem a .venv
```

---

## 🎤 Roteiro de apresentação (sugestão)

1. **Início** — indicadores, categorias e radar de estoque; abra a bola **⚡** no
   canto inferior direito para apresentar a regra de desconto.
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

## 📦 Entrega em .zip

Execute:

```powershell
.\empacotar.ps1
```

O arquivo `Equipe12_Loja_PinkFashion.zip` será gerado **sem** a pasta `.venv`,
sem `__pycache__` e sem arquivos de teste temporários. Conteúdo do zip:
 `app.py`, `core/`, `telas/`, `.streamlit/config.toml`, `tests/`,
os três `.csv`, `requirements.txt`, `README.md`, `APRESENTACAO.md`,
`APRESENTACAO.pdf`, `run.ps1`, `run.bat` e `empacotar.ps1`.

> Quem for abrir em outro computador precisa apenas de Python 3.12 instalado:
> `py -3.12 -m venv .venv` + `pip install -r requirements.txt` + `streamlit run app.py`.

## 🐙 Entrega via GitHub

```powershell
git init
git add .
git commit -m "Equipe 12 - Sistema de loja de roupas e calcados"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/pink-fashion-equipe12.git
git push -u origin main
```

O `.gitignore` já exclui `.venv/`, caches e arquivos locais de segredo. Os CSVs
ficam versionados de propósito, para a demonstração abrir com dados prontos.

---

## 🧠 Observações técnicas

- Python **3.12.10** + Streamlit **1.68.0** (versões fixadas em `requirements.txt`).
- Interface com fontes Playfair Display + Inter, paleta pink e componentes próprios
  usando componentes nativos do Streamlit (`st.metric`, `st.container`, `st.popover`, `st.dataframe`) e tema pink em `.streamlit/config.toml`.
- Validações impedem: nome/cor vazios, preço ou quantidade ≤ 0, venda acima do
  estoque, devolução acima do vendido e troca sem disponibilidade do item novo.
- Valores monetários usam arredondamento `ROUND_HALF_UP` (centavos previsíveis).
- O `app.py` separa regras de negócio (pasta `core/`) da interface (pasta `telas/`),
  o que facilita explicar e testar cada parte na apresentação.
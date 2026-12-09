# 🌸 Pink Fashion — Equipe 12

## Sistema de Loja de Roupas e Calçados (Vendas, Grade e Trocas)

**Documento de apoio para a apresentação do trabalho.**

Este arquivo reúne o tema, a arquitetura, as regras de negócio, o roteiro de
demonstração e as perguntas prováveis da banca — tudo o que é necessário para
explicar o projeto.

---

## 1. Tema e objetivo

O projeto é um **sistema de loja de roupas e calçados** com quatro operações
principais:

1. **Inventário com grade** — cadastrar o mesmo artigo em vários tamanhos ou
   numerações.
2. **Vendas** — montar uma comanda com vários itens e aplicar desconto
   progressivo.
3. **Trocas e devoluções** — devolver peças ao estoque e trocar por outro item
   com validação.
4. **Relatórios** — consultar estoque, esgotados, vendas e movimentos.

A ideia central é que **estoque, venda e troca conversam entre si**: toda venda
baixa estoque, toda devolução devolve e toda troca movimenta os dois lados.

---

## 2. Tecnologias e ambiente

| Item | Escolha |
|---|---|
| Linguagem | Python 3.12.10 (compatível com 3.11+) |
| Interface | Streamlit 1.68 |
| Dados | pandas 2.2.3 |
| Gráficos | Plotly |
| Testes | pytest |
| Persistência | arquivos `.csv` |
| Ambiente | `.venv` + `requirements.txt` |

**Por que o pandas está fixado em 2.2.3?**
A versão mais nova era bloqueada pelo Controle de Aplicativo do Windows ao
importar a DLL. Fixar a 2.2.3 deixou o projeto estável em qualquer máquina com o
`requirements.txt`.

**Por que existe o `run.bat`?**
O PowerShell desta máquina bloqueia scripts `.ps1` por política de execução. O
`.bat` funciona sem depender dessa configuração. Também é possível rodar com
`powershell -ExecutionPolicy Bypass -File .\run.ps1`.

---

## 3. Arquitetura do projeto

O código foi separado em **regras de negócio** e **interface**:

```
app.py                  → configuração, navegação e roteamento (componentes nativos)
core/
  schema.py             → colunas dos CSVs, categorias, tamanhos
  utils.py              → moeda, datas, normalização, IDs, ErroDeNegocio
  sales.py              → desconto, carrinho, baixa de estoque
  inventory.py          → grade, soma de itens, ajustes, filtros
  exchanges.py          → devoluções, trocas e validação
  storage.py            → leitura/escrita dos CSVs
  seed.py               → catálogo e dados de exemplo
  ui.py                 → componentes visuais e navegação
telas/
  inicio.py             → dashboard
  inventario.py         → cadastro e consulta
  vendas.py             → terminal de vendas
  trocas.py             → trocas e devoluções
  relatorios.py         → relatórios e filtros
tests/test_regras_negocio.py → 21 testes automatizados
.streamlit/config.toml  → tema nativo do Streamlit
estoque.csv · vendas.csv · trocas.csv
```

**Por que separar?**
Porque as regras podem ser testadas sem abrir a tela, e a interface fica só
responsável por exibir dados e capturar cliques. Isso também facilita explicar
cada parte na apresentação.

---

## 4. Modelo de dados

### `estoque.csv`

Uma linha por **artigo + cor + tamanho**:

| Coluna | Significado |
|---|---|
| `id` | código da linha da grade (E0001, E0002…) |
| `artigo` | nome da peça |
| `categoria` | Roupas, Calçados ou Acessórios |
| `tamanho` | P, M, G, GG ou 34–44 |
| `cor` | cor do item |
| `valor_unitario` | preço |
| `quantidade` | unidades disponíveis |
| `atualizado_em` | data/hora da última alteração |

A combinação **artigo + cor + tamanho** é a chave da grade. Se o mesmo item for
cadastrado duas vezes, o sistema **soma a quantidade** em vez de criar uma linha
duplicada.

### `vendas.csv`

Uma linha por venda. Os itens ficam em **JSON** dentro da coluna `itens`, porque
um CSV é plano e a venda tem vários produtos.

Campos principais: `id_venda`, `data_hora`, `total_pecas`, `subtotal_bruto`,
`percentual_desconto`, `valor_desconto`, `total_final`.

### `trocas.csv`

Uma linha por movimento, com `itens_devolvidos` e `itens_novos` também em JSON,
além de `tipo` e `diferenca_valor`.

Os CSVs são gravados em **UTF-8 com BOM** (`utf-8-sig`) para abrir corretamente
no Excel.

---

## 5. O que cada tela faz

### 🏠 Início

- Mostra **peças em estoque, itens na grade, vendas e receita líquida**.
- Exibe **cartões por categoria** (quantidade de linhas e peças).
- Tem o **Radar do estoque**, com esgotados e estoque baixo.
- Lista as **últimas vendas**.
- Atalhos para o terminal de vendas e para o cadastro na grade.

### 👕 Inventário

- Cadastro por **tamanho único** ou **grade completa** (todos os tamanhos de uma
  vez).
- Se o item já existe, **soma a quantidade** e mantém o preço anterior.
- Consulta com filtros por **nome, cor, categoria, tamanho, esgotados e estoque
  baixo**.
- Permite **ajustar quantidade e preço** de uma linha existente.
- Exporta a consulta em CSV.

### 🛒 Terminal de Vendas

- Monta uma **comanda com múltiplos itens**.
- Mostra o disponível já descontando o que está no carrinho.
- Calcula **subtotal, percentual de desconto, valor do desconto e total**.
- Só finaliza se houver estoque.
- Ao finalizar: **baixa o estoque**, grava a venda e mostra o **recibo da última
  venda**.

### 🔁 Trocas e Devoluções

- Escolhe uma venda anterior.
- Mostra, por item: **vendido, já devolvido e disponível para devolução**.
- **Devolução** devolve a peça ao estoque.
- **Troca** devolve a peça antiga e baixa a nova, validando o estoque.
- Calcula a **diferença de valor** (cliente paga ou loja credita).
- Registra o movimento no histórico.

### 📊 Relatórios

- Aba de **estoque** com filtros e gráfico por categoria.
- Aba de **esgotados**.
- Aba de **vendas** com período, receita, descontos, ticket médio e detalhes.
- Aba de **trocas** com histórico e saldo de diferenças.
- Download em CSV em todas as abas.

---

## 6. Regra de desconto (o ponto principal da venda)

| Peças na comanda | Desconto |
|---|---|
| 1 a 2 | sem desconto |
| **3 a 4** | **5%** |
| **5 ou mais** | **15%** |

O cálculo segue três passos:

1. Soma as quantidades de **todos os itens** da comanda.
2. Escolhe o percentual pela faixa.
3. Aplica sobre o **subtotal bruto** e arredonda com `ROUND_HALF_UP`.

Exemplos para falar na apresentação:

- **3 peças de R$ 99,90** → subtotal R$ 299,70 → desconto 5% = R$ 14,99 → total
  **R$ 284,71**.
- **2 peças de R$ 100 + 3 peças de R$ 120** → subtotal R$ 560,00 → desconto 15%
  = R$ 84,00 → total **R$ 476,00**.

A regra completa também fica na **bola flutuante ⚡** no canto inferior direito,
disponível em todas as telas.

### Navegação

O menu lateral mostra cada módulo com **ícone, nome e uma descrição curta** do
que ele faz; o módulo aberto fica destacado em pink. Na tela inicial há atalhos
diretos para o terminal de vendas e para o cadastro na grade.

---

## 7. Baixa, retorno e validação de estoque

### Venda

1. O sistema valida cada item do carrinho contra o estoque atual.
2. Se algum item não tem quantidade suficiente, **nada é alterado** e aparece uma
   mensagem.
3. Se tudo estiver certo, subtrai as quantidades e grava a venda.

### Devolução

1. Verifica se a quantidade devolvida não passa do que foi vendido.
2. Desconta o que já foi devolvido em movimentos anteriores.
3. Devolve as unidades ao estoque.

### Troca

1. Faz a validação da devolução.
2. Valida se o **item novo** existe e tem estoque.
3. Soma no item devolvido e subtrai no item novo.
4. Calcula a diferença: `(preço novo − preço antigo) × quantidade`.

### Validações implementadas

- Nome ou cor vazios.
- Preço ou quantidade menores ou iguais a zero.
- Venda acima do estoque.
- Devolução acima do vendido.
- Troca sem estoque do item novo.
- Troca pelo mesmo item.

Todas as mensagens são amigáveis (`st.success`, `st.warning`, `st.error`,
`st.info`) e o app **não quebra** quando algo é inválido.

---

## 8. Persistência

O sistema trabalha em duas camadas:

1. **`st.session_state`** — mantém os dados na memória enquanto o usuário navega.
2. **CSVs** — gravam tudo em disco.

Sempre que uma operação altera dados, a função `atualizar_dados` faz:

- atualização do `session_state`;
- gravação automática dos três CSVs.

Na barra lateral existem três ferramentas:

- **💾 Salvar agora** — grava o estado atual.
- **🔄 Recarregar dos CSVs** — lê os arquivos novamente.
- **♻️ Restaurar dados de exemplo** — volta ao catálogo inicial.

Os dados de exemplo já vêm prontos:

- **94 linhas na grade**
- **414 peças**
- **R$ 54.388,60** de valor potencial
- **9 esgotados** e **34 com estoque baixo**
- **3 vendas** (2, 3 e 5 peças, mostrando 0%, 5% e 15%)
- **1 devolução** de exemplo

---

## 9. Interface e experiência

- Paleta **pink** (`#E75480`) configurada no tema nativo do Streamlit (`.streamlit/config.toml`).
- Hero com a frase “Seu estilo. Suas regras. Seu pink.” e o marquee
  “SEM GÊNERO · COM ATITUDE”.
- Cartões espaçados para métricas, categorias e totais.
- Menu lateral com **ícone, nome e descrição curta** de cada módulo; o módulo
  ativo fica destacado em pink.
- **Botão popover ⚡ Regras de desconto** (nativo do Streamlit), disponível em todas as telas.
- Layout com componentes nativos (`st.metric`, `st.container`, `st.popover`, `st.dataframe`) e feedbacks visuais em todas as ações.

---

## 10. Testes e validação

Foram feitos três níveis de verificação:

1. **21 testes automatizados** com `pytest`, cobrindo:
    - faixas de desconto e cálculo do total;
    - cadastro e soma na grade sem duplicar;
    - baixa de estoque na venda;
    - bloqueio de venda sem estoque;
    - devolução e troca;
    - bloqueio de devolução acima do vendido;
    - troca sem disponibilidade.

2. **Renderização das 5 telas** com `AppTest` do Streamlit, sem exceções.

3. **Teste no navegador real**:
    - navegação entre páginas;
    - bola flutuante fixa no canto;
    - abertura do painel de regras;
    - fluxo de venda de 5 peças → 15% → estoque baixado → CSV gravado;
    - fluxo de troca movimentando os dois itens.

Resultado final: **21 testes aprovados** e servidor respondendo `health: ok`.

---

## 11. Roteiro sugerido para a demonstração

### Passo 1 — Início

Abra o sistema e mostre:

- os indicadores;
- o radar de estoque;
- o botão ⚡ Regras de desconto.

### Passo 2 — Inventário

1. Cadastre um item novo com tamanho e quantidade.
2. Cadastre **o mesmo artigo, cor e tamanho** de novo.
3. Mostre que a quantidade **somou** e não criou linha duplicada.
4. Use o modo **grade completa** para cadastrar vários tamanhos.
5. Mostre os filtros e o ajuste de preço/quantidade.

### Passo 3 — Vendas

1. Adicione **2 peças** → mostre “sem desconto”.
2. Adicione mais **1 peça** → mostre 5%.
3. Adicione mais **2 peças** → mostre 15%.
4. Finalize a venda.
5. Volte ao inventário e mostre o estoque reduzido.
6. Abra o recibo da última venda.

### Passo 4 — Trocas

1. Escolha uma venda anterior.
2. Mostre quanto já foi devolvido e quanto ainda pode voltar.
3. Faça uma **devolução** e mostre o estoque aumentando.
4. Faça uma **troca** por outro tamanho e mostre as duas linhas alteradas.
5. Mostre a diferença de valor e o histórico.

### Passo 5 — Relatórios

1. Filtre o estoque por categoria/tamanho.
2. Abra a aba de **esgotados**.
3. Abra as vendas com detalhes e o gráfico.
4. Baixe um CSV.

### Passo 6 — Persistência

1. Atualize a página (`F5`).
2. Mostre que os dados continuam.
3. Use **Salvar agora** e **Recarregar dos CSVs**.
4. (Opcional) Abra o `estoque.csv` para mostrar os dados gravados.

---

## 12. Perguntas prováveis da banca

**1. Como o sistema evita item duplicado no estoque?**
A chave é artigo + cor + tamanho. Se já existe, a função `adicionar_ou_somar`
soma a quantidade e mantém o preço.

**2. Quando o estoque é alterado?**
Somente ao finalizar a venda ou ao processar uma devolução/troca. Antes disso,
tudo é validado.

**3. E se o estoque acabar no meio da venda?**
A venda é bloqueada com mensagem e nenhum dado é alterado.

**4. Como funciona o desconto?**
Soma todas as peças da comanda: 3–4 peças = 5%, 5+ = 15%. O desconto incide sobre
o subtotal bruto.

**5. Por que os itens da venda ficam em JSON?**
Porque uma venda tem vários produtos e o CSV é uma tabela plana. O JSON guarda a
lista completa em uma célula.

**6. Por que separar `core` de `telas`?**
Para testar as regras sem depender da interface e manter o código organizado.

**7. O que acontece se o CSV estiver corrompido?**
O `app.py` captura o erro e restaura os dados de exemplo automaticamente.

**8. Como os dados são salvos?**
O `session_state` mantém a sessão e os três CSVs gravam em disco a cada
alteração.

**9. Quais são as limitações?**
Não há login, banco de dados nem controle de acesso. Para uma versão maior, o
próximo passo seria usar SQLite/PostgreSQL e autenticação.

**10. O que foi mais difícil?**
Duas coisas: compatibilidade do pandas no Windows (resolvida com a versão 2.2.3) e
a padronização da interface sem CSS/HTML próprio — a solução foi usar apenas
componentes nativos do Streamlit (`st.metric`, `st.container(border=True)`,
`st.popover`, `st.columns`, `st.dataframe`), o que deixou o código mais simples e
portável.

---

## 13. Como rodar e entregar

O projeto tem um inicializador universal (`run.py`) que cria a `.venv`, instala as
dependências e abre o app em qualquer sistema:

```bash
python run.py          # Windows, macOS e Linux
```

Atalhos por sistema:

```powershell
.\run.bat              # Windows (duplo clique)
.\run.ps1              # Windows (PowerShell)
```

```bash
./run.sh               # macOS / Linux
```

Abre em **http://localhost:8501** (o launcher escolhe outra porta se estiver ocupada).

Testes (instala as dependências de teste automaticamente):

```bash
python run.py --test
```

Entrega em zip:

```powershell
.\empacotar.ps1
```

Gera `Equipe12_Loja_PinkFashion.zip` **sem** `.venv` e sem caches, já com os
launchers para Windows, macOS e Linux.

Para GitHub:

```powershell
git init
git add .
git commit -m "Equipe 12 - Sistema de loja de roupas e calcados"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/pink-fashion-equipe12.git
git push -u origin main
```

---

## 14. Resumo em uma frase

> O sistema integra **estoque em grade, vendas com desconto progressivo, trocas
> validadas e relatórios**, com persistência em CSV, interface em Streamlit e
> regras de negócio testadas automaticamente.
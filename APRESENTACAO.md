# 🌸 Pink Fashion — Briefing da Apresentação

**Equipe 12 · Sistema de Loja de Roupas e Calçados · Python + Streamlit**

> **Como usar este arquivo**
>
> 1. Abra o **Gemini**.
> 2. Anexe ou cole este arquivo inteiro.
> 3. Envie o prompt da seção 1.
> 4. Confira o checklist da seção 7 antes de exportar o PDF.

---

## 1. Prompt para o Gemini

Você é um designer editorial especializado em apresentações acadêmicas e
materiais de moda. Crie uma **apresentação em PDF** para a banca avaliar o
projeto **Pink Fashion — Equipe 12**, um sistema de loja de roupas e calçados
desenvolvido em Python + Streamlit.

**Formato e entrega**

- PDF em **16:9 (paisagem)**, 1920 × 1080 px ou 13,333 × 7,5 pol.
- **14 slides**, com texto selecionável, alta resolução e sem cortes.
- Se não for possível gerar o PDF diretamente, entregue um **HTML/CSS pronto
  para imprimir em PDF** ou o conteúdo slide a slide com instruções de exportação.
- Use **português do Brasil**, tom claro, confiante e profissional.
- Cada slide deve ter título, conteúdo enxuto, um elemento visual e **notas do
  apresentador** (podem ficar em página separada no final).

**Regras de conteúdo**

- Siga exatamente a estrutura da seção 4.
- Use os dados, exemplos e trechos de código das seções 5 e 6. **Não invente
  números, nomes de integrantes, telas ou resultados.**
- Se faltar uma imagem, crie um **placeholder elegante** com borda tracejada e o
  rótulo “print do sistema” — não desenhe uma interface falsa.
- Máximo de **6 tópicos por slide** e cerca de **45 palavras** por bloco.
- Não repita a mesma informação em slides diferentes.
- Explique a regra de desconto com clareza: ela é o coração do projeto.

**Direção de arte**

- Estética **editorial de moda**, limpa e sofisticada; nada de visual genérico
  de IA, gradientes exagerados, 3D ou excesso de emojis.
- Paleta pink da marca, tipografia elegante, bastante respiro e hierarquia clara.
- Use cartões arredondados, linhas finas, ícones simples e sombras suaves.
- Consistência total: mesmo grid, mesmas margens, mesmo estilo de título e
  rodapé em todos os slides.
- Contraste alto e texto legível mesmo impresso em preto e branco.

---

## 2. Contexto do projeto

O **Pink Fashion** é um sistema escolar que simula a operação de uma loja de
roupas e calçados. Ele resolve um problema comum do varejo de moda: controlar o
mesmo artigo em **vários tamanhos e cores**, vender com **desconto progressivo**,
registrar **trocas e devoluções** e acompanhar tudo em **relatórios**.

A ideia central é que **estoque, venda e troca conversam entre si**:

- toda venda dá baixa no estoque;
- toda devolução devolve unidades ao estoque;
- toda troca movimenta os dois lados e calcula a diferença de valor.

O sistema tem **5 áreas**:

| Área | O que faz |
|---|---|
| 🏠 **Início** | Painel com peças, vendas, receita, categorias, radar de estoque e últimas vendas |
| 👕 **Inventário** | Cadastro em grade (P/M/G/GG e 34–44), soma automática de itens repetidos, filtros e ajustes |
| 🛒 **Vendas** | Comanda com vários itens, desconto progressivo, baixa de estoque e recibo |
| 🔁 **Trocas** | Devolução e troca por outro item da grade, com validação e diferença de valor |
| 📊 **Relatórios** | Estoque filtrado, gráfico, esgotados, histórico de vendas e trocas, download em CSV |

**Tecnologias:** Python 3.12 (compatível com 3.11+), Streamlit, pandas, Plotly,
persistência em CSV e testes com pytest.

---

## 3. Direção visual

### Paleta

| Uso | Cor | Hex |
|---|---|---|
| Rosa principal | Pink Fashion | `#D81B60` |
| Rosa escuro | títulos e destaques | `#AD1457` |
| Rosa claro | fundos e cartões | `#F8BBD0` |
| Fundo geral | off-white rosado | `#FFF7FA` |
| Texto principal | quase preto quente | `#2B1B22` |
| Texto secundário | cinza rosado | `#6D5560` |
| Sucesso | verde | `#2E7D32` |
| Alerta | âmbar | `#F9A825` |
| Neutro | branco | `#FFFFFF` |

### Tipografia

- **Títulos:** Playfair Display (fallback: Georgia, serif).
- **Corpo:** Inter (fallback: Arial, sans-serif).
- **Código:** JetBrains Mono ou Consolas.
- Título: 36–44 pt · Subtítulo: 20–24 pt · Corpo: 16–20 pt ·
  Legendas: 12–14 pt · Código: 13–15 pt.

### Grid e acabamento

- Margens de 56–72 px; grid de 12 colunas; alinhamento à esquerda.
- Rótulo pequeno no topo (ex.: “01 · CONTEXTO”) e rodapé com
  “Pink Fashion · Equipe 12” + número do slide.
- Um cartão pode ocupar 1/2, 1/3 ou 2/3 da largura; evite blocos gigantes de texto.
- Gráficos chapados, sem 3D, com rótulos e legenda. Sempre cite a fonte:
  “CSVs de demonstração do projeto”.
- Ícones lineares, de traço fino. Não use clipart.

---

## 4. Roteiro slide a slide

### Slide 1 — Capa

- **Rótulo:** APRESENTAÇÃO · EQUIPE 12
- **Título:** Pink Fashion
- **Subtítulo:** Sistema de loja de roupas e calçados
- **Linha de apoio:** Vendas · Grade · Trocas · Relatórios
- **Rodapé:** Python + Streamlit · 2026
- **Visual:** composição editorial com rosa, tipografia grande e um elemento
  abstrato de arara/cabide. Evite foto de pessoa se não houver imagem autorizada.
- **Falas:** “Nosso projeto é um sistema completo para uma loja de moda, com
  estoque em grade, vendas com desconto, trocas e relatórios.”

### Slide 2 — O problema e a proposta

- **Rótulo:** 01 · CONTEXTO
- **Título:** Muito além de uma planilha
- **Conteúdo:**
  - Controlar o mesmo artigo em vários tamanhos e cores é fácil de errar.
  - Desconto por quantidade precisa ser automático e transparente.
  - Troca e devolução mexem no estoque e no dinheiro.
  - **Proposta:** um sistema único que integra estoque, venda e troca.
- **Visual:** três cartões de “dor” à esquerda e uma seta para o cartão
  “Pink Fashion” à direita.
- **Falas:** “A loja de moda tem uma particularidade: o estoque é uma grade.
  Nosso sistema nasce para resolver isso de ponta a ponta.”

### Slide 3 — Visão geral do sistema

- **Rótulo:** 02 · SOLUÇÃO
- **Título:** Cinco áreas, um fluxo só
- **Conteúdo:** cinco cartões com ícone, nome e uma frase:
  - Início — visão geral e alertas.
  - Inventário — cadastro em grade.
  - Vendas — comanda e desconto.
  - Trocas — devolução e troca.
  - Relatórios — histórico e exportação.
- **Visual:** cartões em grade, com o fluxo
  **Inventário → Vendas → Trocas → Relatórios** indicado por uma linha fina.
- **Falas:** “Cada área tem uma responsabilidade, mas todas compartilham os
  mesmos arquivos de dados.”

### Slide 4 — Arquitetura

- **Rótulo:** 03 · ARQUITETURA
- **Título:** Interface separada da regra de negócio
- **Conteúdo:**
  - `app.py` — configuração, tema, navegação e roteamento.
  - `telas/` — interface de cada módulo.
  - `core/` — regras de venda, estoque, trocas, persistência e utilidades.
  - `*.csv` — estoque, vendas e trocas.
- **Visual:** diagrama em camadas:
  `app.py` → `telas/` → `core/` → `CSV`.
  Destaque para `core/sales.py`, onde fica o desconto.
- **Falas:** “Essa separação permite testar as regras sem abrir a interface e
  deixa o código mais fácil de explicar.”

### Slide 5 — Modelo de dados

- **Rótulo:** 04 · DADOS
- **Título:** Uma grade, três arquivos
- **Conteúdo:**
  - `estoque.csv` — uma linha por **artigo + cor + tamanho**.
  - `vendas.csv` — uma venda por linha; itens em JSON; desconto e total.
  - `trocas.csv` — devoluções e trocas com itens, valores e diferença.
  - Os arquivos são criados automaticamente com dados de exemplo.
- **Visual:** três cartões de arquivo com as principais colunas e um mini
  diagrama de relacionamento (estoque 1:N vendas/trocas).
- **Falas:** “O CSV foi escolhido por ser simples, versionável e suficiente para
  o escopo escolar. A grade é representada por uma linha por variação.”

### Slide 6 — Inventário em grade

- **Rótulo:** 05 · INVENTÁRIO
- **Título:** O mesmo artigo, todos os tamanhos
- **Conteúdo:**
  - Cadastro individual ou em grade (P, M, G, GG / 34 a 44).
  - Item repetido **soma quantidade** em vez de duplicar a linha.
  - Ajuste de preço e quantidade; filtros por nome, cor, categoria e status.
  - Validações: nome/cor vazios, preço ou quantidade ≤ 0.
- **Visual:** placeholder de print da tela de inventário + destaque para a
  mensagem “item somado à grade”.
- **Falas:** “Aqui está a principal diferença para um CRUD comum: o sistema
  entende a grade e soma a variação correta.”

### Slide 7 — Vendas e desconto progressivo

- **Rótulo:** 06 · REGRA PRINCIPAL
- **Título:** Quanto mais peças, maior o desconto
- **Conteúdo:**
  - Desconto calculado pela **soma de todas as peças** da comanda.
  - **1 a 2 peças:** sem desconto.
  - **3 a 4 peças:** 5%.
  - **5 peças ou mais:** 15%.
  - O percentual incide sobre o **subtotal bruto** da venda.
- **Visual:** tabela de faixas + exemplo:
  `2 × R$ 100 + 3 × R$ 50 = 5 peças · subtotal R$ 350 · desconto R$ 52,50 · total R$ 297,50`.
- **Falas:** “O desconto não é por produto, é pela comanda inteira. Isso evita
  ambiguidade e é exatamente o que o trabalho pede.”

### Slide 8 — Como o desconto funciona no código

- **Rótulo:** 07 · CÓDIGO
- **Título:** A regra em uma função
- **Conteúdo:** destaque para `core/sales.py`:
  - `percentual_desconto(total_pecas)` escolhe 0%, 5% ou 15%.
  - `calcular_resumo(itens)` soma peças, calcula subtotal, desconto e total.
  - `arredondar()` usa `ROUND_HALF_UP` para centavos previsíveis.
- **Visual:** dois blocos de código lado a lado (seção 6), com as linhas
  principais destacadas em rosa.
- **Falas:** “A regra fica em um único lugar. A interface só exibe o resultado,
  o que reduz duplicação e facilita os testes.”

### Slide 9 — Baixa de estoque e validação

- **Rótulo:** 08 · CONFIABILIDADE
- **Título:** Se faltar estoque, nada muda
- **Conteúdo:**
  - Antes de finalizar, o carrinho é validado item por item.
  - Estoque insuficiente gera mensagem e **nenhuma alteração** é gravada.
  - Se tudo estiver certo: baixa no estoque + registro em `vendas.csv`.
  - O recibo mostra itens, subtotal, desconto e total.
- **Visual:** fluxo em 4 etapas:
  **Validar → Baixar estoque → Calcular resumo → Gravar venda**.
  Marcar em verde o caminho de sucesso e em âmbar o de erro.
- **Falas:** “A operação é atômica do ponto de vista do usuário: ou a venda
  inteira acontece, ou nada é alterado.”

### Slide 10 — Trocas e devoluções

- **Rótulo:** 09 · PÓS-VENDA
- **Título:** Devolver e trocar sem perder o controle
- **Conteúdo:**
  - Seleção de uma venda anterior e do item a devolver.
  - Validação: não devolver mais do que foi vendido, descontando devoluções
    anteriores.
  - Devolução devolve unidades ao estoque.
  - Troca valida o item novo e calcula
    `(preço novo − preço antigo) × quantidade`.
- **Visual:** diagrama de duas setas: venda → devolução → estoque; e
  venda → troca → estoque (item antigo sobe, item novo desce).
- **Falas:** “A troca é o fluxo mais delicado, porque mexe em dois itens e no
  valor. Por isso ela é validada em etapas.”

### Slide 11 — Relatórios e dashboard

- **Rótulo:** 10 · GESTÃO
- **Título:** Decisão a partir dos dados
- **Conteúdo:**
  - Painel com peças, vendas, receita e categorias.
  - Radar de estoque: esgotados e itens com poucas unidades.
  - Relatórios filtráveis de estoque, vendas e trocas.
  - Download em CSV para análise externa.
- **Visual:** gráfico de barras com categorias e um cartão de “9 esgotados”
  + “35 com estoque baixo”. Fonte: CSVs de demonstração.
- **Falas:** “O relatório não é só visual: ele ajuda a repor o estoque e a
  identificar o que está parado.”

### Slide 12 — Testes e qualidade

- **Rótulo:** 11 · QUALIDADE
- **Título:** 21 testes protegendo as regras
- **Conteúdo:**
  - Testes de desconto, baixa de estoque, duplicidade na grade, devolução,
    troca e limites.
  - `pytest` roda localmente com `python run.py --test`.
  - GitHub Actions testa **Windows, macOS e Linux** a cada push.
  - Versões testadas: Python 3.11 e 3.12.
- **Visual:** checklist com 21 itens ou um grande “21/21” em rosa, cercado por
  três selos de sistema operacional.
- **Falas:** “Os testes cobrem justamente as regras que a banca costuma
  questionar: desconto, estoque e troca.”

### Slide 13 — Roda em qualquer computador

- **Rótulo:** 12 · EXECUÇÃO
- **Título:** Um comando, três sistemas
- **Conteúdo:**
  - `run.py` cria a `.venv`, instala dependências e abre o navegador.
  - Atalhos: `run.bat` (Windows), `run.command` (macOS) e `run.sh` (Linux).
  - Porta livre escolhida automaticamente; nada de configurar ambiente à mão.
  - Requisito único: Python 3.11+ (recomendado 3.12).
- **Visual:** três colunas (Windows/macOS/Linux) convergindo para um único
  comando `python run.py`.
- **Falas:** “A ideia é que qualquer pessoa consiga rodar sem saber o que é
  ambiente virtual. O launcher faz esse trabalho.”

### Slide 14 — Conclusão

- **Rótulo:** 13 · FECHAMENTO
- **Título:** O que o Pink Fashion entrega
- **Conteúdo:**
  - Estoque em grade, vendas com desconto progressivo, trocas validadas e
    relatórios — integrados.
  - Regras de negócio separadas da interface e cobertas por testes.
  - Persistência simples em CSV e execução multiplataforma.
  - Próximos passos possíveis: banco de dados, login de usuários e deploy web.
- **Visual:** três palavras grandes em rosa: **Integração · Confiabilidade ·
  Facilidade**, com uma linha fina conectando ao nome do projeto.
- **Falas:** “O projeto cresceu além de um CRUD: ele modela o fluxo real de uma
  loja de moda e foi pensado para ser fácil de rodar e de explicar.”

---

## 5. Dados e exemplos para os gráficos

> Todos os números abaixo vêm dos CSVs de demonstração do projeto. Use o rótulo
> “dados de demonstração” nos gráficos.

### Visão geral

| Indicador | Valor |
|---|---|
| Linhas de estoque (variações) | **95** |
| Peças em estoque | **415** |
| Valor potencial do estoque | **R$ 54.468,50** |
| Itens esgotados | **9** |
| Itens com estoque baixo (1–3) | **35** |
| Vendas registradas | **3** |
| Trocas registradas | **1** |

### Vendas de exemplo

| Venda | Peças | Desconto | Total final |
|---|---:|---:|---:|
| V0001 | 2 | 0% | R$ 109,80 |
| V0002 | 3 | 5% | R$ 398,71 |
| V0003 | 5 | 15% | R$ 339,57 |

### Exemplo de cálculo do desconto

```text
2 peças × R$ 100,00 = R$ 200,00
3 peças × R$ 50,00  = R$ 150,00
--------------------------------
5 peças             = R$ 350,00 (subtotal bruto)
Desconto (15%)      = R$ 52,50
Total a pagar       = R$ 297,50
```

### Regra de desconto

| Peças na venda | Desconto |
|---|---:|
| 0 a 2 | 0% |
| 3 a 4 | 5% |
| 5 ou mais | 15% |

---

## 6. Trechos de código para o slide 8

Use exatamente estes trechos, com fonte monoespaçada e destaque em rosa nas
linhas principais.

### `core/sales.py` — faixas de desconto

```python
LIMIAR_DESCONTO_5 = 3   # 3 peças já entram nos 5%
LIMIAR_DESCONTO_15 = 5  # 5 peças já entram nos 15%


def percentual_desconto(total_pecas: int) -> float:
    if total_pecas >= LIMIAR_DESCONTO_15:
        return 0.15
    if total_pecas >= LIMIAR_DESCONTO_5:
        return 0.05
    return 0.0
```

### `core/sales.py` — cálculo do resumo

```python
def calcular_resumo(itens: list[dict]) -> dict:
    total_pecas = sum(int(item["quantidade"]) for item in itens)
    subtotal = arredondar(
        sum(float(item["valor_unitario"]) * int(item["quantidade"]) for item in itens)
    )
    percentual = percentual_desconto(total_pecas)
    desconto = arredondar(subtotal * percentual)
    total_final = arredondar(subtotal - desconto)
    return {
        "total_pecas": total_pecas,
        "subtotal_bruto": subtotal,
        "percentual_desconto": percentual,
        "valor_desconto": desconto,
        "total_final": total_final,
    }
```

### `tests/test_regras_negocio.py` — teste do exemplo

```python
def test_calcular_resumo_aplica_15_por_cento() -> None:
    itens = [
        {"valor_unitario": 100.0, "quantidade": 2},
        {"valor_unitario": 50.0, "quantidade": 3},
    ]
    resumo = calcular_resumo(itens)
    assert resumo["total_pecas"] == 5
    assert resumo["subtotal_bruto"] == 350.0
    assert resumo["percentual_desconto"] == 0.15
    assert resumo["valor_desconto"] == 52.5
    assert resumo["total_final"] == 297.5
```

> Se o slide ficar pesado, mostre apenas a primeira função e um recorte do
> teste. O importante é a banca enxergar a regra e a validação.

---

## 7. Checklist antes de exportar

- [ ] O PDF tem 14 slides em 16:9 e nenhum texto cortado.
- [ ] A capa e o encerramento usam a mesma identidade visual.
- [ ] A regra de desconto aparece de forma inequívoca (tabela + exemplo).
- [ ] Os números batem com a seção 5.
- [ ] Os trechos de código estão legíveis (fonte ≥ 13 pt).
- [ ] Não há nomes de integrantes inventados.
- [ ] Não há imagens de pessoas sem autorização.
- [ ] Todos os gráficos têm título, rótulo e fonte.
- [ ] O rodapé e a numeração aparecem em todos os slides.
- [ ] O arquivo final foi exportado em PDF e testado em tela cheia.

---

## 8. Resumo em uma frase

> O Pink Fashion integra **estoque em grade, vendas com desconto progressivo,
> trocas validadas e relatórios**, com persistência em CSV, interface em
> Streamlit e regras de negócio testadas automaticamente.

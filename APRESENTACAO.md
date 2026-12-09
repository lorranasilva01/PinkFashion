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
  - `LIMIAR_DESCONTO_5 = 3` e `LIMIAR_DESCONTO_15 = 5` definem as faixas.
  - `percentual_desconto(total_pecas)` escolhe 0%, 5% ou 15%.
  - `calcular_resumo(itens)` soma peças, subtotal, desconto e total.
  - `arredondar()` usa `ROUND_HALF_UP` para centavos previsíveis.
  - `finalizar_venda()` grava o resumo em `vendas.csv`.
- **Visual:** três cartões de código: **6.1** (faixas), **6.4** (cálculo do
  resumo) e um recorte de **6.6** (gravação da venda). Se não couber, use 6.1 +
  6.4 no slide e deixe 6.6 nas notas.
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

## 6. Código do desconto — do carrinho ao CSV

Esta seção reúne o caminho completo do desconto, com o código real do projeto.
No **slide 8**, use os trechos **6.1**, **6.4** e, se couber, um recorte de
**6.6**. Os demais servem como apoio para perguntas da banca e para as notas do
apresentador.

**Fluxo resumido:**

1. O carrinho guarda apenas `id_item` + `quantidade`.
2. `montar_itens_carrinho` busca no estoque o preço e os dados atuais.
3. `calcular_resumo` soma as peças, aplica o percentual e fecha o total.
4. `finalizar_venda` valida, dá baixa no estoque e grava em `vendas.csv`.

### 6.1 `core/sales.py` — faixas de desconto

```python
LIMIAR_DESCONTO_5 = 3   # 3 peças já entram nos 5%
LIMIAR_DESCONTO_15 = 5  # 5 peças já entram nos 15%


def percentual_desconto(total_pecas: int) -> float:
    """Calcula o percentual de desconto pela quantidade TOTAL de peças.

    >>> percentual_desconto(2)
    0.0
    >>> percentual_desconto(3)
    0.05
    >>> percentual_desconto(5)
    0.15
    """
    if total_pecas >= LIMIAR_DESCONTO_15:
        return 0.15
    if total_pecas >= LIMIAR_DESCONTO_5:
        return 0.05
    return 0.0
```

A função recebe a soma das quantidades de **todos** os itens da comanda, não a
quantidade de produtos diferentes. Por isso, 3 peças de artigos diferentes já
entram nos 5%.

### 6.2 `core/sales.py` — texto único da regra na interface

```python
def descricao_regra_desconto() -> str:
    """Texto único usado na interface para deixar a regra explícita."""
    return (
        "1 a 2 peças: sem desconto · 3 a 4 peças: 5% · "
        "5 peças ou mais: 15% (progressivo, sobre o subtotal bruto)"
    )
```

Esse texto é exibido no botão **⚡ Regras de desconto** e no expander
“Como o desconto é calculado”, evitando que a regra fique diferente em cada
tela.

### 6.3 `core/sales.py` — do carrinho para os itens da venda

```python
def montar_itens_carrinho(carrinho: list[dict], estoque: pd.DataFrame) -> list[dict]:
    """Junta o carrinho (id + quantidade) com os dados atuais do estoque."""
    itens: list[dict] = []
    for linha in carrinho:
        achado = estoque.loc[estoque["id"] == linha["id_item"]]
        if achado.empty:
            continue
        item = achado.iloc[0]
        itens.append(
            {
                "id_item": str(item["id"]),
                "artigo": str(item["artigo"]),
                "categoria": str(item["categoria"]),
                "tamanho": str(item["tamanho"]),
                "cor": str(item["cor"]),
                "valor_unitario": float(item["valor_unitario"]),
                "quantidade": int(linha["quantidade"]),
            }
        )
    return itens
```

O carrinho é leve: guarda somente o ID e a quantidade. O preço, o artigo e a
variação vêm do estoque **no momento da venda**, então uma alteração de preço
não usa um valor antigo que ficou no carrinho.

### 6.4 `core/sales.py` — cálculo do resumo

```python
def calcular_resumo(itens: list[dict]) -> dict:
    """Calcula peças, subtotal, desconto e total final da venda."""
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

Passo a passo do cálculo:

1. `total_pecas` soma as quantidades de todas as linhas.
2. `subtotal` multiplica preço × quantidade de cada item e soma tudo.
3. `percentual_desconto(total_pecas)` devolve 0, 0.05 ou 0.15.
4. `desconto` é o percentual aplicado sobre o subtotal bruto.
5. `total_final` é o subtotal menos o desconto, sempre arredondado.

### 6.5 `core/utils.py` — arredondamento monetário

```python
def arredondar(valor: float) -> float:
    """Arredonda valores monetários com ROUND_HALF_UP (evita surpresa de centavos)."""
    return float(Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
```

O `ROUND_HALF_UP` garante que R$ 0,005 vire R$ 0,01, como o caixa espera, em vez
de usar o arredondamento bancário padrão do Python.

### 6.6 `core/sales.py` — finalização, baixa e gravação

```python
def finalizar_venda(
    estoque: pd.DataFrame,
    vendas: pd.DataFrame,
    carrinho: list[dict],
    data_hora: str,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Fecha a venda: valida, dá baixa no estoque e registra o histórico.

    Retorna (novo_estoque, novas_vendas, venda_registrada).
    Levanta ErroDeNegocio se algo estiver inválido (nada é alterado).
    """
    itens = montar_itens_carrinho(carrinho, estoque)
    problemas = validar_carrinho(itens, estoque)
    if problemas:
        raise ErroDeNegocio(" ".join(problemas))

    novo_estoque = estoque.copy()

    # Baixa de estoque linha a linha, sempre pelo id do item da grade.
    for item in itens:
        indices = novo_estoque.index[novo_estoque["id"] == item["id_item"]]
        if len(indices) == 0:
            raise ErroDeNegocio(
                f"Item '{item['artigo']}' ({item['tamanho']}) não encontrado no estoque."
            )
        indice = indices[0]
        nova_quantidade = int(novo_estoque.at[indice, "quantidade"]) - int(
            item["quantidade"]
        )
        if nova_quantidade < 0:
            raise ErroDeNegocio(
                f"Estoque insuficiente para {item['artigo']} ({item['tamanho']})."
            )
        novo_estoque.at[indice, "quantidade"] = nova_quantidade
        novo_estoque.at[indice, "atualizado_em"] = data_hora

    resumo = calcular_resumo(itens)
    venda = {
        "id_venda": proximo_id(vendas, "id_venda", "V"),
        "data_hora": data_hora,
        "itens": json.dumps(itens, ensure_ascii=False),
        **resumo,
    }
    linha_venda = pd.DataFrame([venda], columns=COLUNAS_VENDAS)
    if vendas.empty:
        novas_vendas = linha_venda
    else:
        novas_vendas = pd.concat([vendas, linha_venda], ignore_index=True)
    return novo_estoque, novas_vendas, venda
```

A ordem importa: primeiro valida, depois baixa o estoque, só então calcula o
resumo e monta a linha da venda. Se a validação falhar, a função lança
`ErroDeNegocio` **antes** de alterar qualquer coisa. O `**resumo` espalha
`total_pecas`, `subtotal_bruto`, `percentual_desconto`, `valor_desconto` e
`total_final` na linha gravada.

### 6.7 `core/schema.py` — colunas gravadas em `vendas.csv`

```python
COLUNAS_VENDAS = [
    "id_venda",
    "data_hora",
    "itens",
    "total_pecas",
    "subtotal_bruto",
    "percentual_desconto",
    "valor_desconto",
    "total_final",
]
```

O histórico guarda o resumo financeiro **e** os itens em JSON, o que permite
reabrir a venda depois para devolução ou troca.

### 6.8 `telas/vendas.py` — como a interface mostra o desconto

```python
def _resumo_venda(estoque: pd.DataFrame, carrinho: list[dict]) -> None:
    ui.secao("🧮 Resumo da comanda")
    itens = montar_itens_carrinho(carrinho, estoque)
    resumo = calcular_resumo(itens)

    percentual_txt = f"{resumo['percentual_desconto'] * 100:.0f}%"
    with st.container(border=True):
        c1, c2 = st.columns(2)
        c1.metric("Peças na venda", int(resumo["total_pecas"]))
        c2.metric("Subtotal bruto", brl(resumo["subtotal_bruto"]))
        c3, c4 = st.columns(2)
        c3.metric(f"Desconto ({percentual_txt})", f"- {brl(resumo['valor_desconto'])}")
        c4.metric("Total a pagar", brl(resumo["total_final"]))

    # Mensagem que orienta o vendedor sobre o próximo nível de desconto
    total_pecas = resumo["total_pecas"]
    if total_pecas == 0:
        st.caption("Adicione peças para ver o desconto progressivo.")
    elif total_pecas < 3:
        st.caption(f"Faltam {3 - total_pecas} peça(s) para ganhar 5% de desconto.")
    elif total_pecas < 5:
        st.caption(f"Faltam {5 - total_pecas} peça(s) para ganhar 15% de desconto.")
    else:
        st.caption("🎉 Desconto máximo de 15% aplicado a esta venda.")
```

A interface não recalcula a regra: ela chama `calcular_resumo` e apenas exibe os
campos retornados. A mensagem “faltam X peças” usa os mesmos limites 3 e 5.

### 6.9 `tests/test_regras_negocio.py` — testes do desconto

```python
@pytest.mark.parametrize(
    ("pecas", "esperado"),
    [(0, 0.0), (1, 0.0), (2, 0.0), (3, 0.05), (4, 0.05), (5, 0.15), (8, 0.15)],
)
def test_percentual_desconto_por_faixa(pecas: int, esperado: float) -> None:
    assert percentual_desconto(pecas) == esperado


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


def test_calcular_resumo_tres_pecas_aplica_5_por_cento() -> None:
    itens = [{"valor_unitario": 99.9, "quantidade": 3}]
    resumo = calcular_resumo(itens)
    assert resumo["subtotal_bruto"] == 299.7
    assert resumo["valor_desconto"] == 14.99
    assert resumo["total_final"] == 284.71
```

O teste parametrizado cobre **todas** as faixas (0, 1, 2, 3, 4, 5 e 8 peças).
Os outros dois verificam o cálculo completo com 5 peças (15%) e com 3 peças
(5%), incluindo o arredondamento em centavos.

> **Para o slide:** não cole os nove blocos. Use 6.1 + 6.4 e, se houver espaço,
> um recorte de 6.6 (a parte `resumo = calcular_resumo(itens)` até a montagem
> do dicionário `venda`). O restante fica como apoio para perguntas da banca.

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

# Pink Fashion — Apresentação (Equipe 12)

**Sistema de Loja de Roupas e Calçados**  
Python + Streamlit + Pandas + Plotly + CSV

> Roteiro atualizado para a versão atual do projeto (enxuta, arquivo único).

---

## Como gerar o PDF

- **Opção A (rápida):** cole este arquivo no Gemini/ChatGPT e peça:  
  *"Crie uma apresentação em PDF 16:9 (10 a 12 slides) com base neste roteiro. Visual clean na cor rosa (#E75480), pouco texto por slide, títulos fortes e notas do apresentador."*
- **Opção B:** abra no VS Code/Obsidian e exporte para PDF.
- **Opção C:** copie cada bloco "Slide" para Canva/Google Slides.

---

## Estrutura atual do projeto (importante mencionar)

- `app.py` — aplicação completa em **um único arquivo** (regras de negócio + interface + telas).
- `run.py` — inicializador: abre o app; se as dependências já estiverem instaladas, roda direto; se faltar, instala automaticamente.
- `run.bat` — atalho para Windows (duplo clique).
- `requirements.txt` — dependências (`streamlit`, `pandas`, `plotly`).
- `estoque.csv`, `vendas.csv`, `trocas.csv` — persistência dos dados.
- `.streamlit/config.toml` — tema rosa do app.

**Como executar:**
```bash
python run.py
```
(ou duplo clique em `run.bat` no Windows)

> Observação: se o Python já tiver `streamlit/pandas/plotly` instalados, o `run.py` não baixa nada. Ele só instala se faltar.

---

## Slide 1 — Capa
**Título:** Pink Fashion  
**Subtítulo:** Sistema de Loja de Roupas e Calçados  
**Equipe:** Equipe 12  
**Tecnologias:** Python • Streamlit • Pandas • Plotly • CSV

**Fala:** "O Pink Fashion é um sistema de gestão para loja de moda, feito para controlar estoque por grade, registrar vendas com desconto automático e gerenciar trocas/devoluções."

---

## Slide 2 — Problema
- Loja de moda precisa controlar o mesmo produto em **várias cores e tamanhos** (grade).
- Desconto por quantidade precisa ser aplicado de forma correta e automática.
- Trocas/devoluções precisam atualizar o estoque e o valor corretamente.
- Planilha manual gera erros e retrabalho.

**Fala:** "O desafio não é só cadastrar produto, é garantir que as regras da loja funcionem sem erro."

---

## Slide 3 — Solução (visão geral)
O sistema tem 5 módulos:
- **Início:** painel com indicadores, alertas e últimas vendas.
- **Inventário:** cadastro em grade, soma automática, filtros e ajustes.
- **Terminal de Vendas:** comanda, desconto automático, baixa de estoque e recibo.
- **Trocas e Devoluções:** devolução/troca com validação e diferença de valor.
- **Relatórios:** estoque, esgotados, vendas, trocas e download em CSV.

**Fala:** mostrar o menu lateral e explicar que tudo está integrado.

---

## Slide 4 — Inventário em grade (diferencial)
- Cadastro por **artigo + cor + tamanho** (uma linha por variação).
- Grade por categoria:
  - Roupas: P, M, G, GG
  - Calçados: 34 a 44
  - Acessórios: Único
- Item repetido (mesmo artigo/cor/tamanho) **soma quantidade** (não duplica).
- Ajuste manual de quantidade/preço e filtros por status.

**Demonstração:** cadastrar o mesmo item duas vezes e mostrar a soma.

---

## Slide 5 — Regra de desconto (principal)
Desconto calculado pelo **total de peças da comanda** (subtotal bruto):
- **1 a 2 peças:** sem desconto
- **3 a 4 peças:** 5%
- **5 ou mais peças:** 15%

**Exemplo:**
- 2 x R$ 100,00 = R$ 200,00
- 3 x R$ 50,00  = R$ 150,00
- Subtotal (5 peças) = **R$ 350,00**
- Desconto 15% = **- R$ 52,50**
- Total final = **R$ 297,50**

**Fala:** "O desconto é pela quantidade total da venda, não por produto separado."

---

## Slide 6 — Como o desconto foi implementado (código)
Trecho real do `app.py`:

```python
LIMIAR_DESCONTO_5 = 3   # 3 peças já entram nos 5%
LIMIAR_DESCONTO_15 = 5  # 5 peças já entram nos 15%

def percentual_desconto(total_pecas: int) -> float:
    """Calcula o percentual de desconto pela quantidade TOTAL de peças."""
    if total_pecas >= LIMIAR_DESCONTO_15:
        return 0.15
    if total_pecas >= LIMIAR_DESCONTO_5:
        return 0.05
    return 0.0

def calcular_resumo(itens: list[dict]) -> dict:
    total_pecas = sum(int(item["quantidade"]) for item in itens)
    subtotal = arredondar(sum(float(item["valor_unitario"]) * int(item["quantidade"]) for item in itens))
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

**Fala:** "A regra fica centralizada em funções, então a interface só exibe o resultado. Isso facilita manutenção e evita erro."

---

## Slide 7 — Finalização da venda (validação + baixa de estoque)
Ao finalizar a venda o sistema:
1. Valida o carrinho (estoque suficiente).
2. Dá baixa no estoque item por item.
3. Calcula resumo (subtotal, desconto, total).
4. Gera ID da venda e salva em `vendas.csv`.

Se faltar estoque, a venda é bloqueada com mensagem de erro (não grava nada pela metade).

**Fala:** "Isso garante consistência: ou a venda é concluída corretamente, ou o sistema impede."

---

## Slide 8 — Trocas e devoluções
- Feitas a partir de uma **venda anterior**.
- O sistema controla quanto já foi devolvido (não deixa devolver além do vendido).
- **Devolução:** item volta ao estoque.
- **Troca:** item antigo volta ao estoque e o novo sai do estoque (com validação).
- Calcula **diferença de valor** (cliente paga ou recebe/gera crédito).

**Fala:** mostrar um exemplo de troca e o impacto no estoque.

---

## Slide 9 — Relatórios e persistência
- Relatórios com filtros (nome/cor/categoria/tamanho/status).
- Abas: Estoque, Esgotados, Vendas, Trocas.
- Indicadores (peças, valor potencial, receita, ticket médio etc.).
- Exportação em CSV.
- Persistência automática em:
  - `estoque.csv`
  - `vendas.csv`
  - `trocas.csv`

**Fala:** "Os dados ficam salvos em CSV, então ao reabrir o sistema as informações continuam lá."

---

## Slide 10 — Execução e conclusão
**Como rodar (simples):**
- Windows: duplo clique em `run.bat` **ou** `python run.py`
- Qualquer sistema com Python: `python run.py`

O `run.py` usa o Python atual se as dependências já estiverem instaladas; se faltar algo, instala automaticamente.

**Conclusão:**
- Sistema completo para loja de moda (grade + vendas + trocas + relatórios).
- Regras de negócio aplicadas corretamente (desconto progressivo e validações).
- Projeto enxuto (arquivo único `app.py`) e fácil de executar.

**Próximos passos (melhorias futuras):** login de usuários, banco de dados (SQLite), emissão de cupom PDF, versão web/deploy.

---

## Roteiro rápido de demo (2-3 minutos)
1. **Início:** mostrar indicadores e "Regras de desconto".
2. **Inventário:** cadastrar um item repetido e mostrar a soma na grade.
3. **Vendas:** montar comanda com 2, 3 e 5 peças (0%, 5%, 15%) e finalizar.
4. **Trocas:** registrar uma devolução/troca e mostrar o estoque atualizado.
5. **Relatórios:** filtrar e baixar CSV.
6. **Persistência:** recarregar a página (F5) e mostrar que os dados continuam.

---

## Checklist para o PDF
- [ ] Colocar nome dos integrantes da Equipe 12.
- [ ] Inserir prints das telas (Início, Inventário, Vendas, Trocas, Relatórios).
- [ ] Confirmar regra de desconto (1-2 = 0%, 3-4 = 5%, 5+ = 15%).
- [ ] Mostrar o comando de execução (`python run.py`).
- [ ] Exportar em formato 16:9.

# Estrutura — Market Analyzer

> **Atenção ao usar este documento como mapa.** A organização **lógica** e a
> disposição **física** agora coincidem — `fundacao-projeto` resolveu todos os
> defeitos que antes as separavam. Os itens resolvidos constam na seção
> "Pendências estruturais" ao fim do documento, mantidos como registro histórico.

## Organização lógica (preservar)

O pacote é dividido por **responsabilidade no pipeline**, não por tipo de
artefato:

| Camada | Responsabilidade | Conhece |
|---|---|---|
| `domain` | Modelos e contratos de negócio | nada |
| `ingestion` | Entrada: vídeo, frame, OCR, CSV | `domain` |
| `analysis` | Estatísticas e indicadores sobre a série | `domain` |
| `backtesting` | Simulação sem efeito externo | `domain` |
| `cli` | Orquestração e saída para o humano | todos |

**Regra de dependência:** o sentido é sempre para dentro. `domain` não importa
ninguém. Nenhuma camada importa para cima. `cli` é o único ponto que amarra as
outras, e é também a borda onde a recomendação sai para o mundo — ver a
fronteira decidir/executar em `tech.md`.

## Fluxo do pipeline

```text
vídeo (.mp4)
   └─ video_sampler ─→ frames PNG
                          └─ price_ocr ─→ ocr_batch ─→ CSV
                                                        └─ csv_loader ─→ statistics
                                                                           └─ simulator ─→ cli
```

Cada etapa é um módulo com CLI própria, executável isoladamente. A fronteira
entre etapas é sempre um **artefato em disco** (frames, CSV) ou uma lista de
objetos de domínio — nunca estado compartilhado em memória.

## Onde colocar coisa nova

- **Novo conceito de negócio** (menor oferta, preço líquido, recomendação) →
  `domain/models.py`, como dataclass congelada, sem I/O.
- **Nova fonte de entrada** (SQLite, outra captura, outro formato de CSV) →
  `ingestion/`, convertendo para modelos de domínio na fronteira.
- **Nova medida sobre a série** (percentil, volatilidade, tempo em faixa) →
  `analysis/`.
- **Nova regra de simulação** → `backtesting/`, mantendo a função pura.
- **Nova forma de apresentar ao humano** (GUI, relatório) → **adaptador novo na
  borda**, consumindo os mesmos serviços. Não é motivo para mexer no núcleo.
- **Teste** → `tests/`, espelhando a área testada.

## Convenções de nomenclatura

- **Módulos e pacotes:** `snake_case`, nome que descreve a etapa
  (`video_sampler`, `price_ocr`, `ocr_batch`, `csv_loader`).
- **Frames amostrados:** `frame_{segundos:06.1f}s.png`, ex. `frame_0010.0s.png`.
  O timestamp faz parte do nome e é **relido** por expressão regular na etapa
  seguinte — o nome do arquivo é contrato entre etapas, não enfeite.
- **Colunas de CSV em português:** `timestamp,item,preco_medio,origem_video,observacao`.
  Expansão prevista pela análise inicial acrescenta `menor_oferta`,
  `maior_oferta`, `quantidade_disponivel`, `taxa`, `preco_liquido`.
  Identificadores Python permanecem em inglês; a conversão acontece no
  `csv_loader` (`preco_medio` → `average_price`, `origem_video` → `source`).
- **Timestamps em ISO 8601** com segundos, tanto no CSV quanto nos nomes de
  recorte temporal.
- **CSV lido com `encoding="utf-8-sig"`** (tolera BOM) e escrito com
  `encoding="utf-8"`, sempre com `newline=""`.

## Separação entre código, dados e documentos

Três categorias distintas, que não devem se misturar:

- **Código** — o pacote Python.
- **Dados** — quatro categorias, separadas pelo critério "isto é regenerável?":
  | Pasta | Conteúdo | Versionado? |
  |---|---|---|
  | `data/raw/` | vídeos e frames capturados | não — pesado e regravável |
  | `data/processed/` | CSVs gerados pelo pipeline | não — regenerável a partir de `raw/` |
  | `data/fixtures/` | frames rotulados à mão | **sim** — gabarito de teste, custa trabalho humano |
  | `data/reference/` | séries de referência estáveis | **sim** — linha de base de comparação |

  **Dados não pertencem a `src/`.** As duas pastas versionadas são exceção
  deliberada e exigem negação explícita no `.gitignore`, que de outro modo
  ignoraria `*.png` globalmente.

  `data/reference/` guarda hoje o par que forma a linha de base do achado
  V-06: `initial_data.csv` (transcrição manual) e `ocr_samples.csv` (saída do
  OCR). Não é captura bruta nem artefato descartável — é contra esse par que
  a spec `ocr-confiavel` vai demonstrar melhora.
- **Documentos de projeto** — `README.md`, `analise-inicial.md`,
  `validacao-inicial.md`, na raiz.

`validacao-inicial.md` é o registro vivo do estado real e dos achados pendentes;
ele deve ser atualizado conforme os itens forem resolvidos.

## Pendências estruturais — resolvidas por `fundacao-projeto`

Todos os itens abaixo foram corrigidos pela spec `fundacao-projeto`.
Mantidos aqui como registro histórico. **Não são convenção do projeto. Não imite.**

| ID | Defeito | Resolução |
|---|---|---|
| **V-14** ✅ | **A pasta `o/`.** O repositório git estava em `market-analyzer/`, mas todo o conteúdo caía em `market-analyzer/o/` por provável erro de digitação. Não havia nenhuma razão para esse nível a mais. | Resolvido em E0 — `fundacao-projeto`. Conteúdo de `o/` movido para a raiz; histórico preservado (renomeações R, alcança `35fdcc9`). |
| **V-16** ✅ | **Dados dentro de `src/`.** `initial_data.csv` estava dentro do próprio pacote Python, e `src/data/` caía dentro da pasta de distribuição do setuptools. | Resolvido em E3 — `fundacao-projeto`. CSVs movidos para `data/reference/`; `src/data/` removida. |
| **V-17** ✅ | **`.gitignore` com regras mal ancoradas.** `data/raw/` e `data/processed/` continham barra no meio, então o git as ancorara na pasta do próprio `.gitignore`, e não no caminho real dos dados. Por isso um CSV gerado acabou versionado. | Resolvido em E3 — `fundacao-projeto`. `.gitignore` reescrito com ancoragem na raiz e exceções por negação para `fixtures/` e `reference/`. |
| **V-19** ✅ | **`market_analyser.py` era shim inútil.** Compatibilidade com a grafia britânica em um projeto de 1 commit — não havia histórico a preservar. | Resolvido em E4 — `fundacao-projeto`. Shim removido por `git rm`. |
| **V-15** ✅ | **README desatualizado em três pontos:** citava `storage/` que não existia, apontava os testes para `src/tests` quando estavam em `tests/`, e afirmava que o projeto não usava Git quando já havia repositório. | Resolvido em E7 — `fundacao-projeto`. README reescrito nas onze seções. |
| **V-04** ✅ | **Atalho `.lnk` versionado** apontando para pasta temporária do Windows. Não era portável e não resolvia. | Resolvido em E4 — `fundacao-projeto`. Atalho removido por `git rm`. |

### Estrutura atual

O repositório está assim depois de `fundacao-projeto` — pastas, não arquivos:

```text
market-analyzer/
├─ src/market_analyzer/     # só código
│  ├─ domain/ ingestion/ analysis/ backtesting/
│  └─ cli.py
├─ tests/                   # espelha as camadas
├─ data/                    # fora de src/
│  ├─ raw/                  # vídeos e frames — não versionado
│  ├─ processed/            # CSVs gerados — não versionado
│  ├─ fixtures/             # frames rotulados — VERSIONADO (exceção)
│  └─ reference/            # séries de referência — VERSIONADO (exceção)
├─ .sdd/                    # steering e specs
├─ pyproject.toml
├─ README.md
└─ *.md                     # documentos de análise e validação
```

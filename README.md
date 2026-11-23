# Market Analyzer

Pipeline offline de observação de preços de mercado. Fase 1: captura manual,
análise estatística e backtest de estratégia simples sobre uma série histórica
em CSV.

---

## O que é

Ferramenta de linha de comando que lê uma série histórica de preços, calcula
estatísticas básicas (mínimo, máximo, média, mediana) e simula operações de
compra e venda com base em limiares configuráveis.

O pipeline completo cobre:

- amostragem de frames de vídeo (`ingestion/video_sampler`);
- reconhecimento de preço por OCR (`ingestion/price_ocr`, `ingestion/ocr_batch`);
- análise estatística (`analysis/statistics`);
- simulação sem efeito externo (`backtesting/simulator`).

**Fase 1 — limite declarado:** o OCR lê o preço que o Tesseract reconhece,
sem verificação de confiança nem detecção de salto entre amostras consecutivas.
Ajuste de limiar e validação de leitura são trabalho previsto na spec
`ocr-confiavel`. O resultado desta fase serve para medir e experimentar, não
para operar.

---

## Pré-requisitos

### Python 3.10 ou superior

Verificar:

```powershell
python --version
```

### Tesseract (binário externo — não instalável por pip)

O `pip install` do projeto **não instala o Tesseract**. Sem o executável no
PATH, todo o caminho de OCR falha em tempo de execução com mensagem que
identifica o problema.

Baixar o instalador para Windows em:
<https://github.com/UB-Mannheim/tesseract/wiki>

Verificar após a instalação:

```powershell
tesseract --version
```

---

## Instalação

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
market-analyzer --help
```

As aspas em `".[dev]"` são obrigatórias no PowerShell.

> **Nota — política de execução do PowerShell:** em máquinas com
> `ExecutionPolicy RemoteSigned` ou `Restricted` o `Activate.ps1` pode ser
> bloqueado. Nesse caso, usar os executáveis diretamente sem ativar o venv:
>
> ```powershell
> .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
> .\.venv\Scripts\market-analyzer.exe --help
> ```

---

## Suíte de testes

```powershell
pytest
```

Executado a partir da raiz do repositório, com o venv ativo. Resultado
esperado: todos os testes passando, sem nenhuma falha.

---

## Linter

```powershell
ruff check .
```

Deve terminar sem nenhuma violação.

---

## Exemplo real de CLI

```powershell
market-analyzer --input data/reference/initial_data.csv
```

Saída esperada:

```
Item: Algodão de isolamento acústico
Samples: 20
Minimum: 110037
Maximum: 220074
Mean: 154691.55
Median: 140745.00
Simulated trades: 2
Simulated profit: 179130.00
```

---

## Estrutura de pastas

```
market-analyzer/
├─ src/market_analyzer/      # só código
│  ├─ __init__.py
│  ├─ cli.py
│  ├─ domain/                # modelos e contratos de negócio
│  ├─ ingestion/             # vídeo, frames, OCR e CSV
│  │  ├─ frame_naming.py     # contrato único do nome de frame
│  │  ├─ dependencies.py     # importação tardia de dependências externas
│  │  ├─ video_sampler.py
│  │  ├─ price_ocr.py
│  │  ├─ ocr_batch.py
│  │  └─ csv_loader.py
│  ├─ analysis/              # estatísticas sobre a série
│  └─ backtesting/           # simulação sem efeito externo
├─ tests/                    # espelha as camadas de src/
├─ data/                     # dados fora de src/ — ver seção Dados
│  ├─ raw/                   # vídeos e frames capturados
│  ├─ processed/             # CSVs gerados pelo pipeline de OCR
│  ├─ fixtures/              # frames rotulados à mão
│  └─ reference/             # séries de referência estáveis
│     ├─ initial_data.csv
│     └─ ocr_samples.csv
├─ .sdd/                     # steering e specs
├─ pyproject.toml
├─ README.md
└─ *.md                      # documentos de análise e validação
```

---

## Dados

| Pasta | Conteúdo | Versionado? |
|---|---|---|
| `data/raw/` | vídeos e frames capturados | não — pesado e regravável |
| `data/processed/` | CSVs gerados pelo pipeline de OCR | não — regenerável |
| `data/fixtures/` | frames rotulados à mão | **sim** — gabarito de teste, custa trabalho humano |
| `data/reference/` | séries de referência estáveis | **sim** — linha de base de comparação |

`data/raw/` e `data/processed/` não são versionadas: o `.gitignore` ignora o
conteúdo dessas pastas, mantendo apenas os marcadores `.gitkeep` para que
existam em um clone limpo mesmo vazias.

`data/fixtures/` e `data/reference/` são versionadas **por exceção
deliberada**: o `.gitignore` global ignora `*.png` e outros binários de
mídia, e as duas pastas são explicitamente reincluídas por negação
(`!/data/fixtures/**` e `!/data/reference/**`).

---

## Comportamento de acentuação

O CLI configura a saída para UTF-8 na borda, antes de qualquer impressão.
Em console Windows com codepage UTF-8 (`chcp 65001`) a saída sai correta,
como no exemplo da seção anterior.

Se um caractere não puder ser representado no fluxo de saída, o sistema
degrada de forma previsível: o caractere é substituído pela sequência de
escape Unicode (`\uXXXX`), preservando o restante da linha sem corrupção
nem interrupção do programa.

---

## Git

- **Fim de linha:** `.gitattributes` com `* text=auto` garante LF no
  repositório e linha nativa no checkout. Arquivos de texto são renormalizados
  na entrada, independentemente da configuração `core.autocrlf` da máquina.
- **Ignorar:** `.gitignore` ancora todas as regras na raiz. As regras de
  `data/raw/` e `data/processed/` ignoram o **conteúdo** (`/data/raw/*`),
  não a pasta, de modo que as negações dos `.gitkeep` e das pastas
  versionadas (`fixtures/`, `reference/`) funcionem corretamente.
- **Repositório remoto:** commits sobre `origin` dependem de chave SSH
  configurada na máquina. Todos os portões da spec `fundacao-projeto` foram
  verificados localmente.

---

## Documentos

- `analise-inicial.md` — primeira análise manual da série de preços.
- `validacao-inicial.md` — estado real do projeto e achados pendentes.
  Ponto de partida para as specs em `.sdd/specs/`.
- `.sdd/specs/fundacao-projeto/` — spec de fundação: requisitos, design,
  tarefas e diário de execução.

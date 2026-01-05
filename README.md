# Artigo Científico SBC - Otimização Adaptativa Multi-Site com GA

Este diretório contém o artigo científico completo descrevendo o sistema de alocação multi-site desenvolvido.

## Estrutura do Artigo

```
paper/
├── main.tex                    # Documento principal LaTeX
├── abstract.tex                # Resumo (PT/EN)
├── introduction.tex            # Introdução e motivação
├── related_work.tex            # Trabalhos relacionados
├── methodology.tex             # Metodologia proposta
├── implementation.tex          # Detalhes de implementação
├── experiments.tex             # Experimentos e resultados
├── conclusion.tex              # Conclusão e trabalhos futuros
├── references.bib              # Referências bibliográficas
├── sbc-template.sty            # Template SBC
├── figures/                    # Diagramas TikZ
│   ├── architecture.tex        # Arquitetura do sistema
│   ├── ga_flowchart.tex        # Fluxograma do GA
│   └── convergence_plot.tex    # Gráfico de convergência
├── validation/                 # Scripts de validação
│   ├── dataset_preparation.py  # Preparação de dataset
│   ├── run_experiments.py      # Execução de experimentos
│   ├── analyze_results.ipynb   # Análise de resultados
│   └── requirements.txt        # Dependências
└── README.md                   # Este arquivo
```

## Compilação

### Pré-requisitos

- **LaTeX Distribution**: TeX Live 2023+ ou MiKTeX 2.9+
- **Pacotes necessários**:
  - sbc-template (fornecido)
  - tikz, pgfplots
  - algorithm, algorithmic
  - amsmath, amssymb
  - graphicx, url
  - inputenc, babel

### Instalação do Template SBC

1. Baixe o template oficial da SBC:
   ```bash
   # O arquivo sbc-template.sty deve estar no mesmo diretório de main.tex
   # Link: https://www.sbc.org.br/documentos-da-sbc/category/169-templates-para-artigos-e-capitulos-de-livros
   ```

2. Ou crie o arquivo `sbc-template.sty` localmente (versão simplificada fornecida).

### Compilação do PDF

#### Usando pdflatex (Recomendado)

```bash
# Navegue para o diretório paper/
cd paper/

# Primeira compilação
pdflatex main.tex

# Compilação da bibliografia
bibtex main

# Segunda compilação (resolver referências)
pdflatex main.tex

# Terceira compilação (finalizar referências cruzadas)
pdflatex main.tex
```

#### Usando latexmk (Automático)

```bash
# Compilação automática completa
latexmk -pdf main.tex

# Com visualização contínua
latexmk -pdf -pvc main.tex
```

#### Usando Overleaf

1. Faça upload de todos os arquivos `.tex`, `.bib`, e `figures/` para um novo projeto Overleaf
2. Configure o compilador para `pdfLaTeX`
3. Compile automaticamente

### Limpeza de Arquivos Temporários

```bash
# Linux/Mac
make clean

# Windows
del *.aux *.log *.bbl *.blg *.out *.toc *.synctex.gz

# Ou usando latexmk
latexmk -c
```

## Conteúdo do Artigo

### Resumo

O artigo apresenta um sistema híbrido combinando:
- **Classificação automática** de produtos (single vs dual-origin)
- **Algoritmo genético adaptativo** com taxas dinâmicas
- **Distribuição inteligente** baseada em WOI (Weeks of Inventory)
- **Validação em produção** no Google Cloud Platform

### Principais Contribuições

1. **Optimizer Adaptativo**: Detecta características de produtos e adapta estratégia
2. **GA com Parâmetros Adaptativos**: Crossover e mutation dinâmicos
3. **Sistema Híbrido**: GA + regras de negócio (LOM, KA, Retail priorities)
4. **Implementação Real**: >85% test coverage, ADRs para rastreabilidade

### Resultados Principais

- **Produtos Dual-Origin**: 81.1% utilização, 89.9% fulfillment
- **Convergência**: Early stopping economiza 25% de tempo
- **Qualidade**: 7% superior a GA fixo, 17pp sobre greedy heuristic

## Diagramas

### 1. Arquitetura do Sistema (Figura 1)
- **Arquivo**: `figures/architecture.tex`
- **Descrição**: Diagrama mostrando fluxo completo do sistema desde BigQuery até GCS
- **Componentes**: Optimizer, GA, Deal Distribution, Fine-Tuning

### 2. Fluxograma do GA (Figura 2)
- **Arquivo**: `figures/ga_flowchart.tex`
- **Descrição**: Fluxo detalhado do algoritmo genético adaptativo
- **Destaques**: Fases de exploração/refinamento, early stopping

### 3. Convergência do Fitness (Figura 3)
- **Arquivo**: `figures/convergence_plot.tex`
- **Descrição**: Gráfico mostrando convergência ao longo de 100 gerações
- **Dados**: Fitness mínimo e médio com early stop na geração 75

## Validação e Reprodutibilidade

### Scripts de Validação

Localizados em `validation/`:

1. **dataset_preparation.py**: Prepara dataset público para formato do sistema
2. **run_experiments.py**: Executa experimentos comparativos
3. **analyze_results.ipynb**: Jupyter notebook com análises estatísticas

### Executando Validação

```bash
# Navegue para validation/
cd validation/

# Instale dependências
pip install -r requirements.txt

# Prepare dataset
python dataset_preparation.py

# Execute experimentos
python run_experiments.py

# Analise resultados
jupyter notebook analyze_results.ipynb
```

### Dataset Público Recomendado

**Opção 1: UCI Machine Learning - Retail Demand Forecasting**
- URL: https://archive.ics.uci.edu/ml/datasets/Retail+Demand+Forecasting
- Características: Múltiplos produtos, demanda temporal, múltiplas lojas

**Opção 2: Kaggle - M5 Forecasting Accuracy**
- URL: https://www.kaggle.com/c/m5-forecasting-accuracy
- Características: 30,490 produtos, 10 lojas, 5 anos de dados

**Adaptação Necessária**:
- Mapear lojas → sites (JAG/MAN)
- Agregar demanda por semana
- Calcular capacidades de produção
- Simular parâmetros WOI

## Submissão para Conferências SBC

### Conferências Recomendadas

1. **ENIAC** (Encontro Nacional de Inteligência Artificial e Computacional)
   - Foco: IA, otimização, aplicações industriais
   - Deadline: Tipicamente Maio/Junho

2. **BRACIS** (Brazilian Conference on Intelligent Systems)
   - Foco: Sistemas inteligentes, aprendizado de máquina
   - Deadline: Tipicamente Abril/Maio

3. **SBPO** (Simpósio Brasileiro de Pesquisa Operacional)
   - Foco: Otimização, logística, supply chain
   - Deadline: Tipicamente Março/Abril

### Checklist de Submissão

- [ ] Artigo compilado sem erros
- [ ] Verificar limite de páginas (tipicamente 8-10 para SBC)
- [ ] Resumo em PT e EN
- [ ] Referências formatadas corretamente (BibTeX)
- [ ] Figuras de alta qualidade (vetoriais quando possível)
- [ ] Código-fonte disponível (GitHub repository)
- [ ] Dados de validação disponíveis ou referenciados

### Anonimização (para Blind Review)

Se a conferência exigir blind review:
```tex
% Remover autores de main.tex
\author{Anonymous Submission}
\address{Information withheld for blind review}

% Remover referências self-citation
% (ou substituir por "Authors, 2026")
```

## Licença e Citação

### Licença

Este artigo e código associado estão sob licença proprietária da Motorola Mobility.
Reprodução ou distribuição requer autorização.

### Como Citar

Se aceito e publicado, use formato BibTeX:

```bibtex
@inproceedings{kaallocation2026,
  title={Otimiza{\c{c}}{\~a}o Adaptativa de Aloca{\c{c}}{\~a}o Multi-Site com Algoritmos Gen{\'e}ticos: Uma Abordagem H{\'\i}brida para Gest{\~a}o de Invent{\'a}rio},
  author={Equipe KA Allocation},
  booktitle={Anais do XX Encontro Nacional de Intelig{\^e}ncia Artificial e Computacional (ENIAC)},
  year={2026},
  organization={SBC}
}
```

## Contato e Suporte

Para questões sobre o artigo ou sistema:
- **Email**: equipe.allocation@motorola.com
- **Repository**: [Link interno Bitbucket]
- **Documentação**: ADRs em `adr/`

## Changelog

### Version 1.0 (2026-01-05)
- Versão inicial completa do artigo
- Todos os arquivos LaTeX criados
- Diagramas TikZ implementados
- Scripts de validação incluídos
- README com instruções de compilação

---

**Nota**: Este artigo foi gerado com assistência de IA (Claude Sonnet 4.5) para estruturação e escrita técnica, baseado em código-fonte real e documentação (ADRs) do projeto KA Allocation Automation.
#   G C A - P A P E R  
 
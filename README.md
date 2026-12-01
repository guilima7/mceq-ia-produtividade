# Ferramentas de IA reduzem o tempo de implementação? Reanálise de um experimento com desenvolvedores open-source experientes

Trabalho Final de Métodos de Computação Experimental e Quantitativa (MCEQ 12576)  
Engenharia de Software, PUC-Campinas, 2026/2

## Equipe

- Guilherme L Sousa - RA 21002545
- Arthur Salles - RA 23006233
- Felipe Andretta - RA 23007744

## Pergunta de pesquisa

Em tarefas reais de manutenção de software em projetos open-source maduros,
permitir o uso de ferramentas de IA reduz o tempo de implementação de
desenvolvedores experientes em comparação a não permitir IA?

## Hipótese confirmatória

- H0: beta_IA = 0.
- H1: beta_IA < 0 (IA reduz o tempo).
- alfa = 0,05.

A direção de H1 foi mantida mesmo com o resultado observado na direção oposta.
O p-valor bilateral é reportado apenas como análise complementar.

## Base pública e versão fixa

Este trabalho é uma reanálise de dados públicos de um experimento conduzido pela METR. A equipe não coletou os dados.

- Becker, Rush, Barnes e Rein (2025), *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity*.
- DOI: https://doi.org/10.48550/arXiv.2507.09089
- Repositório original: https://github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs
- Versão dos dados e do código: commit [`7ff2d76`](https://github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/tree/7ff2d76)
- CSV bruto fixado: https://raw.githubusercontent.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/7ff2d76/data_complete.csv
- Data de acesso do trabalho: 17/11/2026.

Licença: o preprint é disponibilizado sob CC BY 4.0, licença que se refere ao artigo e que não estendemos ao conjunto de dados. Não identificamos uma licença de redistribuição no repositório de dados. Por cautela, este repositório **não redistribui os dados brutos nem os dados limpos em nível de tarefa**; eles são obtidos e gerados localmente a partir da fonte oficial fixada. Mais detalhes em [PROVENIENCIA.md](PROVENIENCIA.md).

## Estrutura

- `download_data.py`: baixa o CSV original no commit fixado.
- `analise.py`: limpeza, estatística descritiva, regressão, p-valores, tamanho de efeito, IC95% e figura.
- `dados/brutos/`: recebe o CSV baixado.
- `dados/limpos/`: recebe os dados limpos gerados por `analise.py`.
- `resultados/`: tabela, números e figura produzidos por `analise.py`.
- `requirements.txt`: dependências com versões fixadas.
- `PROVENIENCIA.md`: origem, versão e licença da base.

## Como reproduzir

Requisitos: Git, acesso à internet e Python 3.12.

```bash
git clone https://github.com/guilima7/mceq-ia-produtividade.git
cd mceq-ia-produtividade
```

Windows (PowerShell, na raiz do repositório; não é necessário ativar o ambiente virtual):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe download_data.py
.\.venv\Scripts\python.exe analise.py
```

Linux/macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python download_data.py
.venv/bin/python analise.py
```

A execução imprime o resultado principal no terminal e reescreve os arquivos:

- `resultados/resultado_principal.txt`
- `resultados/resultados.json`
- `resultados/tabela_descritiva.csv`
- `resultados/figura_efeito.png`

Em `resultados.json`, as últimas casas decimais podem variar entre máquinas por arredondamento de ponto flutuante.

## Transformação dos dados e modelo

A imputação, o tempo total e a fórmula da regressão seguem o script [`regression.py`](https://github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/blob/7ff2d76/regression.py) dos autores:

1. imputa `post_review_implementation_time` ausente pela média dentro do tratamento;
2. calcula `total_implementation_time = initial_implementation_time + post_review_implementation_time`;
3. aplica log ao tempo total e à estimativa pré-randomização `predicted_time_no_ai`;
4. ajusta `log(total_implementation_time) ~ ai_treatment + log(predicted_time_no_ai)`;
5. calcula a incerteza com erros-padrão agrupados por desenvolvedor (aproximação normal);
6. transforma o coeficiente de IA em variação percentual: `exp(beta_IA) - 1`.

O script dos autores calcula três tipos de erro-padrão (homocedástico, HC3 e agrupado por desenvolvedor) e informa que o artigo deles usa o homocedástico. Neste trabalho adotamos o agrupado por desenvolvedor, porque cada desenvolvedor contribui com várias tarefas. Os p-valores são calculados por este trabalho.

## Resultados

![Efeito estimado da IA no tempo de implementação, com IC95%](resultados/figura_efeito.png)

Tempo total de implementação, em minutos:

| Condição | Tarefas | Média | Desvio-padrão | Mediana | Q1 | Q3 |
|---|---:|---:|---:|---:|---:|---:|
| Sem IA | 110 | 100,608738 | 94,331312 | 74,854369 | 46,677184 | 110,0 |
| IA permitida | 136 | 134,485323 | 132,410673 | 90,0 | 49,0 | 183,5 |

Modelo principal:

| Métrica | Valor |
|---|---:|
| Desenvolvedores | 16 |
| Tarefas | 246 |
| Valores de pós-revisão imputados | 16 |
| Coeficiente beta_IA | 0,172608 |
| Efeito relativo no tempo | +18,84% |
| IC95% (agrupado por desenvolvedor) | +1,63% a +38,96% |
| p unilateral na direção de H1 (redução) | 0,984720 |
| p bilateral (complementar) | 0,030560 |

O teste unilateral não sustenta a H1 de redução do tempo: o efeito estimado está na direção oposta, com mais tempo quando a IA é permitida.

## Observação sobre validade temporal

Em [atualização de 24 de fevereiro de 2026](https://metr.org/blog/2026-02-24-uplift-update/), a própria METR apresentou dados mais recentes, que considera um sinal pouco confiável, e a [página do estudo de 2025](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) passou a indicar que aqueles resultados históricos não refletem mais o impacto atual das ferramentas de IA. Portanto, este trabalho não generaliza o efeito estimado para ferramentas atuais.

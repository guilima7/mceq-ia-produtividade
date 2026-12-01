from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from scipy import stats

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "dados" / "brutos" / "data_complete.csv"
CLEAN = ROOT / "dados" / "limpos" / "dados_limpos.csv"
OUT = ROOT / "resultados"
OUT.mkdir(parents=True, exist_ok=True)
CLEAN.parent.mkdir(parents=True, exist_ok=True)

ALPHA = 0.05

def q1(x):
    return x.quantile(0.25)

def q3(x):
    return x.quantile(0.75)

df = pd.read_csv(RAW)

required = [
    "dev_id", "issue_id", "predicted_time_no_ai", "ai_treatment",
    "initial_implementation_time", "post_review_implementation_time"
]
missing_cols = [c for c in required if c not in df.columns]
if missing_cols:
    raise ValueError(f"Colunas ausentes: {missing_cols}")

# O script original dos autores imputa post-review ausente pela média do tratamento.
post_mean = df.groupby("ai_treatment")["post_review_implementation_time"].transform("mean")
df["post_review_implementation_time_imputed"] = (
    df["post_review_implementation_time"].fillna(post_mean)
)

df["total_implementation_time"] = (
    df["initial_implementation_time"]
    + df["post_review_implementation_time_imputed"]
)

if (df["total_implementation_time"] <= 0).any():
    raise ValueError("Tempo total <= 0 impede transformação log.")

df["log_total_implementation_time"] = np.log(df["total_implementation_time"])
df["log_predicted_time_no_ai"] = np.log(df["predicted_time_no_ai"])

# Modelo principal: mesma especificação do pacote de replicação.
model = smf.ols(
    "log_total_implementation_time ~ ai_treatment + log_predicted_time_no_ai",
    data=df,
).fit()

# Erros-padrão agrupados por desenvolvedor, usando aproximação normal, coerente
# com o IC cluster reportado pelo pacote dos autores.
cluster = model.get_robustcov_results(
    cov_type="cluster", groups=df["dev_id"], use_t=False
)

names = model.model.exog_names
idx_ai = names.index("ai_treatment")
beta = float(cluster.params[idx_ai])
se = float(cluster.bse[idx_ai])
p_two = float(cluster.pvalues[idx_ai])

# H1 prévia do projeto: IA REDUZ tempo => beta < 0.
# p unilateral para essa direção:
z = beta / se
p_one_speedup = float(stats.norm.cdf(z))

ratio = float(np.exp(beta))
relative_change = ratio - 1.0
zcrit = stats.norm.ppf(0.975)
ci_beta = (beta - zcrit * se, beta + zcrit * se)
ci_change = (float(np.exp(ci_beta[0]) - 1), float(np.exp(ci_beta[1]) - 1))

desc = (
    df.groupby("ai_treatment")["total_implementation_time"]
      .agg(n="count", media="mean", dp="std", mediana="median", q1=q1, q3=q3)
      .reset_index()
)
desc["condicao"] = desc["ai_treatment"].map({0: "Sem IA", 1: "IA permitida"})
desc = desc[["condicao", "n", "media", "dp", "mediana", "q1", "q3"]]
desc.to_csv(OUT / "tabela_descritiva.csv", index=False)

df.to_csv(CLEAN, index=False)

summary = {
    "n_tarefas": int(len(df)),
    "n_desenvolvedores": int(df["dev_id"].nunique()),
    "n_sem_ia": int((df["ai_treatment"] == 0).sum()),
    "n_com_ia": int((df["ai_treatment"] == 1).sum()),
    "post_review_ausentes_imputados": int(df["post_review_implementation_time"].isna().sum()),
    "beta_log": beta,
    "se_cluster": se,
    "p_bilateral": p_two,
    "p_unilateral_h1_speedup": p_one_speedup,
    "razao_tempo_ia_sem_ia": ratio,
    "variacao_relativa": relative_change,
    "ic95_variacao_relativa": list(ci_change),
}
(OUT / "resultados.json").write_text(
    json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
)

texto = f"""RESULTADO PRINCIPAL
Tarefas: {summary['n_tarefas']}
Desenvolvedores: {summary['n_desenvolvedores']}
Sem IA: {summary['n_sem_ia']}
IA permitida: {summary['n_com_ia']}
Post-review ausentes imputados: {summary['post_review_ausentes_imputados']}

Regressão:
log(tempo_total) ~ ai_treatment + log(tempo_previsto_sem_IA)
Erros-padrão: cluster por desenvolvedor (aproximação normal)

beta_IA = {beta:.6f}
p bilateral = {p_two:.6f}
p unilateral para H1 (IA reduz tempo) = {p_one_speedup:.6f}
razão de tempos = {ratio:.6f}
variação relativa = {relative_change*100:.2f}%
IC95% da variação = [{ci_change[0]*100:.2f}%, {ci_change[1]*100:.2f}%]

Interpretação:
O tempo estimado com IA permitida é {relative_change*100:.1f}% maior, com IC95% de
{ci_change[0]*100:.1f}% a {ci_change[1]*100:.1f}%. A H1 prévia de redução de tempo não
é suportada; o efeito estimado está na direção oposta.
"""
(OUT / "resultado_principal.txt").write_text(texto, encoding="utf-8")

# Figura principal: efeito relativo e IC95%.
fig, ax = plt.subplots(figsize=(5.2, 2.4))
ax.errorbar(
    [relative_change * 100], [0],
    xerr=[[relative_change * 100 - ci_change[0] * 100],
          [ci_change[1] * 100 - relative_change * 100]],
    fmt="o", capsize=5, color="black"
)
ax.axvline(0, linestyle="--", linewidth=1, color="black")
ax.set_yticks([0])
ax.set_yticklabels(["IA permitida"])
ax.set_xlabel("Variação estimada no tempo de implementação (%)")
ax.set_title("Efeito estimado da IA no tempo de implementação (IC95%)")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "figura_efeito.png", dpi=220, bbox_inches="tight")
plt.close(fig)

print(texto)
print("\nDescritiva:")
print(desc.to_string(index=False))

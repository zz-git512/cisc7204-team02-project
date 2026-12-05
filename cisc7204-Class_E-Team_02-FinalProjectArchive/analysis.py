# %%
from pathlib import Path
import json, hashlib, urllib.request, zipfile, io, platform
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import scipy
import statsmodels
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from IPython.display import display
np.random.seed(42)
sns.set_theme(style="whitegrid", palette="colorblind", font_scale=1.05)
OUT = Path("analysis_outputs"); OUT.mkdir(exist_ok=True)
source = Path("movies.csv")
if not source.exists():
    url = "https://www.kaggle.com/api/v1/datasets/download/danielgrijalvas/movies"
    with urllib.request.urlopen(url, timeout=60) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    source.write_bytes(archive.read("movies.csv"))
raw = pd.read_csv(source)
print("Source rows:", len(raw), "Columns:", raw.shape[1])
print("Years:", raw["year"].min(), "to", raw["year"].max())
print("SHA256:", hashlib.sha256(source.read_bytes()).hexdigest())
print("Python", platform.python_version(), "pandas", pd.__version__, "statsmodels", statsmodels.__version__)
display(raw.head())

# %%
data = raw.copy()
for col in ["runtime", "gross", "budget"]:
    data[col] = pd.to_numeric(data[col], errors="coerce")
clean = data.dropna(subset=["runtime", "genre", "gross"]).copy()
clean = clean.loc[(clean.runtime > 0) & (clean.gross > 0)].copy()
labels = ["<=90", "90-120", "120-150", ">150"]
clean["runtime_bin"] = pd.cut(clean.runtime, [0,90,120,150,np.inf], labels=labels, right=True)
clean["primary_genre"] = clean["genre"].astype(str)
valid = clean.primary_genre.value_counts().loc[lambda s:s>=50].index
analysis = clean.loc[clean.primary_genre.isin(valid)].copy()
analysis["log_gross"] = np.log10(analysis.gross)
reg_data = analysis.loc[analysis.budget.notna() & (analysis.budget>0)].copy()
reg_data["log_budget"] = np.log10(reg_data.budget)
populations = pd.DataFrame({"Stage":["Raw", "Basic cleaning", "Genre-qualified analysis", "Positive-budget regression"], "n":[len(raw),len(clean),len(analysis),len(reg_data)]})
populations["Percent of raw"] = 100*populations.n/len(raw)
display(populations.round(2))
print("Genres:", sorted(analysis.primary_genre.unique()))
print("Films >300 minutes retained:", int((analysis.runtime>300).sum()))
assert analysis[["runtime_bin","primary_genre","log_gross"]].notna().all().all()
assert len(analysis)/len(raw)>0.8
populations.to_csv(OUT/"sample_flow.csv",index=False)

# %%
runtime_desc=analysis.groupby("runtime_bin", observed=False).log_gross.agg(["count","mean","std"])
genre_desc=analysis.groupby("primary_genre").log_gross.agg(["count","mean","std"])
cross=pd.crosstab(analysis.runtime_bin,analysis.primary_genre,dropna=False).reindex(labels)
display(runtime_desc.round(4)); display(genre_desc.round(4)); display(cross)
runtime_desc.to_csv(OUT/"runtime_description.csv")
genre_desc.to_csv(OUT/"genre_description.csv")
cross.to_csv(OUT/"runtime_genre_counts.csv")
fig,ax=plt.subplots(figsize=(9,4.8))
ax.bar(labels,runtime_desc["mean"], color="#226B92")
ax.set(ylim=(0,9),xlabel="Runtime in minutes (upper boundary included)",ylabel="Mean log10(gross)",title="Box office by runtime group")
for i,(n,v) in enumerate(zip(runtime_desc["count"],runtime_desc["mean"])):
    ax.text(i,v+0.08,f"{v:.2f}\nn={n:,}",ha="center",fontsize=10)
fig.tight_layout(); fig.savefig(OUT/"runtime_means.png",dpi=180); plt.show()
fig,ax=plt.subplots(figsize=(11,5))
sns.heatmap(cross, annot=True,fmt="d",cmap="Blues",ax=ax,cbar=False)
ax.set(xlabel="Primary genre",ylabel="Runtime group",title="Sample counts by runtime and genre (zero = no observations)")
fig.tight_layout();fig.savefig(OUT/"cell_counts.png",dpi=180);plt.show()

# %%
one_rt=smf.ols("log_gross ~ C(runtime_bin)",analysis).fit()
one_genre=smf.ols("log_gross ~ C(primary_genre)",analysis).fit()
a_rt=anova_lm(one_rt,typ=2);a_genre=anova_lm(one_genre,typ=2)
display(a_rt);display(a_genre)
print(pairwise_tukeyhsd(analysis.log_gross,analysis.runtime_bin.astype(str)).summary())
additive=smf.ols("log_gross ~ C(runtime_bin) + C(primary_genre)",analysis).fit()
interaction=smf.ols("log_gross ~ C(runtime_bin) * C(primary_genre)",analysis).fit()
f_inter,p_inter,df_inter=interaction.compare_f_test(additive)
print("Interaction design columns:",interaction.model.exog.shape[1], "rank:",np.linalg.matrix_rank(interaction.model.exog))
print("Exploratory nested interaction F-test:",f_inter,"p:",p_inter,"df difference:",df_inter)
display(anova_lm(additive,typ=2))
means=analysis.groupby(["runtime_bin","primary_genre"],observed=False).log_gross.mean().unstack().reindex(labels)
fig,ax=plt.subplots(figsize=(10.5,5.5))
for genre in means.columns:
    ax.plot(np.arange(4),means[genre],marker="o",label=genre)
ax.set(xticks=np.arange(4),xticklabels=labels,xlabel="Runtime in minutes (upper boundary included)",ylabel="Mean log10(gross)",title="Runtime and genre: descriptive interaction pattern")
ax.legend(title="Primary genre",bbox_to_anchor=(1.02,1),loc="upper left")
fig.tight_layout();fig.savefig(OUT/"interaction.png",dpi=180);plt.show()
print("No values are imputed for empty cells; lines stop where observations are absent.")

# %%
reg=smf.ols("log_gross ~ C(runtime_bin) + C(primary_genre) + log_budget",reg_data).fit()
robust=reg.get_robustcov_results(cov_type="HC3")
ci=robust.conf_int()
coef=pd.DataFrame({"term":reg.model.exog_names,"coefficient":robust.params,"HC3_SE":robust.bse,"p_HC3":robust.pvalues,"CI_low":ci[:,0],"CI_high":ci[:,1]})
display(coef.round(6));print("n =",int(reg.nobs),"R-squared =",round(reg.rsquared,6))
coef.to_csv(OUT/"regression_HC3.csv",index=False)
print(robust.wald_test_terms(skip_single=False, scalar=True))
print("An increase of 0.1 in a log10 coefficient corresponds to a revenue ratio of 10**0.1, not a 10% increase.")

# %%
bp_lm,bp_p,bp_f,bp_fp=het_breuschpagan(reg.resid,reg.model.exog)
jb=stats.jarque_bera(reg.resid)
print("Breusch-Pagan LM p:",bp_p,"Jarque-Bera p:",jb.pvalue)
fig,axs=plt.subplots(1,2,figsize=(11,4.5))
axs[0].scatter(reg.fittedvalues,reg.resid,alpha=.2,s=8,color="#226B92")
axs[0].axhline(0,color="#A54726",lw=1)
axs[0].set(xlabel="Fitted log10(gross)",ylabel="Residual",title="Budget regression residuals vs fitted")
sm.qqplot(reg.resid,line="s",ax=axs[1],marker=".",alpha=.35)
axs[1].set_title("Budget regression normal Q-Q plot")
fig.tight_layout();fig.savefig(OUT/"regression_diagnostics.png",dpi=180);plt.show()
# Sensitivity: add release year as a linear control; not an inflation adjustment.
sensitivity=smf.ols("log_gross ~ C(runtime_bin) + C(primary_genre) + log_budget + year",reg_data).fit(cov_type="HC3")
print("Sensitivity model with year: n",int(sensitivity.nobs),"R2",sensitivity.rsquared)
print(sensitivity.params.filter(like="runtime_bin"))

# %%
summary={"raw_n":len(raw),"clean_n":len(clean),"analysis_n":len(analysis),"reg_n":len(reg_data),"genres":len(valid),"years":[int(raw.year.min()),int(raw.year.max())],"clean_retention":len(clean)/len(raw)*100,"analysis_retention":len(analysis)/len(raw)*100,"reg_retention":len(reg_data)/len(raw)*100,"runtime_F":float(a_rt.iloc[0]["F"]),"runtime_p":float(a_rt.iloc[0]["PR(>F)"]),"genre_F":float(a_genre.iloc[0]["F"]),"genre_p":float(a_genre.iloc[0]["PR(>F)"]),"interaction_F":float(f_inter),"interaction_p":float(p_inter),"interaction_df":int(df_inter),"interaction_rank":int(np.linalg.matrix_rank(interaction.model.exog)),"R2":float(reg.rsquared),"BP_p":float(bp_p),"JB_p":float(jb.pvalue),"csv_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"runtime_means":runtime_desc["mean"].tolist(),"runtime_counts":runtime_desc["count"].tolist(),"coef":coef.to_dict(orient="records"),"sensitivity_R2":float(sensitivity.rsquared)}
(OUT/"summary.json").write_text(json.dumps(summary,indent=2))
print("Saved summary and evidence to",OUT.resolve())
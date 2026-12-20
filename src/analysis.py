"""India education, 2015–16: descriptive statistics and sampling experiments."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

NAMES = ["Districtwise", "Statewise_Elementary", "Statewise_Secondary"]
CORE = ["DISTNAME","STATNAME","BLOCKS","VILLAGES","CLUSTERS","TOTPOPULAT","OVERALL_LI"]
SAMPLE_SIZES = (5,25,50,100)

def load_inputs(folder):
    folder=Path(folder)
    frames={}; metadata={}; hashes={}
    for kind in NAMES:
        name=f"2015_16_{kind}.csv"
        meta=f"2015_16_{kind}_Metadata.csv"
        for file in (name, meta):
            hashes[file]=hashlib.sha256((folder/file).read_bytes()).hexdigest()
        frames[kind]=pd.read_csv(folder/name,low_memory=False)
        metadata[kind]=pd.read_csv(folder/meta)
    return frames,metadata,hashes

def district_frame(d):
    columns=["STATCD","DISTCD",*CORE,"FEMALE_LIT","MALE_LIT","SCHTOT"]
    d=d[columns].copy()
    if d.duplicated(["STATCD","DISTCD"]).any():
        raise ValueError("Duplicate state/district key")
    for c in ["OVERALL_LI","FEMALE_LIT","MALE_LIT"]:
        if not d[c].dropna().between(0,100).all():
            raise ValueError(f"Unexpected literacy values: {c}")
    eligible=d.dropna(subset=CORE).copy()
    d["gender_gap_pp"]=d.MALE_LIT-d.FEMALE_LIT
    return d,eligible

def simulate(values,sizes=SAMPLE_SIZES,repetitions=10000,seed=2026):
    values=np.asarray(values,dtype=float)
    if values.ndim!=1 or not len(values) or not np.isfinite(values).all():
        raise ValueError("A finite nonempty 1D frame is required")
    mu=values.mean(); sigma=values.std(ddof=0)
    summaries=[]; draws={}
    for n in sizes:
        rng=np.random.default_rng(seed+n)
        means=rng.choice(values,size=(repetitions,n),replace=True).mean(axis=1)
        draws[n]=means
        summaries.append({"sample_size":n,"repetitions":repetitions,"mean_of_means":float(means.mean()),
                          "empirical_se":float(means.std(ddof=1)),"theoretical_se":float(sigma/np.sqrt(n)),
                          "bias_vs_frame":float(means.mean()-mu),"sampling_skewness":float(stats.skew(means,bias=False)),
                          "p025":float(np.quantile(means,.025)),"p975":float(np.quantile(means,.975))})
    return pd.DataFrame(summaries),draws

def state_summary(d,eligible,elementary,secondary):
    g=d.groupby(["STATCD","STATNAME"],as_index=False).agg(district_rows=("DISTCD","size"),
        literacy_available=("OVERALL_LI","count"),mean_district_literacy=("OVERALL_LI","mean"),
        median_district_literacy=("OVERALL_LI","median"),paired_gender_n=("gender_gap_pp","count"),
        mean_district_gender_gap_pp=("gender_gap_pp","mean"))
    g["missing_literacy"]=g.district_rows-g.literacy_available
    g["complete_core_n"]=g.STATCD.map(eligible.groupby("STATCD").size()).fillna(0).astype(int)
    e=elementary[["STATCD","STATNAME","OVERALL_LI","FEMALE_LIT","MALE_LIT","SCHTOT"]].rename(columns={
        "STATNAME":"elementary_state_name","OVERALL_LI":"state_literacy","FEMALE_LIT":"state_female_literacy",
        "MALE_LIT":"state_male_literacy","SCHTOT":"elementary_file_schools"})
    s=secondary[["statcd","statname","literacy_rate","schools","enr_all"]].rename(columns={"statcd":"STATCD",
        "statname":"secondary_state_name","literacy_rate":"secondary_file_literacy","schools":"secondary_file_schools",
        "enr_all":"secondary_file_enrolment"})
    merged=g.merge(e,on="STATCD",how="outer",validate="one_to_one",indicator=True)
    if not merged._merge.eq("both").all(): raise ValueError("Elementary state code mismatch")
    merged=merged.drop(columns="_merge").merge(s,on="STATCD",how="outer",validate="one_to_one",indicator=True)
    if not merged._merge.eq("both").all(): raise ValueError("Secondary state code mismatch")
    merged["state_gender_gap_pp"]=merged.state_male_literacy-merged.state_female_literacy
    return merged.drop(columns="_merge").sort_values("STATCD")

def make_plots(d,e,states,sampling,draws,out):
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({"svg.fonttype":"none","axes.spines.top":False,"axes.spines.right":False,
                         "font.family":"DejaVu Sans"})
    navy,teal,orange="#164B73","#128377","#B65C26"
    def save(fig,name):
        fig.tight_layout();fig.savefig(out/name,bbox_inches="tight",metadata={"Date":None});plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.5))
    sns.histplot(e.OVERALL_LI,bins=22,ax=ax,color=navy)
    ax.axvline(e.OVERALL_LI.mean(),color=orange,linestyle="--",label=f"Mean {e.OVERALL_LI.mean():.2f}%")
    ax.set(xlabel="District literacy (%)",ylabel="Eligible districts",title="Distribution of district literacy | Census 2011 field")
    ax.legend();save(fig,"district_literacy.svg")
    fig,ax=plt.subplots(figsize=(8,3.1));sns.boxplot(x=e.OVERALL_LI,color="#A4CCD7",ax=ax)
    ax.set(xlabel="District literacy (%)",title="District literacy | statistical spread and outliers");save(fig,"literacy_boxplot.svg")
    low=states.sort_values("state_literacy").head(8);high=states.sort_values("state_literacy").tail(8)
    sel=pd.concat([low,high]).sort_values("state_literacy")
    fig,ax=plt.subplots(figsize=(9,6.8))
    bars=ax.barh(sel.elementary_state_name,sel.state_literacy,color=[orange]*8+[teal]*8)
    ax.bar_label(bars,fmt="%.1f",padding=3,fontsize=9)
    ax.set(xlim=(0,104),xlabel="Reported state literacy (%)",title="Eight lowest and eight highest reported state literacy values")
    save(fig,"state_literacy.svg")
    top=states.nlargest(12,"state_gender_gap_pp").sort_values("state_gender_gap_pp")
    fig,ax=plt.subplots(figsize=(8,5.5))
    bars=ax.barh(top.elementary_state_name,top.state_gender_gap_pp,color=navy)
    ax.bar_label(bars,fmt="%.1f",padding=3,fontsize=9)
    ax.set(xlim=(0,top.state_gender_gap_pp.max()*1.2),xlabel="Male minus female literacy (percentage points)",title="Largest reported state literacy gaps")
    save(fig,"gender_gap.svg")
    top=states.nlargest(12,"district_rows").sort_values("district_rows")
    fig,ax=plt.subplots(figsize=(8.1,5.6))
    ax.barh(top.STATNAME,top.literacy_available,color=teal,label="Literacy present")
    ax.barh(top.STATNAME,top.missing_literacy,left=top.literacy_available,color=orange,label="Missing")
    ax.set(xlabel="District rows",title="District coverage | 12 largest groups");ax.legend();save(fig,"coverage.svg")
    fig,axs=plt.subplots(2,2,figsize=(10,7),sharex=True)
    mu=e.OVERALL_LI.mean()
    for ax,(n,means) in zip(axs.flat,draws.items()):
        se=means.std(ddof=1)
        ax.hist(means,bins=30,density=True,color=navy,alpha=.68)
        grid=np.linspace(mu-15,mu+15,400)
        ax.plot(grid,stats.norm.pdf(grid,mu,se),color=orange,linewidth=1.6)
        ax.axvline(mu,color="#303030",linestyle="--",linewidth=1)
        ax.set(title=f"n = {n} | SE {se:.2f}",xlabel="Sample mean (%)",ylabel="Density",xlim=(mu-15,mu+15))
    fig.suptitle("Sampling distributions: 10,000 draws per sample size",fontweight="bold")
    save(fig,"sampling_distributions.svg")
    fig,ax=plt.subplots(figsize=(8,4.5))
    ax.plot(sampling.sample_size,sampling.empirical_se,"o-",color=navy,label="Simulated SE")
    ax.plot(sampling.sample_size,sampling.theoretical_se,"s--",color=orange,label="σ / √n")
    ax.set(xlabel="Sample size",ylabel="Standard error (percentage points)",title="Standard error decreases with sample size");ax.legend()
    save(fig,"standard_error.svg")

def run(folder,out):
    out=Path(out)
    for directory in ["results","visualizations","tableau"]: (out/directory).mkdir(parents=True,exist_ok=True)
    f,m,hashes=load_inputs(folder)
    d,e=district_frame(f["Districtwise"])
    state=state_summary(d,e,f["Statewise_Elementary"],f["Statewise_Secondary"])
    sampling,draws=simulate(e.OVERALL_LI.to_numpy())
    v=e.OVERALL_LI; q1,q3=v.quantile([.25,.75]);iqr=q3-q1
    paired=d.dropna(subset=["FEMALE_LIT","MALE_LIT"])
    s={"academic_year":str(f["Districtwise"].AC_YEAR.iloc[0]),"literacy_reference":"Census 2011 (source metadata)",
       "file_shapes":{k:list(x.shape) for k,x in f.items()},
       "metadata_shapes":{k:list(x.shape) for k,x in m.items()},"input_sha256":hashes,
       "district_rows":len(d),"eligible_core_rows":len(e),"excluded_incomplete_core":len(d)-len(e),
       "jurisdictions":int(d.STATCD.nunique()),"missing_core":d[CORE].isna().sum().astype(int).to_dict(),
       "mean_literacy":float(v.mean()),"median_literacy":float(v.median()),"sample_sd":float(v.std(ddof=1)),
       "frame_sd":float(v.std(ddof=0)),"min_literacy":float(v.min()),"max_literacy":float(v.max()),
       "q1":float(q1),"q3":float(q3),"iqr":float(iqr),
       "iqr_lower":float(q1-1.5*iqr),"iqr_upper":float(q3+1.5*iqr),
       "iqr_flags":int((~v.between(q1-1.5*iqr,q3+1.5*iqr)).sum()),
       "paired_gender_n":len(paired),"mean_paired_district_gender_gap_pp":float(paired.gender_gap_pp.mean()),
       "matched_state_rows":len(state),"secondary_missing_literacy":int(state.secondary_file_literacy.isna().sum()),
       "state_gender_gap_largest":state.loc[state.state_gender_gap_pp.idxmax(),["elementary_state_name","state_gender_gap_pp"]].to_dict(),
       "state_gender_gap_smallest":state.loc[state.state_gender_gap_pp.idxmin(),["elementary_state_name","state_gender_gap_pp"]].to_dict(),
       "sampling_design":"iid draws with replacement from 634 complete-case districts; empirical frame only",
       "seed_base":2026}
    (out/"results/summary.json").write_text(json.dumps(s,indent=2)+"\n")
    d[["OVERALL_LI","FEMALE_LIT","MALE_LIT","BLOCKS","VILLAGES","CLUSTERS","SCHTOT","gender_gap_pp"]].describe().to_csv(out/"results/descriptive_statistics.csv")
    state.to_csv(out/"results/state_summary.csv",index=False,float_format="%.8f")
    sampling.to_csv(out/"results/sampling_summary.csv",index=False,float_format="%.8f")
    state[["STATCD","elementary_state_name","district_rows","literacy_available","state_literacy","state_gender_gap_pp"]].to_csv(out/"tableau/state_indicators.csv",index=False,float_format="%.8f")
    make_plots(d,e,state,sampling,draws,out/"visualizations")
    return s,sampling

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,default=Path("data"))
    parser.add_argument("--out",type=Path,default=Path("."))
    args=parser.parse_args();s,t=run(args.data,args.out);print(json.dumps(s,indent=2));print(t.to_string(index=False))

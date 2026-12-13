import sys; sys.path.insert(0,'scripts')
import e5_rescue_layer as e
import pandas as pd
if __name__ == '__main__':
    jobs=[{"case":"C1 backhaul","dep":d,"seed":sd,"s_list":[0.1,0.35,0.5],"grid":[(0.0,0.0,"v4 h0"),(1.0,0.0,"v4 h1")],"variant":v,**({"power":{"nr_lean_sleep":"light"}} if v=="light" else {})}
          for v in ("micro","light") for d in ("A","B") for sd in range(1,11)]
    df=e._pool(jobs)
    df=df[df.policy.isin(["v3","v4 h0","v4 h1"])]
    print(df.groupby(["variant","dep","s","policy"])[["ph_share_pct","rescue_dark_24h","dark4g_24h","nr_site_h"]].mean().round(1).to_string())
    
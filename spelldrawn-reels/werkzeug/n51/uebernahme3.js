const M={halle:0,pilze:1,schmiede:2,geister:3,gruft:4,dom:5};for(const k in M)F.SZ['o3_'+k]={...F.SZ['t3_'+M[k]],n:44,hell:1.25};return Object.keys(M).map(k=>F.SZ['o3_'+k].n).join()

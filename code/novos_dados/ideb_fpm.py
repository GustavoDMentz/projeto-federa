"""C20: Ideb e FPM na mesma cidade. Segue docs/auditoria/novos_dados/especificacoes_antes_dos_resultados.md."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
B = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(B / "code"))
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from federa import fase6_dados as D, fase6_rdd as R, fase6_pos_auditoria as P

def exposicao(n=2):
    k = D.ler("coeficientes_2008_2025"); k = k[(k.coef_regra < 3.8) & ~k.nota_judicial.astype(bool)]; k = k.assign(z=R.dente(k["pop"]), t=np.log(k.coef_implicito), lp=np.log(k["pop"])); L = []
    for a in range(2009, 2026, 2):
        q = k[k.ano.between(a - n + 1, a)]; g = q.groupby("cod_ibge"); m = g[["z", "t", "lp"]].mean()[g.size() == n]; L.append(m.assign(uf=g.uf.first(), ano=a))
    return pd.concat(L).reset_index()
def montar(ideb, rede, etapa, e):
    q = ideb[(ideb.rede == rede) & (ideb.etapa == etapa)].drop(columns="uf"); d = e.merge(q, on=["cod_ibge", "ano"], how="left"); d["tem"] = d.ideb.notna().astype(float); d["g"] = d.uf + d.ano.astype(str); d["per"] = d.cod_ibge.astype(str) + np.where(d.ano < 2019, "a", "b"); return d
def janela(d, anos): d = d[d.ano.isin(anos)]; return d[d.groupby("cod_ibge").lp.transform("mean").between(*P.FAIXA)]
def um(a):
    rot, d, y, kw = a; x = P.estimar(d, y, **kw); v = d[y].astype(float)
    for c in ("efeito_10pct", "ep", "ic_inf", "ic_sup"): x[c] /= 100          # `estimar` devolve 100 x log; aqui o resultado está em nível
    return dict(rot, variavel=y, **x, menor_efeito_detectavel=2.8 * x["ep"], media=v.mean(), dp=v.std())
if __name__ == "__main__":
    I = pd.read_parquet(B / "processed/novos_dados/ideb_longo.parquet"); A = [2015, 2017, 2019, 2021]; e2, e4 = exposicao(2), exposicao(4); T = []
    seg = e2.assign(ano=e2.ano - 2)[["cod_ibge", "ano", "z", "t", "lp"]].rename(columns={c: c + "_seg" for c in ("z", "t", "lp")})
    for et in ("iniciais", "finais"):
        m = montar(I, "Municipal", et, e2); d = janela(m, A); r = lambda papel, esp: dict(etapa=et, papel=papel, especificacao=esp); add = lambda papel, esp, d, y="ideb", **k: T.append((r(papel, esp), d, y, k))
        add("principal", "Ideb, rede municipal, 2015 a 2021", d); add("secundário", "Nota (Saeb padronizado)", d, "nota"); add("secundário", "Rendimento (aprovação, 0 a 1)", d, "rendimento")
        add("secundário", "Exposição de quatro anos", janela(montar(I, "Municipal", et, e4), A)); add("secundário", "Sem 2021", d[d.ano < 2021]); add("secundário", "Só dentro dos períodos", d, unid="per"); add("secundário", "Reta própria de cada cidade", d, tendencia=True); add("secundário", "2009 a 2021", janela(m, range(2009, 2022, 2))); add("secundário", "Erro agrupado por Estado", d, grupo="uf")
        f = d[d.ano < 2021].merge(seg, on=["cod_ibge", "ano"]); add("validade", "FPM do biênio seguinte sobre o Ideb de hoje", f.assign(z0=f.z, l0=f.lp).drop(columns=["z", "t", "lp"]).rename(columns={"z_seg": "z", "t_seg": "t", "lp_seg": "lp"}), ctrl=("z0", "l0"))
        add("validade", "Rede estadual da mesma cidade", janela(montar(I, "Estadual", et, e2), A)); add("validade", "Chance de ter Ideb", d, "tem")
    with ProcessPoolExecutor(3) as ex: t = pd.DataFrame(list(ex.map(um, T)))
    t["p_holm"] = np.nan; p = t.papel == "principal"; t.loc[p, "p_holm"] = R.holm(t.p_valor[p]); t.to_csv(B / "processed/novos_dados/ideb_fpm.csv", index=False)
    pd.set_option("display.width", 250); print(t[["etapa", "papel", "especificacao", "efeito_10pct", "ep", "ic_inf", "ic_sup", "p_valor", "p_sinais_por_estado", "p_holm", "menor_efeito_detectavel", "F_primeiro_estagio", "n", "municipios", "media", "dp"]].round(4).to_string())

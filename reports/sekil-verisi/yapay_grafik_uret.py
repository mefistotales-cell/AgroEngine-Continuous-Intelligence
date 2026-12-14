import json,random,matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
random.seed(2026); dogru={}
stiller=["ggplot","bmh","classic","seaborn-v0_8-whitegrid","default"]
def kaydet(ad,fig,veri,baslik):
    fig.text(0.08,0.01,baslik,fontsize=10); fig.savefig(f"sinav/{ad}.pdf"); plt.close(fig); dogru[ad]=veri
for i in range(15):
    plt.style.use(random.choice(stiller))
    n=random.randint(3,7); kat=[random.choice(["Kontrol","N1","N2","Malç","Damla","Ç","K"])+str(j) for j in range(n)]
    olcek=random.choice([1,5,50,250]); v=[round(random.uniform(1,9)*olcek,2) for _ in range(n)]
    fig,ax=plt.subplots(figsize=(random.uniform(4,7),random.uniform(3,4.5)))
    ax.bar(kat,v,color=random.choice(["#4c72b0","#55a868","0.5","#c44e52"]),edgecolor="black",linewidth=0.6,
           yerr=[x*0.05 for x in v] if i%2 else None,capsize=3,label="Verim")
    if i%3==0: ax.tick_params(length=0); ax.yaxis.grid(True)
    if i%4==0: ax.set_ylim(min(v)*0.5,max(v)*1.15)
    if i%5==0: ax.legend()
    ax.set_ylabel("Verim (kg/da)")
    kaydet(f"s_cubuk{i}",fig,{"tur":"cubuk","seriler":[dict(zip(kat,v))]},f"Şekil {i+1}. Uygulamalara göre verim")
for i in range(8):
    plt.style.use(random.choice(stiller))
    xs=sorted(random.sample(range(1,60),7)); ys=[round(random.uniform(0,3),3) for _ in xs]
    fig,ax=plt.subplots(figsize=(5.5,3.8)); ax.plot(xs,ys,random.choice(["s","o","^","D"]),markersize=5,color="k",linestyle="--" if i%2 else "none")
    ax.set_xlabel("Gün"); kaydet(f"s_nokta{i}",fig,{"tur":"nokta","noktalar":list(zip(xs,ys))},f"Figure {i+1}. Soil moisture")
json.dump(dogru,open("sinav/dogru.json","w"),ensure_ascii=False); print(len(dogru))

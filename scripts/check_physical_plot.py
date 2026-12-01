import pathlib,csv,json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=pathlib.Path('results/C2');rows=list(csv.DictReader((p/'physical/raw.csv').open()));methods=list(dict.fromkeys(r['method'] for r in rows));data=[]
f,axes=plt.subplots(1,2,figsize=(10,4))
for rec,ax in enumerate(axes):
    for m in methods:
        xs=[0,5,10,20,50,100];ys=[]
        for x in xs:
            vals=[float(r['J']) for r in rows if r['budget']=='200' and r['method']==m and r['recurrence']==str(rec) and r['offset']==str(x)]
            ys.append(float(np.mean(vals)))
        line,=ax.plot(xs,ys,marker='.',label=m)
        assert np.array_equal(line.get_ydata(),np.array(ys))
        data.append({'recurrence':rec,'method':m,'x':xs,'J':ys})
    if rec==0:ax.set_yscale('log')
    else:ax.ticklabel_format(axis='y',style='plain',useOffset=False)
    ax.set_xlabel('New transitions');ax.set_title('New regimes (log scale)' if rec==0 else 'Returning regimes (linear zoom)')
    ax.set_ylabel('Mean native 30-step cost')
axes[0].set_ylabel('Mean native 30-step cost');axes[1].legend(fontsize=7)
f.suptitle('EXPLORATORY Pendulum: source 200; true-parameter LQR is not nonlinear optimum');f.tight_layout()
f.savefig(p/'figures/pendulum_adaptation_checked.png');(p/'physical_plot_data.json').write_text(json.dumps(data,indent=2));print(json.dumps(data))

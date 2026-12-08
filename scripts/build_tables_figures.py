"""Genera las tablas CSV y las figuras del repositorio a partir del registro de Fusion.
Uso: python scripts/build_tables_figures.py  (requiere openpyxl, matplotlib)"""
import csv, pathlib, openpyxl
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]
XL = ROOT / 'data' / 'Registro_datos_Fusion_TDG.xlsx'
F, MASS = 11.8, {'Original': 48.473, 'Generativo': 37.659}
wb = openpyxl.load_workbook(XL, data_only=True)
ws = wb['Matriz_simulaciones']
rows = []
for r in ws.iter_rows(min_row=9, max_row=32, values_only=True):
    arm, fn, st, case, joint = r[:5]
    s = r[7:11]; uy = sum(s) / 4
    rows.append(dict(arm=arm, fusion_file=fn, study=st, load_case=case, joint=joint,
                     elements=r[5], probe1_tip=s[0], probe2_root=s[1], probe3_side=s[2], probe4_side=s[3],
                     uy_axis_mm=round(uy, 4), ux_axis_mm=r[12], uz_axis_mm=r[13],
                     vm_max_MPa=r[16], vm_max_location=r[17], reaction_N=r[21], report=r[24]))
with open(ROOT / 'data' / 'campaign_24_configurations.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# comparison table
get = lambda a, c, j: next(x['uy_axis_mm'] for x in rows if x['arm'] == a and x['load_case'] == c and x['joint'] == j)
cmp_rows = []
for j in ['U1', 'U2', 'U3']:
    for c in ['T', 'T+', 'T-', 'L']:
        o, g = get('Original', c, j), get('Generativo', c, j)
        load = F if c != 'L' else 8.8
        ko, kg = load / o, load / g
        cmp_rows.append(dict(load_case=c, joint=j, uy_reference_mm=o, uy_redesigned_mm=g,
                             displacement_ratio=round(o / g, 2),
                             k_reference_N_per_mm=round(ko, 3), k_redesigned_N_per_mm=round(kg, 3),
                             specific_stiffness_ratio=round((kg / MASS['Generativo']) / (ko / MASS['Original']), 2),
                             reference_meets_2mm=('n/a' if c == 'L' else ('yes' if o <= 2 else 'no')),
                             redesigned_meets_2mm=('n/a' if c == 'L' else ('yes' if g <= 2 else 'no'))))
with open(ROOT / 'data' / 'comparison_reference_vs_redesigned.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(cmp_rows[0])); w.writeheader(); w.writerows(cmp_rows)
# mesh table
wm = wb['Independencia_malla']
with open(ROOT / 'data' / 'mesh_independence_T_U1.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['arm', 'requested_size_mm', 'elements', 'nodes', 'volume_mm3', 'h_mm', 'uy_axis_mm', 'vm_peak_MPa', 'vm_lattice_node_MPa', 'worst_aspect', 'worst_jacobian', 'solver_file'])
    for r in wm.iter_rows(min_row=2, max_row=7, values_only=True):
        w.writerow([r[0], r[1], r[2], r[3], r[4], round(r[5], 3), r[6], r[7], r[8], r[9], r[10], r[11]])

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.linewidth': 0.8})
# Figure A: Uy by case and joint
fig, axs = plt.subplots(1, 3, figsize=(10, 3.2), dpi=300, sharey=True)
x = np.arange(4); wdt = 0.36; cases = ['T', 'T+', 'T-', 'L']
for ax, j in zip(axs, ['U1', 'U2', 'U3']):
    o = [get('Original', c, j) for c in cases]; g = [get('Generativo', c, j) for c in cases]
    ax.bar(x - wdt / 2 - 0.01, o, wdt, color='white', edgecolor='black', lw=0.8, label='Reference arm (48.5 g)')
    ax.bar(x + wdt / 2 + 0.01, g, wdt, color='0.25', edgecolor='black', lw=0.8, label='Redesigned arm (37.7 g)')
    for xi, v in zip(x, o): ax.text(xi - wdt / 2, v + 0.08, f'{v:.2f}', ha='center', fontsize=6.5)
    for xi, v in zip(x, g): ax.text(xi + wdt / 2, v + 0.08, f'{v:.2f}', ha='center', fontsize=6.5)
    ax.axhline(2, color='black', ls='--', lw=0.8, label='2 mm requirement')
    ax.set_xticks(x); ax.set_xticklabels(['T', 'T+', 'T−', 'L']); ax.set_title(f'Joint {j}', fontsize=9, loc='left')
    ax.set_ylim(0, 7); ax.grid(axis='y', lw=0.3, color='0.85'); ax.set_axisbelow(True); ax.set_xlabel('Load case')
axs[0].set_ylabel('Motor-axis displacement $U_y$ (mm)')
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, frameon=False, ncol=3, loc='upper center', bbox_to_anchor=(0.5, 1.02))
fig.tight_layout(rect=(0, 0, 1, 0.92))
for e in ['png', 'pdf']: fig.savefig(ROOT / 'figures' / f'Fig_campaign_Uy_U1_U2_U3.{e}')
plt.close(fig)
# Figure B: advantage by joint
fig, ax = plt.subplots(figsize=(5.2, 3.2), dpi=300)
mk = {'T': 'o', 'T+': 's', 'T-': '^', 'L': 'D'}
for c in cases:
    vals = [next(r['specific_stiffness_ratio'] for r in cmp_rows if r['load_case'] == c and r['joint'] == j) for j in ['U1', 'U2', 'U3']]
    ax.plot([1, 2, 3], vals, marker=mk[c], color='black', lw=1, ms=5, mfc='white' if c in ('T+', 'L') else 'black', label=c.replace('-', '−'))
    dy = {'T': -0.7, 'L': 0.7}.get(c, 0)
    ax.text(3.08, vals[-1] + dy, f'{c.replace("-", "−")}: {vals[-1]:.1f}', va='center', fontsize=7)
ax.axhline(1, color='0.5', ls=':', lw=0.8); ax.text(1.0, 1.4, 'parity', fontsize=7, color='0.4')
ax.set_xticks([1, 2, 3]); ax.set_xticklabels(['U1\nfixed faces', 'U2\nbolt holes', 'U3\nplates + contact']); ax.set_xlim(0.8, 3.55)
ax.set_ylabel('Specific stiffness ratio\n(redesigned / reference)'); ax.set_ylim(0, 23)
ax.legend(title='Load case', frameon=False, fontsize=7, title_fontsize=7, loc='upper right'); ax.grid(axis='y', lw=0.3, color='0.85')
fig.tight_layout()
for e in ['png', 'pdf']: fig.savefig(ROOT / 'figures' / f'Fig_applicability_map.{e}')
plt.close(fig)
print('ok')

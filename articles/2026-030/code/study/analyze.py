"""Tables (results/*.csv) and figures (figures/*.png) from the run files. SIMULATED."""
import csv, glob, json, os, sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from q5lib import WORK, db
HERE = os.environ.get('Q5_OUT', 'out')          # tables go to HERE/results, quick-look figures to HERE/figures
for folder in ('results', 'figures'): os.makedirs(f'{HERE}/{folder}', exist_ok=True)
rms = lambda e: float(np.sqrt(np.mean(np.square(e))))
LABEL = {'C0': 'C0 channel SRS alone', 'C0q': 'C0q same, richer wavelets', 'C5': 'C5 + energy centroids', 'C1': 'C1 + delay, sign', 'C1b': 'C1b + delay, sign by band',
         'C6': 'C6 + shared timing, sign', 'C2r': 'C2r + rigid motions', 'C2s': 'C2s + pair sums only', 'C2': 'C2 + pair sums, differences', 'C3': 'C3 + 64 directions',
         'C3o': 'C3o + article mode directions', 'P0': 'P0 package default', 'floor': 'one-waveform floor'}


def table(name, rows):
    with open(f'{HERE}/results/{name}.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, rows[0].keys()); w.writeheader()
        w.writerows({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in rows)
    print('\n==', name); print(' | '.join(rows[0]))
    for r in rows: print(' | '.join(f'{v:.2f}' if isinstance(v, float) else str(v) for v in r.values()))


def e1():
    rows, tol = [], []
    for name in ('A', 'B0'):
        if not os.path.exists(f'{WORK}/e1_{name}.json'): continue
        d = json.load(open(f'{WORK}/e1_{name}.json'))
        keys = sorted({(r['pulses'], r['change'], r['output']) for r in d['size']})
        for k in keys:
            s = [r for r in d['size'] if (r['pulses'], r['change'], r['output']) == k]
            rows.append(dict(model=name, pulses=k[0], change=k[1], output=k[2], events=len(s), range_5_95_median_output_db=float(np.mean([r['range_median'] for r in s])),
                             lowest_event=min(r['range_median'] for r in s), highest_event=max(r['range_median'] for r in s),
                             range_5_95_p95_output_db=float(np.mean([r['range_p95'] for r in s])), largest_full_range_db=max(r['full_max'] for r in s)))
        for ms in sorted({r['delay_ms'] for r in d['delay']}):
            s = [r for r in d['delay'] if r['delay_ms'] == ms]
            tol.append(dict(model=name, delay_error_ms=ms, one_sample_ms=1000 / {'A': 32768, 'B0': 16384}[name], stress_rms_db=float(np.sqrt(np.mean([r['rms_db'] ** 2 for r in s]))), stress_p95_abs_db=float(np.mean([r['p95_abs_db'] for r in s]))))
    if rows: table('e1_size', rows); table('e1_delay_error', tol)
    return tol


def e2():
    rows, pred, store = [], [], {}
    for name in ('A', 'B0', 'B1'):
        files = [np.load(f, allow_pickle=True) for f in sorted(glob.glob(f'{WORK}/e2_{name}_*.npz'))]
        if not files: continue
        ns = int(files[0]['n_stress'])
        pe, al, par, coh = (np.concatenate([f[k].ravel() for f in files]) for k in ('predict', 'alone', 'par', 'coh'))
        pred.append(dict(model=name, events=len(files), predicted_rms_db=rms(pe), predicted_p95_abs_db=float(np.percentile(np.abs(pe), 95)), mean_db=float(pe.mean()), ignoring_pairs_rms_db=rms(al),
                         ignoring_pairs_p95_abs_db=float(np.percentile(np.abs(al), 95)), square_sum_p5=float(np.percentile(par, 5)), square_sum_p50=float(np.median(par)), square_sum_p95=float(np.percentile(par, 95)),
                         index_abs_median=float(np.median(np.abs(coh))), index_abs_p95=float(np.percentile(np.abs(coh), 95))))
        for kind in LABEL:
            meta = [[m for m in f['meta'] if m[0] == kind] for f in files]
            tried = sum(map(len, meta)); good = [[m for m in ms if m[2] != 'nan'] for ms in meta]
            if not sum(map(len, good)): continue
            for z in ('own', 'matched'):
                E = [np.stack([f[f'{kind}_{m[1]}_{z}'] for m in ms]) for f, ms in zip(files, good) if ms]
                for part, cut in (('stress', slice(0, ns)), ('acc', slice(ns, None))):
                    e = [x[:, cut] for x in E]; every = np.concatenate([x.ravel() for x in e]); per = [rms(x) for x in e]
                    sd = [float(np.median(x.std(0, ddof=1))) for x in e if len(x) > 1]
                    if (z, part) == ('own', 'stress'): store[name, kind] = np.array([np.nan] * 0 + per)
                    rows.append(dict(model=name, damping=z, output=part, candidate=kind, events=len(e), sets=sum(map(len, e)), tried=tried, rms_db=rms(every), lowest_event=min(per), highest_event=max(per), bias_db=float(every.mean()),
                                     p5_db=float(np.percentile(every, 5)), p95_db=float(np.percentile(every, 95)), spread_sd_db=float(np.mean(sd)) if sd else float('nan'), within_3db=float(np.mean(np.abs(every) < 3)),
                                     own_spec_rms_db=float(np.mean([float(m[2]) for ms in good for m in ms])), other_directions_rms_db=float('nan') if kind == 'floor' else rms(np.concatenate([f[f'{kind}_{m[1]}_dirs'].ravel() for f, ms in zip(files, good) for m in ms]))))
    if not rows: return
    table('e2_narrowing', rows); table('e2_prediction', pred)
    names = [n for n in ('A', 'B0', 'B1') if (n, 'C0') in store]; kinds = [k for k in LABEL if ('A', k) in store]
    fig, ax = plt.subplots(figsize=(9, 5)); y = np.arange(len(kinds))
    for i, n in enumerate(names):
        v = [store.get((n, k), np.array([np.nan])) for k in kinds]
        ax.errorbar([rms(a) for a in v], y + 0.2 * (i - 1), xerr=[[max(rms(a) - np.min(a), 0) for a in v], [max(np.max(a) - rms(a), 0) for a in v]], fmt='osD'[i], ls='none', capsize=3, mfc=['k', 'w', '0.6'][i], color='k', label={'A': 'box and component', 'B0': 'benchmark frame s00', 'B1': 'benchmark frame s01'}[n])
    ax.set_yticks(y, [LABEL[k] for k in kinds]); ax.invert_yaxis(); ax.set_xlim(0); ax.grid(axis='x', alpha=0.4); ax.set_xlabel('Interior peak stress error, dB rms (bars: lowest and highest event)'); ax.legend(); ax.set_title('SIMULATED: what each specification leaves free inside')
    fig.tight_layout(); fig.savefig(f'{HERE}/figures/e2_narrowing.png', dpi=140); plt.close(fig)


def e3():
    rows, real = [], []
    for name in ('A', 'B0'):
        files = [np.load(f, allow_pickle=True) for f in sorted(glob.glob(f'{WORK}/e3_{name}_*.npz'))]
        if not files: continue
        ns = int(files[0]['n_stress'])
        real.append(dict(model=name, draws=len(files), sum_over_triangle_share=float(np.mean([f['over_sum'].mean() for f in files])), pair_under_channel_share=float(np.mean([f['under'].mean() for f in files]))))
        for kind in ('C0', 'C2', 'C0env', 'C2env', 'P0'):
            keys = [(f, k) for f in files for k in f.files if k.startswith(f'{kind}_') and not k.endswith('_err')]
            tried = 6 * len(files) if kind != 'P0' else len(files)
            if not keys: rows.append(dict(model=name, output='both', specification=kind, sets=0, tried=tried, **dict.fromkeys(('coverage', 'coverage_lowest_set', 'coverage_highest_set', 'median_over_p95_db', 'p5_db', 'p95_db', 'spread_sd_db', 'own_spec_rms_db'), float('nan')))); continue
            for part, cut in (('stress', slice(0, ns)), ('acc', slice(ns, None))):
                E = np.array([f[k][cut] for f, k in keys]); cov = (E >= 0).mean(1)
                sd = [np.median(np.std([f[k][cut] for g, k in keys if g is f], axis=0, ddof=1)) for f in files] if kind != 'P0' else [float('nan')]
                res = [float(m[2]) for f in files for m in f['meta'] if m[0] == kind and m[2] != 'nan']
                rows.append(dict(model=name, output=part, specification=kind, sets=len(E), tried=tried, coverage=float(cov.mean()), coverage_lowest_set=float(cov.min()), coverage_highest_set=float(cov.max()), median_over_p95_db=float(np.median(E)),
                                 p5_db=float(np.percentile(E, 5)), p95_db=float(np.percentile(E, 95)), spread_sd_db=float(np.mean(sd)), own_spec_rms_db=float(np.mean(res)) if res else float('nan')))
    if rows: table('e3_envelope', rows); table('e3_consistency', real)


def e2b():
    rows, store = [], {}
    for name in ('A', 'B0', 'B1'):
        files = [np.load(f, allow_pickle=True) for f in sorted(glob.glob(f'{WORK}/x2_{name}_*.npz'))]
        if not files: continue
        ns = int(files[0]['n_stress'])
        for kind in [c + v for c in ('C0', 'C2') for v in ('', 'd', 'q', 'dq')] + ['floor', 'floordq']:
            meta = [[m for m in f['meta'] if m[0] == kind] for f in files]; tried = sum(map(len, meta)); good = [[m for m in ms if m[2] != 'nan'] for ms in meta]
            for part, cut in (('stress', slice(0, ns)), ('acc', slice(ns, None))):
                e = [np.stack([f[f'{kind}_{m[1]}'][cut] for m in ms]) for f, ms in zip(files, good) if ms]
                if not e: rows.append(dict(model=name, output=part, candidate=kind, events=0, sets=0, tried=tried, **dict.fromkeys(('rms_db', 'lowest_event', 'highest_event', 'bias_db', 'p5_db', 'p95_db', 'spread_sd_db', 'own_spec_rms_db', 'own_spec_worst_db'), float('nan')))); continue
                every = np.concatenate([x.ravel() for x in e]); per = [rms(x) for x in e]; store[name, part, kind] = per
                rows.append(dict(model=name, output=part, candidate=kind, events=len(e), sets=sum(map(len, e)), tried=tried, rms_db=rms(every), lowest_event=min(per), highest_event=max(per), bias_db=float(every.mean()), p5_db=float(np.percentile(every, 5)), p95_db=float(np.percentile(every, 95)),
                                 spread_sd_db=float(np.mean([np.median(x.std(0, ddof=1)) for x in e if len(x) > 1])), own_spec_rms_db=float(np.mean([float(m[2]) for ms in good for m in ms])), own_spec_worst_db=float(np.mean([float(m[3]) for ms in good for m in ms]))))
    if not rows: return
    table('e2b_extended', rows)
    names = [n for n in ('A', 'B0', 'B1') if (n, 'stress', 'C0') in store]; fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True); kinds = ['C0', 'C0dq', 'C2', 'C2d', 'C2q', 'C2dq', 'floordq']
    lab = ['C0 channel SRS', 'C0, wide + Q 50', 'C2 + sums, differences', 'C2, two octaves lower', 'C2, + Q 50', 'C2, both', 'one-waveform floor, both']
    for ax, part in zip(axs, ('stress', 'acc')):
        for i, n in enumerate(names):
            v = [store.get((n, part, k), [np.nan]) for k in kinds]
            ax.errorbar([rms(a) for a in v], np.arange(len(kinds)) + 0.2 * (i - 1), xerr=[[rms(a) - min(a) for a in v], [max(a) - rms(a) for a in v]], fmt='osD'[i], ls='none', capsize=3, color='k', mfc=['k', 'w', '0.6'][i], label={'A': 'box and component', 'B0': 'benchmark frame s00', 'B1': 'benchmark frame s01'}[n])
        ax.set_yticks(range(len(kinds)), lab); ax.set_xlim(0); ax.grid(axis='x', alpha=0.4); ax.set_xlabel('Interior peak ' + {'stress': 'stress', 'acc': 'acceleration'}[part] + ' error, dB rms')
    axs[0].invert_yaxis(); h, l = axs[1].get_legend_handles_labels(); fig.suptitle('SIMULATED: channel and pair spectra, extended down in frequency and to a second damping'); fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.legend(h, l, loc='lower center', ncol=3, fontsize=9); fig.savefig(f'{HERE}/figures/e2b_extended.png', dpi=140); plt.close(fig)


def e3b():
    rows, real = [], []
    for name in ('A', 'B0'):
        files = [np.load(f, allow_pickle=True) for f in sorted(glob.glob(f'{WORK}/x3_{name}_*.npz'))]
        if not files: continue
        ns = int(files[0]['n_stress']); real.append(dict(model=name, draws=len(files), over_triangle=float(np.mean([f['over'].mean() for f in files])), over_triangle_dq=float(np.mean([f['overdq'].mean() for f in files])), under_channel=float(np.mean([f['under'].mean() for f in files])), under_channel_dq=float(np.mean([f['underdq'].mean() for f in files]))))
        for kind in ('C0', 'C2', 'C0dq', 'C2dq'):
            keys = [(f, k) for f in files for k in f.files if k.startswith(kind + '_')]
            for part, cut in (('stress', slice(0, ns)), ('acc', slice(ns, None))):
                if not keys: rows.append(dict(model=name, output=part, specification=kind, sets=0, tried=6 * len(files), **dict.fromkeys(('coverage', 'coverage_lowest_set', 'coverage_highest_set', 'median_over_p95_db', 'p5_db', 'p95_db', 'spread_sd_db', 'own_spec_rms_db'), float('nan')))); continue
                E = np.array([f[k][cut] for f, k in keys]); cov = (E >= 0).mean(1); by = [np.array([f[k][cut] for g, k in keys if g is f]) for f in files]
                rows.append(dict(model=name, output=part, specification=kind, sets=len(E), tried=6 * len(files), coverage=float(cov.mean()), coverage_lowest_set=float(cov.min()), coverage_highest_set=float(cov.max()), median_over_p95_db=float(np.median(E)), p5_db=float(np.percentile(E, 5)), p95_db=float(np.percentile(E, 95)),
                                 spread_sd_db=float(np.mean([np.median(x.std(0, ddof=1)) for x in by if len(x) > 1])), own_spec_rms_db=float(np.mean([float(m[2]) for f in files for m in f['meta'] if m[0] == kind and m[2] != 'nan']))))
    if rows: table('e3b_extended_envelope', rows); table('e3b_consistency', real)


tol = e1(); e2(); e2b(); e3(); e3b()
if tol:
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for n, st, mk in (('A', '-', 'o'), ('B0', '--', 's')):
        t = [r for r in tol if r['model'] == n and r['delay_error_ms'] > r['one_sample_ms']]     # smaller ones round to no delay or one sample
        if t: ax.loglog([r['delay_error_ms'] for r in t], [r['stress_rms_db'] for r in t], st + mk, color='k', mfc='w' if n != 'A' else 'k', label={'A': 'box and component', 'B0': 'benchmark frame s00'}[n])
    ax.set_xlabel('Largest delay error of each channel, ms (uniform, either way)'); ax.set_ylabel('Interior peak stress error, dB rms'); ax.grid(which='both', alpha=0.3); ax.legend(); ax.set_title('SIMULATED: every channel SRS exact, delays in error')
    fig.tight_layout(); fig.savefig(f'{HERE}/figures/e1_delay_error.png', dpi=140)

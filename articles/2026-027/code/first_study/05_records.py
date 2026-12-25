"""Do Welch estimates of synthesized records scatter as the Wishart model says, and how far does the
analysis bandwidth move the coherence? BARC, 6 flights x 100 records, 79 half-overlapped Hann frames. Seed 500."""
from q1lib import *
from scipy.signal.windows import hann
model, rng, fs = load_model('barc'), np.random.default_rng(500), 4096
s, rows = BASE, []
for nper in (4096, 1024):
    N, K = nper * 40, 79
    df = fs / nper
    fine = np.arange(1, N // 2) * fs / N
    win = hann(nper, sym=False); W2 = np.abs(np.fft.fft(win, N)) ** 2
    lines = np.arange(int(100 / df), int(1900 / df) + 1)
    rho = np.sum(win[:nper // 2] * win[nper // 2:]) / np.sum(win ** 2)
    ne = K / (1 + 2 * rho ** 2 * (K - 1) / K)
    for flight in range(6):
        r2 = np.random.default_rng(600 + flight)
        unit = draw_units(model, 1, r2, s)
        inp = draw_inputs(12, 1, r2, s)
        R = np.concatenate([roots(frf(unit, fine[a:a + 8000]), inp, fine[a:a + 8000])[0] for a in range(0, fine.size, 8000)])
        G = R @ np.conj(np.swapaxes(R, 1, 2))
        # the expected estimate: the truth smoothed by the window's power
        full = np.zeros((N, 6, 6), complex); full[1:N // 2] = G; full[N // 2 + 1:] = np.conj(G[::-1])
        sm = np.fft.ifft(np.fft.fft(full, axis=0) * np.fft.fft(W2 / W2.sum())[:, None, None], axis=0)[lines * 40]
        true, smooth = coherency(G[lines * 40 - 1]), coherency(sm)
        est = []
        for _ in range(100):
            q = (rng.normal(size=(fine.size, 13)) + 1j * rng.normal(size=(fine.size, 13))) / np.sqrt(2)
            X = np.zeros((N // 2 + 1, 6), complex); X[1:-1] = np.einsum('foq,fq->fo', R, q)
            x = np.fft.irfft(X, N, axis=0)
            fr = np.stack([x[a:a + nper] for a in range(0, N - nper + 1, nper // 2)]) * win[None, :, None]
            F = np.fft.rfft(fr, axis=1)[:, lines]
            est.append(coherency(np.einsum('kfa,kfb->fab', F, np.conj(F))))
        c = np.stack(est); z = np.arctanh(np.abs(c)); g0 = np.abs(smooth) ** 2; ok = g0 > .1
        d = np.abs(true) ** 2 - g0
        ph = np.abs(np.degrees(wrap(np.angle(true) - np.angle(smooth))))[ok]
        rows.append(dict(line_hz=df, record_s=N / fs, flight=flight, frames=K, effective_averages=ne,
            var_z_over_theory=np.mean((z.var(0, ddof=1) * 2 * (ne - 1))[ok]),
            bias_z_debiased=np.mean((debiased_z(z, ne).mean(0) - np.arctanh(np.abs(smooth)))[ok]),
            resolution_error_median=np.median(np.abs(d)), resolution_error_p90=np.quantile(np.abs(d), .9),
            resolution_error_mean_signed=np.mean(d), phase_error_deg_p90=np.quantile(ph, .9)))
        print({k: round(float(v), 4) for k, v in rows[-1].items()}, flush=True)
save('records', dict(seed=500, records=100, rows=rows))

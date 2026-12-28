#!/usr/bin/env python3
"""
Prova in itinere 1, secondo turno (massa tra due molle): esegue le
simulazioni, stampa la tabella dei risultati e prepara i grafici della soluzione.

Uso (nella cartella che contiene molle.c):
    gcc -Wall molle.c -o molle -lm
    python3 grafici.py
"""
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"font.size": 11, "legend.frameon": False, "savefig.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False})

DISTANZE = [0.2, 0.35, 0.5, 0.65, 0.8, 0.9, 0.95, 1.05, 1.1, 1.3, 1.6, 2]
D_C = 1.0


def simula(x0, v0, d, gamma):
    """Lancia ./molle con i parametri della prova. Colonne: t x v E."""
    comando = ["./molle", "0.01", "20000", "10"] + [str(p) for p in (x0, v0, d, gamma)]
    uscita = subprocess.run(comando, capture_output=True, text=True, check=True).stdout
    return np.array([riga.split() for riga in uscita.splitlines()], dtype=float)


def periodo(t, x, x_eq):
    """Tempo medio tra due passaggi per x_eq nello stesso verso (interpolati linearmente)."""
    y = x - x_eq
    i = np.where((y[:-1] < 0) & (y[1:] >= 0))[0]
    passaggi = t[i] - y[i] * (t[i + 1] - t[i]) / (y[i + 1] - y[i])
    return (passaggi[-1] - passaggi[0]) / (len(passaggi) - 1)


def x_teorico(d):
    return np.sqrt(1 - d**2) if d < 1 else 0.0


def periodo_teorico(d):
    return 2 * np.pi / np.sqrt(2 * (1 - d**2) if d < 1 else 2 * (1 - 1 / d))


# --- 2.1: traiettorie con attrito, sopra e sotto la soglia -------------------
fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
sopra = simula(0.01, 0, 1.5, 0.5)
piu, meno = simula(0.01, 0, 0.6, 0.5), simula(-0.01, 0, 0.6, 0.5)
a1.axhline(0, color="gray", lw=0.8, ls=":")
a1.plot(sopra[:, 0], sopra[:, 1], color="C0")
a1.set(xlim=(0, 40), xlabel=r"$t$", ylabel=r"$x$")
a1.set_title(r"$d = 1.5 > d_c$", loc="left", fontsize=11)
for dati, colore, stile, nome in ((piu, "C1", "-", r"$x_0 = +0.01$"), (meno, "C2", "--", r"$x_0 = -0.01$")):
    a2.plot(dati[:, 0], dati[:, 1], color=colore, ls=stile, label=nome)
    a3.plot(dati[:, 1], dati[:, 2], color=colore, ls=stile)
    a3.plot(dati[-1, 1], dati[-1, 2], "o", color=colore)
a2.set(xlim=(0, 40), ylim=(-1.7, 1.7), xlabel=r"$t$", ylabel=r"$x$")
a2.set_title(r"$d = 0.6 < d_c$", loc="left", fontsize=11)
a2.legend(loc="upper right", ncols=2, fontsize=9)
a3.set(xlabel=r"$x$", ylabel=r"$v$")
a3.set_title(r"$d = 0.6$, spazio delle fasi", loc="left", fontsize=11)
fig.savefig("traiettorie.png")

# --- 2.1 e 2.2: equilibri (con attrito) e periodi (senza attrito) -----------
print("d      x_eq    (teoria)     T      (teoria)")
x_eq, T = [], []
for d in DISTANZE:
    eq = simula(0.01, 0, d, 0.5)[-1, 1]         # ultimo x stampato
    if abs(eq) < 1e-4:
        eq = 0.0                                # residuo del rilassamento
    dati = simula(eq, 0.01, d, 0)
    x_eq.append(eq)
    T.append(periodo(dati[:, 0], dati[:, 1], eq))
    print(f"{d:<5g}  {eq:.4f}    {x_teorico(d):.4f}   {T[-1]:7.4f}  {periodo_teorico(d):7.4f}")

griglia = np.concatenate([np.linspace(0.15, 0.9995, 800), np.linspace(1.0005, 2.05, 800)])

fig, ax = plt.subplots(figsize=(6.5, 4.2), layout="constrained")
ax.plot(griglia, [x_teorico(d) for d in griglia], color="gray", lw=1.2, label="teoria")
ax.plot(DISTANZE, x_eq, "o", color="C1", label="simulazione")
ax.axvline(D_C, color="gray", lw=0.8, ls=":")
ax.text(D_C + 0.03, 0.9, r"$d_c$")
ax.set(xlabel=r"distanza $d$ degli estremi fissi dalla guida", ylabel=r"posizione di equilibrio $x_{\rm eq}$", ylim=(-0.05, 1.08))
ax.legend(loc="upper right")
fig.savefig("equilibrio.png")

fig, ax = plt.subplots(figsize=(6.5, 4.2), layout="constrained")
curva = np.array([periodo_teorico(d) for d in griglia])
curva[np.argmin(np.abs(griglia - 1))] = np.nan  # non unisce i due rami
ax.plot(griglia, curva, color="gray", lw=1.2, label="teoria")
ax.plot(DISTANZE, T, "o", color="C1", label="simulazione")
ax.axvline(D_C, color="gray", lw=0.8, ls=":")
ax.axhline(2 * np.pi, color="gray", lw=0.8, ls="--")
ax.text(0.15, 2 * np.pi + 0.3, r"$2\pi$")
ax.text(D_C + 0.03, 1, r"$d_c$")
ax.set(xlabel=r"distanza $d$ degli estremi fissi dalla guida", ylabel=r"periodo $T$", ylim=(0, 26))
ax.legend(loc="upper right")
fig.savefig("periodo.png")

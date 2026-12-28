#!/usr/bin/env python3
"""
Prova in itinere 2, secondo turno (particella attiva): esegue le simulazioni,
stampa i risultati e prepara i grafici della soluzione.

Uso (nella cartella che contiene attiva.c; un paio di minuti):
    gcc -Wall -O2 attiva.c -o attiva -lm
    python3 grafici.py
"""
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"font.size": 11, "legend.frameon": False, "savefig.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False})

COLORI = {0.1: "C0", 1: "C1", 10: "C2"}
SEMI = [1, 1234, 56789, 424242, 7777777]  # lontani tra loro: drand48 con semi vicini da' sequenze simili


def simula(nsteps, nwalks, tau, seed):
    """Lancia ./attiva con stride = 1. Colonne: t <x> <x^2>."""
    comando = ["./attiva", str(nsteps), "1", str(nwalks), str(tau), str(seed)]
    uscita = subprocess.run(comando, capture_output=True, text=True, check=True).stdout
    return np.array([riga.split() for riga in uscita.splitlines()], dtype=float)


def durata_tratti(x):
    """Numero di tratti e durata media, dal segno dello spostamento in intervalli di durata 1."""
    verso = np.sign(np.diff(x[::100]))
    tratti = 1 + np.count_nonzero(verso[1:] != verso[:-1])
    return tratti, len(verso) / tratti


def stima_D(dati):
    """Fit lineare MSD = 2 D t + c per t >= 50, come in msd.py."""
    lunghi = dati[:, 0] >= 50
    return np.polyfit(dati[lunghi, 0], dati[lunghi, 2], 1)[0] / 2


# --- Domanda 1: traiettorie e durata dei tratti ------------------------------
fig, ax = plt.subplots(figsize=(8, 4.2), layout="constrained")
for tau, colore in COLORI.items():
    dati = simula(10000, 1, tau, 7)
    ax.plot(dati[:, 0], dati[:, 1], color=colore, lw=1.3, label=rf"$\tau = {tau}$")
dati_lunghi = simula(100000, 1, 10, 7)
for nome, x in (("t = 100", dati[:, 1]), ("t = 1000", dati_lunghi[:, 1])):
    tratti, durata = durata_tratti(x)
    print(f"tau = 10, fino a {nome}: {tratti} tratti, durata media {durata:.3g}")
ax.axhline(0, color="gray", lw=0.8, ls=":")
ax.set(xlabel=r"tempo $t$", ylabel=r"posizione $x$", xlim=(0, 100))
ax.legend(loc="best")
fig.savefig("traiettorie.png")

# --- Domande 2 e 3: spostamento quadratico medio e coefficiente D -----------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4), layout="constrained")
print("tau   D (seme 1)  D (media e dev. std. su 5 semi)  formula")
for tau, colore in COLORI.items():
    serie = [simula(50000, 2000, tau, seme) for seme in SEMI]
    D = np.array([stima_D(dati) for dati in serie])
    print(f"{tau:<5g} {D[0]:<10.4g}  {D.mean():.4g} +- {D.std(ddof=1):.2g}   {tau:g}")
    t, msd = serie[0][1:, 0], serie[0][1:, 2]
    a1.plot(t, msd, color=colore, lw=2, label=rf"$\tau = {tau}$")
    a1.plot(t, 2 * D[0] * t, color=colore, lw=1, ls="--")
    a2.plot(t, msd / (2 * t), color=colore, lw=2)
    a2.axhline(tau, color=colore, lw=1, ls="--")
    a2.text(0.011, tau * 1.15, rf"$v_0^2\tau = {tau}$", color=colore, fontsize=9)
t = np.array([0.01, 100])
a1.plot(t, t**2, color="gray", lw=1.2, ls=":", label=r"$v_0^2t^2$")
a1.plot([], [], color="black", lw=1, ls="--", label=r"$2Dt$ (fit)")
a1.set(xscale="log", yscale="log", xlabel=r"tempo $t$", ylabel="MSD", ylim=(5e-5, 5e4))
a1.legend(loc="upper left", fontsize=10)
a2.set(xscale="log", yscale="log", xlabel=r"tempo $t$", ylabel=r"MSD$/(2t)$", ylim=(3e-3, 25))
fig.savefig("msd.png")

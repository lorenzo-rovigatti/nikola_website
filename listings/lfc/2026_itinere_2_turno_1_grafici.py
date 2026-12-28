#!/usr/bin/env python3
"""
Prova in itinere 2, primo turno (random walk persistente): esegue le
simulazioni, stampa i risultati e prepara i grafici della soluzione.

Uso (nella cartella che contiene persistente.c; circa un minuto):
    gcc -Wall -O2 persistente.c -o persistente -lm
    python3 grafici.py
"""
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"font.size": 11, "legend.frameon": False, "savefig.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False})

COLORI = {0.5: "C0", 0.1: "C1", 0.01: "C2"}
SEMI = [1, 1234, 56789, 424242, 7777777]  # lontani tra loro: drand48 con semi vicini da' sequenze simili


def simula(nsteps, nwalks, q, seed):
    """Lancia ./persistente con stride = 1. Colonne: t <x> <x^2>."""
    comando = ["./persistente", str(nsteps), "1", str(nwalks), str(q), str(seed)]
    uscita = subprocess.run(comando, capture_output=True, text=True, check=True).stdout
    return np.array([riga.split() for riga in uscita.splitlines()], dtype=float)


def durata_tratti(x):
    """Numero di tratti (passi consecutivi con lo stesso verso) e loro durata media."""
    passi = np.diff(x)
    tratti = 1 + np.count_nonzero(passi[1:] != passi[:-1])
    return tratti, len(passi) / tratti


def stima_D(dati):
    """Fit lineare MSD = 2 D t + c per t >= 1000, come in msd.py."""
    lunghi = dati[:, 0] >= 1000
    return np.polyfit(dati[lunghi, 0], dati[lunghi, 2], 1)[0] / 2


# --- Domanda 1: traiettorie e durata dei tratti ------------------------------
fig, ax = plt.subplots(figsize=(8, 4.2), layout="constrained")
for q, colore in COLORI.items():
    dati = simula(1000, 1, q, 7)
    ax.plot(dati[:, 0], dati[:, 1], color=colore, lw=1.3)
    ax.annotate(f"$q = {q}$", (1000, dati[-1, 1]), xytext=(6, 0), textcoords="offset points",
                va="center", color=colore, annotation_clip=False)
    tratti, durata = durata_tratti(dati[:, 1])
    tratti_l, durata_l = durata_tratti(simula(100000, 1, q, 7)[:, 1])
    print(f"q = {q}: 10^3 passi, {tratti} tratti, durata media {durata:.3g}; "
          f"10^5 passi, {tratti_l} tratti, durata media {durata_l:.4g} (1/q = {1 / q:g})")
ax.axhline(0, color="gray", lw=0.8, ls=":")
ax.set(xlabel=r"tempo $t$ (passi)", ylabel=r"posizione $x$", xlim=(0, 1000))
fig.savefig("traiettorie.png")

# --- Domande 2 e 3: spostamento quadratico medio e coefficiente D -----------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4), layout="constrained")
print("q     D (seme 1)  D (media e dev. std. su 5 semi)  formula")
for q, colore in COLORI.items():
    serie = [simula(10000, 10000, q, seme) for seme in SEMI]
    D = np.array([stima_D(dati) for dati in serie])
    formula = (1 - q) / (2 * q)
    print(f"{q:<5g} {D[0]:<10.4g}  {D.mean():.4g} +- {D.std(ddof=1):.2g}   {formula:g}")
    t, msd = serie[0][1:, 0], serie[0][1:, 2]
    a1.plot(t, msd, color=colore, lw=2, label=f"$q = {q}$")
    a1.plot(t, 2 * D[0] * t, color=colore, lw=1, ls="--")
    a2.plot(t, msd / (2 * t), color=colore, lw=2)
    a2.axhline(formula, color=colore, lw=1, ls="--")
    a2.text(1e4, formula * 1.12, f"$(1-q)/2q = {formula:g}$", ha="right", color=colore, fontsize=9)
t = np.array([1, 1000])
a1.plot(t, t**2, color="gray", lw=1.2, ls=":", label=r"$t^2$")
a1.plot([], [], color="black", lw=1, ls="--", label=r"$2Dt$ (fit)")
a1.set(xscale="log", yscale="log", xlabel=r"tempo $t$ (passi)", ylabel="MSD", ylim=(0.5, 3e6))
a1.legend(loc="upper left", fontsize=10)
a2.set(xscale="log", yscale="log", xlabel=r"tempo $t$ (passi)", ylabel=r"MSD$/(2t)$", ylim=(0.3, 100))
fig.savefig("msd.png")

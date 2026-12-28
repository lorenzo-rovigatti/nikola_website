#!/usr/bin/env python3
"""
Prova in itinere 1, primo turno (perlina sull'anello rotante): esegue le
simulazioni, stampa la tabella dei risultati e prepara i grafici della soluzione.

Uso (nella cartella che contiene anello.c):
    gcc -Wall anello.c -o anello -lm
    python3 grafici.py
"""
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"font.size": 11, "legend.frameon": False, "savefig.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False})

OMEGA = [0, 0.3, 0.6, 0.8, 0.9, 0.95, 1.05, 1.1, 1.2, 1.5, 2, 2.5, 3]
OMEGA_C = 1.0


def simula(theta0, omega0, Omega, gamma):
    """Lancia ./anello con i parametri della prova. Colonne: t theta omega E."""
    comando = ["./anello", "0.01", "20000", "10"] + [str(p) for p in (theta0, omega0, Omega, gamma)]
    uscita = subprocess.run(comando, capture_output=True, text=True, check=True).stdout
    return np.array([riga.split() for riga in uscita.splitlines()], dtype=float)


def periodo(t, x, x_eq):
    """Tempo medio tra due passaggi per x_eq nello stesso verso (interpolati linearmente)."""
    y = x - x_eq
    i = np.where((y[:-1] < 0) & (y[1:] >= 0))[0]
    passaggi = t[i] - y[i] * (t[i + 1] - t[i]) / (y[i + 1] - y[i])
    return (passaggi[-1] - passaggi[0]) / (len(passaggi) - 1)


def theta_teorico(Omega):
    return np.arccos(1 / Omega**2) if Omega > 1 else 0.0


def periodo_teorico(Omega):
    return 2 * np.pi / np.sqrt(1 - Omega**2 if Omega < 1 else Omega**2 - 1 / Omega**2)


# --- 2.1: traiettorie con attrito, sotto e sopra la soglia -------------------
fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
sotto = simula(0.01, 0, 0.6, 0.5)
piu, meno = simula(0.01, 0, 1.5, 0.5), simula(-0.01, 0, 1.5, 0.5)
a1.axhline(0, color="gray", lw=0.8, ls=":")
a1.plot(sotto[:, 0], sotto[:, 1], color="C0")
a1.set(xlim=(0, 40), xlabel=r"$t$", ylabel=r"$\theta$")
a1.set_title(r"$\Omega = 0.6 < \Omega_c$", loc="left", fontsize=11)
for dati, colore, stile, nome in ((piu, "C1", "-", r"$\theta_0 = +0.01$"), (meno, "C2", "--", r"$\theta_0 = -0.01$")):
    a2.plot(dati[:, 0], dati[:, 1], color=colore, ls=stile, label=nome)
    a3.plot(dati[:, 1], dati[:, 2], color=colore, ls=stile)
    a3.plot(dati[-1, 1], dati[-1, 2], "o", color=colore)
a2.set(xlim=(0, 40), ylim=(-2.4, 2.4), xlabel=r"$t$", ylabel=r"$\theta$")
a2.set_title(r"$\Omega = 1.5 > \Omega_c$", loc="left", fontsize=11)
a2.legend(loc="upper right", ncols=2, fontsize=9)
a3.set(xlabel=r"$\theta$", ylabel=r"$\omega$")
a3.set_title(r"$\Omega = 1.5$, spazio delle fasi", loc="left", fontsize=11)
fig.savefig("traiettorie.png")

# --- 2.1 e 2.2: equilibri (con attrito) e periodi (senza attrito) -----------
print("Omega  theta_eq  (teoria)    T      (teoria)")
theta_eq, T = [], []
for Omega in OMEGA:
    eq = simula(0.01, 0, Omega, 0.5)[-1, 1]     # ultimo theta stampato
    if abs(eq) < 1e-4:
        eq = 0.0                                # residuo del rilassamento
    dati = simula(eq, 0.01, Omega, 0)
    theta_eq.append(eq)
    T.append(periodo(dati[:, 0], dati[:, 1], eq))
    print(f"{Omega:<5g}  {eq:.4f}    {theta_teorico(Omega):.4f}   {T[-1]:7.4f}  {periodo_teorico(Omega):7.4f}")

griglia = np.concatenate([np.linspace(0, 0.9995, 400), np.linspace(1.0005, 3.05, 800)])

fig, ax = plt.subplots(figsize=(6.5, 4.2), layout="constrained")
ax.plot(griglia, [theta_teorico(W) for W in griglia], color="gray", lw=1.2, label="teoria")
ax.plot(OMEGA, theta_eq, "o", color="C1", label="simulazione")
ax.axvline(OMEGA_C, color="gray", lw=0.8, ls=":")
ax.axhline(np.pi / 2, color="gray", lw=0.8, ls="--")
ax.text(0.05, np.pi / 2 - 0.03, r"$\pi/2$", va="top")
ax.text(OMEGA_C - 0.04, 1.0, r"$\Omega_c$", ha="right")
ax.set(xlabel=r"velocità dell'anello $\Omega$", ylabel=r"posizione di equilibrio $\theta_{\rm eq}$", ylim=(-0.08, 1.7))
ax.legend(loc="lower right")
fig.savefig("equilibrio.png")

fig, ax = plt.subplots(figsize=(6.5, 4.2), layout="constrained")
curva = np.array([periodo_teorico(W) for W in griglia])
curva[np.argmin(np.abs(griglia - 1))] = np.nan  # non unisce i due rami
ax.plot(griglia, curva, color="gray", lw=1.2, label="teoria")
ax.plot(OMEGA, T, "o", color="C1", label="simulazione")
ax.axvline(OMEGA_C, color="gray", lw=0.8, ls=":")
ax.axhline(2 * np.pi, color="gray", lw=0.8, ls="--")
ax.text(3.05, 2 * np.pi + 0.3, r"$2\pi$ (pendolo semplice)", ha="right")
ax.text(OMEGA_C + 0.05, 24, r"$\Omega_c$")
ax.set(xlabel=r"velocità dell'anello $\Omega$", ylabel=r"periodo $T$", ylim=(0, 26))
ax.legend(loc="upper right")
fig.savefig("periodo.png")

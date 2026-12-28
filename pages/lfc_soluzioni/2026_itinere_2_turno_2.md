<!--
.. title: Seconda prova in itinere 2026/2027, secondo turno: soluzione
.. slug: lfc-2026-itinere-2-turno-2
.. date: 2026-12-28 10:00:00 UTC+01:00
.. tags:
.. category: didattica
.. link:
.. description:
.. type: text
.. has_math: true
-->

<a href="link://slug/lfc">Torna alla pagina del corso</a> - <a href="/pdfs/lfc_exams/2026_itinere_2_turno_2.pdf">Testo della prova</a> - <a href="link://listing/lfc/2026_itinere_2_turno_2.c">Codice C completo</a> - <a href="link://listing/lfc/2026_itinere_2_turno_2_grafici.py">Script Python per i grafici</a>

<style>
#post-main table { border-collapse: collapse; margin: 1.5em auto; }
#post-main th, #post-main td { padding: 0.2em 1em; text-align: center; white-space: nowrap; border-bottom: 1px solid #ccc; }
#post-main th p, #post-main td p { margin: 0; }
#post-main section > img { display: block; margin: 1em auto; }
</style>

La prova chiede di studiare una particella attiva in una dimensione. Quella che segue è una soluzione possibile, più dettagliata di quanto fosse richiesto.

## Parte 1 - Il codice

Le due funzioni da completare sono:

```c
void passo(Punto *p, Sistema *sist) {
    double dt = sist->dt;
    double eta_vecchio = p->eta;
    p->eta += -p->eta * dt / sist->tau + sqrt(2.0 * dt / sist->tau) * gaussian();
    p->x += sist->v0 * eta_vecchio * dt;
}

void misura(Punto *p, int N, double t) {
    double somma_x = 0.0;
    double somma_x2 = 0.0;
    for(int k = 0; k < N; k++) {
        somma_x += p[k].x;
        somma_x2 += p[k].x * p[k].x;
    }
    printf("%.10e %.10e %.10e\n", t, somma_x / N, somma_x2 / N);
}
```

In `passo` bisogna salvare il valore di $\eta$ all'inizio del passo, perché è quello che serve per aggiornare la posizione. In alternativa basta aggiornare prima `x` e poi `eta`.

## Parte 2 - La fisica

### Domanda 1: le traiettorie

<img src="/images/lfc/2026_itinere_2_turno_2_traiettorie.png" alt="Traiettorie per tau = 0.1, 1 e 10">

* Per $\tau = 0.1$ la traiettoria è frastagliata e assomiglia al random walk dell'esercitazione 7: la particella cambia direzione di continuo e resta vicina all'origine.
* Per $\tau = 1$ si cominciano a distinguere dei tratti in cui la particella si muove sempre nello stesso verso.
* Per $\tau = 10$ la traiettoria è molto più liscia, con lunghi tratti nella stessa direzione, e la particella si allontana di più dall'origine.

Le tre traiettorie si somigliano perché sono state generate con lo stesso seme, quindi con la stessa sequenza di numeri casuali.

**La durata di un tratto.** Per $\tau = 10$, contando a occhio solo i massimi e i minimi principali, si trovano cinque o sei tratti in un tempo totale di 100, cioè una durata media tra 15 e 20. Con l'analisi suggerita dal testo (il segno dello spostamento in intervalli di durata 1) si contano anche le inversioni più piccole:

| durata della traiettoria | numero di tratti | durata media |
|---|---|---|
| 100 | 17 | 5.9 |
| 1000 | 118 | 8.5 |

Il risultato dipende quindi da che cosa si considera un tratto, ma in tutti i casi è dell'ordine di $\tau = 10$. La stima sulla traiettoria più lunga è la più affidabile, perché i tratti sono molti di più.

### Domanda 2: lo spostamento quadratico medio

<img src="/images/lfc/2026_itinere_2_turno_2_msd.png" alt="Spostamento quadratico medio in funzione del tempo">

Le linee tratteggiate sono le rette $2Dt$ ottenute dal fit (a sinistra) e i valori di $D$ dati dalla formula della domanda 3 (a destra). Oltre a $\tau = 1$ e $\tau = 10$, richiesti dal testo, abbiamo aggiunto $\tau = 0.1$.

* **A tempi brevi**, molto minori di $\tau$, lo spostamento quadratico medio (MSD) cresce come $t^2$. È il regime *balistico*: $\eta$ non ha ancora avuto il tempo di cambiare, quindi ogni particella si muove a velocità costante $v_0 \eta$. Poiché $\langle \eta^2 \rangle = 1$, l'MSD vale $v_0^2 t^2$, che non dipende da $\tau$: per questo le curve coincidono.
* **A tempi lunghi** l'MSD cresce come $t$ e $\mathrm{MSD}/(2t)$ diventa costante. È il regime *diffusivo*: $\eta$ ha cambiato valore e segno molte volte, e il moto è quello di un random walk.

La differenza tra i valori di $\tau$ sta nel **tempo a cui si passa da un regime all'altro**, che è dell'ordine di $\tau$, il tempo per cui $\eta$ "ricorda" il proprio valore. Le due rette si incrociano quando $v_0^2 t^2 = 2Dt$, cioè, usando $D = v_0^2 \tau$, per $t = 2\tau$: circa 2 per $\tau = 1$ e circa 20 per $\tau = 10$, come si vede dal grafico. Un regime balistico più lungo porta a un MSD più grande a tempi lunghi.

### Domanda 3: il coefficiente di diffusione

La seconda colonna riporta il risultato del fit su una sola simulazione (seme 1), come richiesto nella prova. La terza riporta la media e la deviazione standard dei valori ottenuti con cinque semi diversi, e serve a capire quanto fluttua il risultato di una singola simulazione.

| $\tau$ | $D$ (una simulazione) | $D$ (cinque semi) | $D$ (formula) |
|---|---|---|---|
| 0.1 | 0.097 | 0.099 ± 0.003 | 0.1 |
| 1 | 0.97 | 0.99 ± 0.03 | 1 |
| 10 | 9.6 | 9.9 ± 0.3 | 10 |

La simulazione è in accordo con la formula $D = v_0^2 \tau$: con il seme 1 gli scarti sono del 3-4%. Sono fluttuazioni statistiche, dovute al numero finito di particelle (2000), e infatti cambiano da un seme all'altro. Lo scarto relativo è quasi identico per i tre valori di $\tau$ perché, a parità di seme, le simulazioni usano gli stessi numeri casuali.

**Il legame con l'equazione di Langevin.** La velocità $v = v_0 \eta$ obbedisce all'equazione di Langevin dell'esercitazione 7, con $\gamma = 1/\tau$ e $k_B T = v_0^2$ (per una massa unitaria). La formula $D = v_0^2 \tau$ è quindi la relazione di Einstein, $D = k_B T / \gamma$.

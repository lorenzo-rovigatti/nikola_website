<!--
.. title: Seconda prova in itinere 2026/2027, primo turno: soluzione
.. slug: lfc-2026-itinere-2-turno-1
.. date: 2026-12-28 10:00:00 UTC+01:00
.. tags:
.. category: didattica
.. link:
.. description:
.. type: text
.. has_math: true
-->

<a href="link://slug/lfc">Torna alla pagina del corso</a> - <a href="/pdfs/lfc_exams/2026_itinere_2_turno_1.pdf">Testo della prova</a> - <a href="link://listing/lfc/2026_itinere_2_turno_1.c">Codice C completo</a> - <a href="link://listing/lfc/2026_itinere_2_turno_1_grafici.py">Script Python per i grafici</a>

<style>
#post-main table { border-collapse: collapse; margin: 1.5em auto; }
#post-main th, #post-main td { padding: 0.2em 1em; text-align: center; white-space: nowrap; border-bottom: 1px solid #ccc; }
#post-main th p, #post-main td p { margin: 0; }
#post-main section > img { display: block; margin: 1em auto; }
</style>

La prova chiede di studiare il random walk persistente. Quella che segue è una soluzione possibile, più dettagliata di quanto fosse richiesto.

## Parte 1 - Il codice

Le tre funzioni da completare sono:

```c
int direzione_iniziale(void) {
    if(drand48() < 0.5) {
        return 1;
    }
    return -1;
}

void passo(Punto *p, Sistema *sist) {
    if(drand48() < sist->q) {
        p->s = -p->s;
    }
    p->x += p->s;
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

In `passo` l'ordine conta: prima si decide se invertire la direzione, poi ci si sposta.

## Parte 2 - La fisica

### Domanda 1: le traiettorie

<img src="/images/lfc/2026_itinere_2_turno_1_traiettorie.png" alt="Traiettorie per q = 0.5, 0.1 e 0.01">

* Per $q = 0.5$ la traiettoria è quella frastagliata del random walk dell'esercitazione 7: la direzione cambia in media ogni due passi e il camminatore resta vicino all'origine.
* Per $q = 0.1$ si cominciano a distinguere i singoli tratti rettilinei.
* Per $q = 0.01$ la traiettoria è una spezzata, fatta di lunghi segmenti di pendenza $\pm 1$, e il camminatore si allontana molto di più dall'origine.

**La durata di un tratto.** Nella traiettoria con $q = 0.01$ ci sono 19 tratti in 1000 passi, cioè una durata media di 53 passi. L'ordine di grandezza è quello atteso, $1/q = 100$, ma la stima è grossolana perché i tratti sono pochi. Con una traiettoria di $10^5$ passi la statistica è molto migliore:

| $q$ | numero di tratti | durata media | valore atteso |
|---|---|---|---|
| 0.5 | 50094 | 2.00 | 2 |
| 0.1 | 10028 | 9.97 | 10 |
| 0.01 | 995 | 100.5 | 100 |

La durata media è quindi $1/q$, come ci si aspetta: se a ogni passo la direzione si inverte con probabilità $q$, in $n$ passi ci sono in media $nq$ inversioni.

### Domanda 2: lo spostamento quadratico medio

<img src="/images/lfc/2026_itinere_2_turno_1_msd.png" alt="Spostamento quadratico medio in funzione del tempo">

Le linee tratteggiate sono le rette $2Dt$ ottenute dal fit (a sinistra) e i valori di $D$ dati dalla formula della domanda 3 (a destra).

* **Per $q = 0.5$** lo spostamento quadratico medio (MSD) è proporzionale a $t$ a tutti i tempi: la curva coincide con la retta $2Dt$ e $\mathrm{MSD}/(2t)$ è costante.
* **Per $q = 0.01$, a tempi brevi**, l'MSD cresce come $t^2$ e segue la retta di riferimento. È il regime *balistico*: quasi tutti i camminatori stanno ancora percorrendo il primo tratto, quindi $|x| = t$ e l'MSD vale $t^2$, come per $q = 0$.
* **Per $q = 0.01$, a tempi lunghi**, l'MSD cresce come $t$ e $\mathrm{MSD}/(2t)$ diventa costante. È il regime *diffusivo*.

La differenza nasce dalla **memoria della direzione**. Per $q = 0.5$ ogni passo è indipendente dal precedente, quindi il moto è diffusivo fin dal primo passo. Per $q = 0.01$ il camminatore mantiene la stessa direzione per circa $1/q = 100$ passi. Su tempi più brevi si muove a velocità costante; su tempi molto più lunghi ha cambiato direzione tante volte e si comporta come un random walk ordinario, ma con "passi" molto più lunghi.

Il passaggio tra i due regimi avviene dove si incrociano le due rette, $t^2 = 2Dt$, cioè per $t = 2D \simeq 1/q$: circa 10 passi per $q = 0.1$ e circa 100 per $q = 0.01$, come si vede dal grafico.

### Domanda 3: il coefficiente di diffusione

La seconda colonna riporta il risultato del fit su una sola simulazione (seme 1), come richiesto nella prova. La terza riporta la media e la deviazione standard dei valori ottenuti con cinque semi diversi, e serve a capire quanto fluttua il risultato di una singola simulazione.

| $q$ | $D$ (una simulazione) | $D$ (cinque semi) | $D$ (formula) |
|---|---|---|---|
| 0.5 | 0.494 | 0.496 ± 0.011 | 0.5 |
| 0.1 | 4.51 | 4.48 ± 0.02 | 4.5 |
| 0.01 | 49.5 | 49.5 ± 0.8 | 49.5 |

La simulazione è in accordo con la formula $D = (1 - q)/(2q)$: gli scarti sono al massimo dell'1-2%. Sono fluttuazioni statistiche, dovute al numero finito di camminatori ($10^4$), e infatti cambiano da un seme all'altro.

Al diminuire di $q$ il coefficiente di diffusione cresce come $1/(2q)$. Si può capire con una stima: a tempi lunghi il moto è un random walk con passi di lunghezza dell'ordine di $1/q$, ciascuno di durata dell'ordine di $1/q$, quindi $D \sim (1/q)^2 / (1/q) = 1/q$.

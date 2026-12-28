<!--
.. title: Prima prova in itinere 2026/2027, secondo turno: soluzione
.. slug: lfc-2026-itinere-1-turno-2
.. date: 2026-12-28 10:00:00 UTC+01:00
.. tags:
.. category: didattica
.. link:
.. description:
.. type: text
.. has_math: true
-->

<a href="link://slug/lfc">Torna alla pagina del corso</a> - <a href="/pdfs/lfc_exams/2026_itinere_1_turno_2.pdf">Testo della prova</a> - <a href="link://listing/lfc/2026_itinere_1_turno_2.c">Codice C completo</a> - <a href="link://listing/lfc/2026_itinere_1_turno_2_grafici.py">Script Python per i grafici</a>

<style>
#post-main table { border-collapse: collapse; margin: 1.5em auto; }
#post-main th, #post-main td { padding: 0.2em 1em; text-align: center; white-space: nowrap; border-bottom: 1px solid #ccc; }
#post-main th p, #post-main td p { margin: 0; }
#post-main section > img { display: block; margin: 1em auto; }
</style>

La prova chiede di studiare una massa che scorre lungo una guida, tenuta da due molle uguali. Quella che segue è una soluzione possibile, più dettagliata di quanto fosse richiesto.

## Parte 1 - Il codice

Le derivate e l'energia si scrivono traducendo in C le formule del testo:

```c
Punto molle(double t, Punto s, const Sistema *sist) {
    double l = sqrt(sist->d * sist->d + s.x * s.x);
    Punto der = {s.v, -2.0 * s.x * (1.0 - 1.0 / l) - sist->gamma * s.v, 0.0};
    return der;
}

double energia(Punto s, const Sistema *sist) {
    double l = sqrt(sist->d * sist->d + s.x * s.x);
    return 0.5 * s.v * s.v + (l - 1.0) * (l - 1.0);
}
```

I due integratori sono entrambi completi nel <a href="link://listing/lfc/2026_itinere_1_turno_2.c">codice</a>, anche se nella prova ne bastava uno.

### La scelta dell'integratore

Qui usiamo **RK4**, per due motivi:

* nella parte 2.1 c'è l'attrito, quindi l'accelerazione dipende anche dalla velocità. RK4 tratta questo caso senza modifiche, mentre velocity Verlet richiede un'approssimazione: per calcolare $a(t + \Delta t)$ servirebbe $v(t + \Delta t)$, che non è ancora nota, e al suo posto si usa $v(t + \Delta t/2)$;
* nella parte 2.2 non c'è attrito e l'energia si deve conservare. RK4 non è simplettico, quindi su tempi molto lunghi l'errore sull'energia si accumula, ma con $\Delta t = 0.01$ e $t = 200$ è del tutto trascurabile: nel controllo suggerito dal testo ($x_0 = 0.5$, $v_0 = 0$, $d = 1.5$, $\gamma = 0$) la deviazione relativa massima è circa $3 \times 10^{-11}$.

Anche **velocity Verlet** può essere una scelta valida, ma deve essere motivata bene: è simplettico (l'errore sull'energia oscilla senza crescere nel tempo) e calcola la forza una sola volta per passo invece di quattro. Nello stesso controllo la deviazione massima è circa $4.6 \times 10^{-6}$, più che sufficiente per rispondere alle domande.

## Parte 2 - La fisica

### Domanda 1: le posizioni di equilibrio

Per ogni valore di $d$ lanciamo la simulazione con $\gamma = 0.5$, $x_0 = 0.01$, $v_0 = 0$ e prendiamo l'ultimo valore di $x$, ad esempio:

```sh
./molle 0.01 20000 10 0.01 0 0.5 0.5 > attrito_0.5.dat
tail -n 1 attrito_0.5.dat
```

<img src="/images/lfc/2026_itinere_1_turno_2_equilibrio.png" alt="Posizione di equilibrio in funzione di d" width="650">

* Per $d$ grande la massa torna sempre nel punto allineato con i due estremi fissi: $x_{\rm eq} = 0$.
* Sotto un valore critico $d_c$ la posizione di equilibrio si allontana da zero, prima molto rapidamente e poi sempre più lentamente, avvicinandosi a 1 (la lunghezza a riposo delle molle) per $d$ piccolo.

Per $d = 1.05$ si ha ancora $x_{\rm eq} = 0$, mentre per $d = 0.95$ si trova già $x_{\rm eq} = 0.31$: quindi $d_c = 1.00 \pm 0.05$. Per una stima più precisa basta aggiungere altri valori in questo intervallo.

<img src="/images/lfc/2026_itinere_1_turno_2_traiettorie.png" alt="Traiettorie con attrito sopra e sotto la soglia">

I primi due grafici mostrano come cambia l'avvicinamento all'equilibrio:

* **sopra la soglia** ($d = 1.5$) la massa oscilla attorno a $x = 0$ con ampiezza che decresce nel tempo, come un oscillatore smorzato. Le molle sono sempre allungate e la riportano indietro;
* **sotto la soglia** ($d = 0.6$) il punto $x = 0$ è ancora una posizione di equilibrio, ma instabile, perché lì le molle sono compresse e spingono via la massa. La massa se ne allontana, dapprima lentamente, poi supera $x_{\rm eq} = 0.8$ e vi si assesta con oscillazioni smorzate. Nello spazio delle fasi la traiettoria è una spirale che si chiude sul punto $(x_{\rm eq}, 0)$.

Vicino alla soglia il rilassamento diventa lentissimo: per $d = 1$, a $t = 200$ la massa è ancora in $x \simeq 0.0096$, quasi dove è partita. In questo caso l'ultimo valore stampato **non** è la posizione di equilibrio.

### Domanda 2: partire dall'altro lato

Partendo da $x_0 = -0.01$ con $d = 0.6$ (curva verde tratteggiata) la massa si ferma in $-x_{\rm eq} = -0.8$, e la traiettoria è l'immagine speculare di quella precedente.

Il motivo è che l'equazione del moto non cambia se si scambiano $x \to -x$ e $v \to -v$. Se $x_{\rm eq}$ è un equilibrio stabile lo è quindi anche $-x_{\rm eq}$. Il sistema è simmetrico, ma la massa deve finire da una parte sola: è la piccola perturbazione iniziale a decidere quale.

### Domanda 3: il periodo delle piccole oscillazioni

Ora $\gamma = 0$, e partiamo da $x_{\rm eq}$ con $v_0 = 0.01$. Per misurare il periodo cerchiamo gli istanti in cui la massa passa per $x_{\rm eq}$ sempre nello stesso verso, interpolando linearmente tra due righe del file, e dividiamo il tempo tra il primo e l'ultimo passaggio per il numero di oscillazioni.

<img src="/images/lfc/2026_itinere_1_turno_2_periodo.png" alt="Periodo delle piccole oscillazioni in funzione di d" width="650">

* Per $d = 2$ si trova $T = 6.2832 = 2\pi$, il periodo dell'oscillatore armonico di pulsazione unitaria: è il controllo della parte 1.
* Diminuendo $d$ il periodo cresce, sempre più rapidamente avvicinandosi a $d_c$.
* Superata la soglia, cioè per $d$ minore di $d_c$, il periodo torna a decrescere.

Il periodo ha quindi un picco nello stesso punto in cui, nella domanda 1, cambia la posizione di equilibrio. I due fatti sono collegati: un periodo che diverge significa che la forza di richiamo verso l'equilibrio si annulla, ed è proprio quello che succede quando $x = 0$ smette di essere stabile.

## Risultati e confronto con la teoria

Il confronto non era richiesto. Le formule sono quelle del riquadro "Per i curiosi" del testo: $x_{\rm eq} = \sqrt{1 - d^2}$ e $T = 2\pi / \sqrt{2(1 - d^2)}$ per $d < 1$, $x_{\rm eq} = 0$ e $T = 2\pi / \sqrt{2(1 - 1/d)}$ per $d > 1$.

| $d$ | $x_{\rm eq}$ (simulazione) | $x_{\rm eq}$ (teoria) | $T$ (simulazione) | $T$ (teoria) |
|---|---|---|---|---|
| 0.2 | 0.9798 | 0.9798 | 4.5345 | 4.5345 |
| 0.35 | 0.9367 | 0.9367 | 4.7429 | 4.7429 |
| 0.5 | 0.8660 | 0.8660 | 5.1303 | 5.1302 |
| 0.65 | 0.7599 | 0.7599 | 5.8467 | 5.8464 |
| 0.8 | 0.6000 | 0.6000 | 7.4062 | 7.4048 |
| 0.9 | 0.4359 | 0.4359 | 10.2013 | 10.1927 |
| 0.95 | 0.3122 | 0.3122 | 14.2798 | 14.2286 |
| 1.05 | 0 | 0 | 20.2879 | 20.3598 |
| 1.1 | 0 | 0 | 14.7229 | 14.7354 |
| 1.3 | 0 | 0 | 9.2479 | 9.2486 |
| 1.6 | 0 | 0 | 7.2551 | 7.2552 |
| 2 | 0 | 0 | 6.2832 | 6.2832 |

Le differenze sul periodo sono massime vicino alla soglia, dove restano comunque sotto lo 0.4%. Non dipendono dall'integratore: lì la forza di richiamo è debole, l'ampiezza delle oscillazioni è più grande e l'approssimazione di *piccole* oscillazioni è un po' meno buona.

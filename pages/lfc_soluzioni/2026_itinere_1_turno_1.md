<!--
.. title: Prima prova in itinere 2026/2027, primo turno: soluzione
.. slug: lfc-2026-itinere-1-turno-1
.. date: 2026-12-28 10:00:00 UTC+01:00
.. tags:
.. category: didattica
.. link:
.. description:
.. type: text
.. has_math: true
-->

<a href="link://slug/lfc">Torna alla pagina del corso</a> - <a href="/pdfs/lfc_exams/2026_itinere_1_turno_1.pdf">Testo della prova</a> - <a href="link://listing/lfc/2026_itinere_1_turno_1.c">Codice C completo</a> - <a href="link://listing/lfc/2026_itinere_1_turno_1_grafici.py">Script Python per i grafici</a>

<style>
#post-main table { border-collapse: collapse; margin: 1.5em auto; }
#post-main th, #post-main td { padding: 0.2em 1em; text-align: center; white-space: nowrap; border-bottom: 1px solid #ccc; }
#post-main th p, #post-main td p { margin: 0; }
#post-main section > img { display: block; margin: 1em auto; }
</style>

La prova chiede di studiare una perlina che scorre lungo un anello rotante. Quella che segue è una soluzione possibile, più dettagliata di quanto fosse richiesto.

## Parte 1 - Il codice

Le derivate e l'energia si scrivono traducendo in C le formule del testo:

```c
Punto anello(double t, Punto s, const Sistema *sist) {
    double W2 = sist->Omega * sist->Omega;
    Punto d = {s.v, sin(s.x) * (W2 * cos(s.x) - 1.0) - sist->gamma * s.v, 0.0};
    return d;
}

double energia(Punto s, const Sistema *sist) {
    double sn = sin(s.x);
    return 0.5 * s.v * s.v + (1.0 - cos(s.x)) - 0.5 * sist->Omega * sist->Omega * sn * sn;
}
```

I due integratori sono entrambi completi nel <a href="link://listing/lfc/2026_itinere_1_turno_1.c">codice</a>, anche se nella prova ne bastava uno.

### La scelta dell'integratore

Qui usiamo **RK4**, per due motivi:

* nella parte 2.1 c'è l'attrito, quindi l'accelerazione dipende anche dalla velocità. RK4 tratta questo caso senza modifiche, mentre velocity Verlet richiede un'approssimazione: per calcolare $a(t + \Delta t)$ servirebbe $v(t + \Delta t)$, che non è ancora nota, e al suo posto si usa $v(t + \Delta t/2)$;
* nella parte 2.2 non c'è attrito e l'energia si deve conservare. RK4 non è simplettico, quindi su tempi molto lunghi l'errore sull'energia si accumula, ma con $\Delta t = 0.01$ e $t = 200$ è del tutto trascurabile: per $\theta_0 = 1$, $\omega_0 = 0$, $\Omega = 1.5$ e $\gamma = 0$ la deviazione relativa massima è circa $3 \times 10^{-11}$.

Anche **velocity Verlet** può essere una scelta valida, ma deve essere motivata bene: è simplettico (l'errore sull'energia oscilla senza crescere nel tempo) e calcola la forza una sola volta per passo invece di quattro. Nella stessa simulazione la deviazione massima è circa $1.3 \times 10^{-6}$, più che sufficiente per rispondere alle domande.

## Parte 2 - La fisica

### Domanda 1: le posizioni di equilibrio

Per ogni valore di $\Omega$ lanciamo la simulazione con $\gamma = 0.5$, $\theta_0 = 0.01$, $\omega_0 = 0$ e prendiamo l'ultimo valore di $\theta$, ad esempio:

```sh
./anello 0.01 20000 10 0.01 0 1.5 0.5 > attrito_1.5.dat
tail -n 1 attrito_1.5.dat
```

<img src="/images/lfc/2026_itinere_1_turno_1_equilibrio.png" alt="Posizione di equilibrio in funzione di Omega" width="650">

* Per $\Omega$ piccolo la perlina torna sempre nel punto più basso: $\theta_{\rm eq} = 0$.
* Oltre un valore critico $\Omega_c$ la posizione di equilibrio si allontana da zero, prima molto rapidamente e poi sempre più lentamente, avvicinandosi a $\pi/2$ per $\Omega$ grande.

Per $\Omega = 0.95$ si ha ancora $\theta_{\rm eq} = 0$, mentre per $\Omega = 1.05$ si trova già $\theta_{\rm eq} = 0.43$: quindi $\Omega_c = 1.00 \pm 0.05$. Per una stima più precisa basta aggiungere altri valori in questo intervallo.

<img src="/images/lfc/2026_itinere_1_turno_1_traiettorie.png" alt="Traiettorie con attrito sotto e sopra la soglia">

I primi due grafici mostrano come cambia l'avvicinamento all'equilibrio:

* **sotto la soglia** ($\Omega = 0.6$) la perlina oscilla attorno a $\theta = 0$ con ampiezza che decresce nel tempo, come un pendolo smorzato;
* **sopra la soglia** ($\Omega = 1.5$) il punto più basso è ancora una posizione di equilibrio, ma instabile. La perlina se ne allontana, dapprima lentamente, poi supera $\theta_{\rm eq} = 1.11$ e vi si assesta con oscillazioni smorzate. Nello spazio delle fasi la traiettoria è una spirale che si chiude sul punto $(\theta_{\rm eq}, 0)$.

Vicino alla soglia il rilassamento diventa lentissimo: per $\Omega = 1$, a $t = 200$ la perlina è ancora in $\theta \simeq 0.0098$, quasi dove è partita. In questo caso l'ultimo valore stampato **non** è la posizione di equilibrio.

### Domanda 2: partire dall'altro lato

Partendo da $\theta_0 = -0.01$ con $\Omega = 1.5$ (curva verde tratteggiata) la perlina si ferma in $-\theta_{\rm eq} = -1.11$, e la traiettoria è l'immagine speculare di quella precedente.

Il motivo è che l'equazione del moto non cambia se si scambiano $\theta \to -\theta$ e $\omega \to -\omega$. Se $\theta_{\rm eq}$ è un equilibrio stabile lo è quindi anche $-\theta_{\rm eq}$. Il sistema è simmetrico, ma la perlina deve finire da una parte sola: è la piccola perturbazione iniziale a decidere quale.

### Domanda 3: il periodo delle piccole oscillazioni

Ora $\gamma = 0$, e partiamo da $\theta_{\rm eq}$ con $\omega_0 = 0.01$. Per misurare il periodo cerchiamo gli istanti in cui la perlina passa per $\theta_{\rm eq}$ sempre nello stesso verso, interpolando linearmente tra due righe del file, e dividiamo il tempo tra il primo e l'ultimo passaggio per il numero di oscillazioni.

<img src="/images/lfc/2026_itinere_1_turno_1_periodo.png" alt="Periodo delle piccole oscillazioni in funzione di Omega" width="650">

* Per $\Omega = 0$ si trova $T = 6.2832 = 2\pi$: è il pendolo semplice.
* Aumentando $\Omega$ il periodo cresce, sempre più rapidamente avvicinandosi a $\Omega_c$.
* Superata la soglia il periodo decresce, e per $\Omega$ grande diventa più breve di quello del pendolo.

Il periodo ha quindi un picco nello stesso punto in cui, nella domanda 1, cambia la posizione di equilibrio. I due fatti sono collegati: un periodo che diverge significa che la forza di richiamo verso l'equilibrio si annulla, ed è proprio quello che succede quando $\theta = 0$ smette di essere stabile.

## Risultati e confronto con la teoria

Il confronto non era richiesto. Le formule sono quelle del riquadro "Per i curiosi" del testo: $\theta_{\rm eq} = 0$ e $T = 2\pi / \sqrt{1 - \Omega^2}$ per $\Omega < 1$, $\theta_{\rm eq} = \arccos(1/\Omega^2)$ e $T = 2\pi / \sqrt{\Omega^2 - 1/\Omega^2}$ per $\Omega > 1$.

| $\Omega$ | $\theta_{\rm eq}$ (simulazione) | $\theta_{\rm eq}$ (teoria) | $T$ (simulazione) | $T$ (teoria) |
|---|---|---|---|---|
| 0 | 0 | 0 | 6.2832 | 6.2832 |
| 0.3 | 0 | 0 | 6.5866 | 6.5866 |
| 0.6 | 0 | 0 | 7.8539 | 7.8540 |
| 0.8 | 0 | 0 | 10.4712 | 10.4720 |
| 0.9 | 0 | 0 | 14.4090 | 14.4146 |
| 0.95 | 0 | 0 | 20.0879 | 20.1223 |
| 1.05 | 0.4346 | 0.4346 | 14.2388 | 14.2115 |
| 1.1 | 0.5980 | 0.5980 | 10.1503 | 10.1453 |
| 1.2 | 0.8031 | 0.8031 | 7.2777 | 7.2768 |
| 1.5 | 1.1102 | 1.1102 | 4.6761 | 4.6760 |
| 2 | 1.3181 | 1.3181 | 3.2446 | 3.2446 |
| 2.5 | 1.4101 | 1.4101 | 2.5461 | 2.5461 |
| 3 | 1.4595 | 1.4595 | 2.1074 | 2.1074 |

Le differenze sul periodo sono massime vicino alla soglia, dove restano comunque sotto lo 0.2%. Non dipendono dall'integratore: lì la forza di richiamo è debole, l'ampiezza delle oscillazioni è più grande e l'approssimazione di *piccole* oscillazioni è un po' meno buona.

/*
 * Prova in itinere 2 - Random walk persistente (SOLUZIONE).
 *
 * Ogni camminatore ha una posizione x e una direzione s = +1 oppure -1.
 * All'inizio la direzione e' scelta a caso, con probabilita' 1/2 per ciascun
 * verso. A ogni passo:
 *   1. con probabilita' q la direzione si inverte (s -> -s), altrimenti resta
 *      la stessa;
 *   2. il camminatore si sposta di un passo nella direzione s: x -> x + s.
 * Il passo reticolare e l'intervallo di tempo tra due passi valgono 1, quindi
 * il tempo coincide con il numero di passi. Per q = 1/2 si ritrova il random
 * walk dell'esercitazione 7.
 *
 * nwalks camminatori indipendenti partono tutti da x = 0 e avanzano INSIEME.
 *
 * Uso:          ./persistente nsteps stride nwalks q seed
 * Output:       t mean_x msd  (condizione iniziale e poi una riga ogni stride passi)
 *               con nwalks = 1 la colonna mean_x e' la posizione dell'unico camminatore
 * Compilazione: gcc -Wall -O2 persistente.c -o persistente -lm
 */

#include <math.h>
#include <stdio.h>
#include <stdlib.h>

/* Lo stato di un camminatore: la posizione x e la direzione s (+1 o -1). */
typedef struct {
    double x;
    int s;
} Punto;

/* Il parametro del modello: la probabilita' q di invertire la direzione. */
typedef struct {
    double q;
} Sistema;

/* TODO 1: la direzione iniziale, +1 o -1 con probabilita' 1/2. */
int direzione_iniziale(void) {
    if(drand48() < 0.5) {
        return 1;
    }
    return -1;
}

/* TODO 2: un passo del camminatore *p. */
void passo(Punto *p, Sistema *sist) {
    if(drand48() < sist->q) {
        p->s = -p->s;
    }
    p->x += p->s;
}

/* TODO 3: medie sull'insieme degli N camminatori al tempo t. */
void misura(Punto *p, int N, double t) {
    double somma_x = 0.0;
    double somma_x2 = 0.0;
    for(int k = 0; k < N; k++) {
        somma_x += p[k].x;
        somma_x2 += p[k].x * p[k].x;
    }
    printf("%.10e %.10e %.10e\n", t, somma_x / N, somma_x2 / N);
}

/* ------------------------------------------------------------------------
 * Da qui in poi il programma e' gia' scritto e non va modificato.
 * ------------------------------------------------------------------------ */

int main(int argc, char *argv[]) {
    if(argc != 6) {
        fprintf(stderr, "Uso: %s nsteps stride nwalks q seed\n", argv[0]);
        return 1;
    }
    int nsteps = atoi(argv[1]);
    int stride = atoi(argv[2]);
    int nwalks = atoi(argv[3]);
    Sistema sist;
    sist.q = atof(argv[4]);
    int seed = atoi(argv[5]);
    if(nsteps < 0 || stride <= 0 || nwalks <= 0 || sist.q < 0.0 || sist.q > 1.0) {
        fprintf(stderr, "Errore: nsteps non negativo, stride e nwalks positivi, 0 <= q <= 1\n");
        return 1;
    }

    Punto *p = malloc(nwalks * sizeof(Punto));
    if(p == NULL) {
        fprintf(stderr, "Errore: memoria insufficiente\n");
        return 1;
    }

    srand48(seed);
    /* tutti i camminatori partono dall'origine, con una direzione a caso */
    for(int k = 0; k < nwalks; k++) {
        p[k].x = 0.0;
        p[k].s = direzione_iniziale();
    }

    for(int n = 0; n <= nsteps; n++) {
        if(n % stride == 0) {
            misura(p, nwalks, (double)n);
        }
        if(n < nsteps) {
            /* tutti i camminatori fanno un passo */
            for(int k = 0; k < nwalks; k++) {
                passo(&p[k], &sist);
            }
        }
    }

    free(p);
    return 0;
}

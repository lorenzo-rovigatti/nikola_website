/*
 * Prova in itinere 2 (secondo turno) - Particella attiva (SOLUZIONE).
 *
 * Una particella si muove lungo una retta con velocita' v0 * eta, dove eta
 * (la velocita' adimensionale) fluttua nel tempo secondo l'equazione
 *
 *     d eta / dt = - eta / tau + sqrt(2 / tau) xi(t),
 *
 * con xi(t) rumore bianco. Con il metodo di Eulero, in un passo dt:
 *
 *     eta_{n+1} = eta_n - eta_n dt / tau + sqrt(2 dt / tau) R_n
 *     x_{n+1}   = x_n + v0 eta_n dt
 *
 * dove le R_n sono numeri gaussiani indipendenti con media 0 e varianza 1.
 * All'inizio x = 0 ed eta e' estratto da una gaussiana con media 0 e
 * varianza 1. In tutta la prova dt = 0.01 e v0 = 1.
 *
 * nwalks particelle indipendenti avanzano INSIEME: a ogni passo il main
 * chiama passo una volta per ciascuna particella.
 *
 * Uso:          ./attiva nsteps stride nwalks tau seed
 * Output:       t mean_x msd  (condizione iniziale e poi una riga ogni stride passi)
 *               con nwalks = 1 la colonna mean_x e' la posizione dell'unica particella
 * Compilazione: gcc -Wall -O2 attiva.c -o attiva -lm
 */

#include <math.h>
#include <stdio.h>
#include <stdlib.h>

/* Lo stato di una particella: la posizione x e la variabile eta. */
typedef struct {
    double x;
    double eta;
} Punto;

/* I parametri: il passo di integrazione dt, la velocita' v0 e il tempo tau. */
typedef struct {
    double dt;
    double v0;
    double tau;
} Sistema;

/* Restituisce un numero gaussiano con media 0 e varianza 1 (Box-Muller,
 * nella versione con le variabili static vista a lezione). */
double gaussian() {
    static int has_spare = 0;
    static double spare = 0.0;

    if(has_spare) {
        has_spare = 0;
        return spare;
    }

    double u1 = 1.0 - drand48(); /* in (0,1]: il logaritmo non diverge */
    double u2 = drand48();
    double r = sqrt(-2.0 * log(u1));
    double theta = 2.0 * M_PI * u2;

    spare = r * sin(theta);
    has_spare = 1;
    return r * cos(theta);
}

/* TODO 1: un passo di Eulero per la particella *p. */
void passo(Punto *p, Sistema *sist) {
    double dt = sist->dt;
    double eta_vecchio = p->eta;
    p->eta += -p->eta * dt / sist->tau + sqrt(2.0 * dt / sist->tau) * gaussian();
    p->x += sist->v0 * eta_vecchio * dt;
}

/* TODO 2: medie sull'insieme delle N particelle al tempo t. */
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
        fprintf(stderr, "Uso: %s nsteps stride nwalks tau seed\n", argv[0]);
        return 1;
    }
    int nsteps = atoi(argv[1]);
    int stride = atoi(argv[2]);
    int nwalks = atoi(argv[3]);
    Sistema sist;
    sist.dt = 0.01;
    sist.v0 = 1.0;
    sist.tau = atof(argv[4]);
    int seed = atoi(argv[5]);
    if(nsteps < 0 || stride <= 0 || nwalks <= 0 || sist.tau <= 0.0) {
        fprintf(stderr, "Errore: nsteps non negativo, stride, nwalks e tau positivi\n");
        return 1;
    }

    Punto *p = malloc(nwalks * sizeof(Punto));
    if(p == NULL) {
        fprintf(stderr, "Errore: memoria insufficiente\n");
        return 1;
    }

    srand48(seed);
    /* tutte le particelle partono dall'origine, con eta gaussiano */
    for(int k = 0; k < nwalks; k++) {
        p[k].x = 0.0;
        /* il valore iniziale di eta, gaussiano con media 0 e varianza 1. */
        p[k].eta = gaussian();
    }

    for(int n = 0; n <= nsteps; n++) {
        if(n % stride == 0) {
            misura(p, nwalks, n * sist.dt);
        }
        if(n < nsteps) {
            /* tutte le particelle fanno un passo */
            for(int k = 0; k < nwalks; k++) {
                passo(&p[k], &sist);
            }
        }
    }

    free(p);
    return 0;
}

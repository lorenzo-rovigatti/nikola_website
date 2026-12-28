/*
 * SOLUZIONE. Entrambi gli integratori sono completi (nella prova ne bastava uno).
 * In main e' scelto rk4: per usare velocity Verlet basta scrivere velocity_verlet
 * nella riga del TODO 4.
 */
/*
 * Prova in itinere 1 (secondo turno) - Massa tra due molle.
 *
 * Equazione del moto (unita' adimensionali, k/m = 1, L0 = 1):
 *     dx / dt = v
 *     dv / dt = -2 x (1 - 1 / sqrt(d^2 + x^2)) - gamma v
 *
 * Uso:
 *     ./molle dt nsteps stride x0 v0 d gamma
 *
 * Output: quattro colonne, t x v E, per la condizione iniziale e poi
 * una riga ogni stride passi.
 *
 * Compilazione:
 *     gcc -Wall molle.c -o molle -lm
 *
 * Dovete:
 *   1. completare le funzioni molle ed energia (TODO 1 e TODO 2);
 *   2. scegliere UNO dei due integratori, velocity_verlet oppure rk4, e
 *      completarne l'implementazione (TODO 3);
 *   3. indicare in main l'integratore scelto (TODO 4).
 * Il resto del programma e' gia' scritto e non va modificato.
 */

#include <math.h>
#include <stdio.h>
#include <stdlib.h>

/* Lo stato del sistema: x e' lo spostamento della massa, v la sua velocita',
 * a l'accelerazione (usata solo da velocity Verlet).
 * La stessa struttura si usa per le derivate restituite dalla funzione
 * molle: dx / dt nel campo x e dv / dt nel campo v. */
typedef struct {
    double x;
    double v;
    double a;
} Punto;

/* I parametri: dt e' il passo di integrazione, d la semidistanza tra i due
 * punti fissi delle molle, gamma il coefficiente di attrito. */
typedef struct {
    double dt;
    double d;
    double gamma;
} Sistema;

/* Puntatore a una funzione che, dati il tempo t, lo stato s e i parametri
 * sist, restituisce le derivate (come nelle esercitazioni 4 e 5). */
typedef Punto (*Accelerazione)(double t, Punto s, const Sistema *sist);

/* Puntatore a un integratore: avanza lo stato *s di un passo sist->dt a
 * partire dal tempo t, usando solo la funzione f per conoscere le derivate. */
typedef void (*Integratore)(double t, Punto *s, const Sistema *sist, Accelerazione f);

/* TODO 1: le derivate del sistema.
 * Restituisce dx / dt = v nel campo x e
 * dv / dt = -2 x (1 - 1 / sqrt(d^2 + x^2)) - gamma v nel campo v.
 * Sostituite il valore provvisorio. */
Punto molle(double t, Punto s, const Sistema *sist) {
    (void) t;
    double l = sqrt(sist->d * sist->d + s.x * s.x);
    Punto der = {s.v, -2.0 * s.x * (1.0 - 1.0 / l) - sist->gamma * s.v, 0.0};
    return der;
}

/* TODO 2: l'energia meccanica
 * E = v^2 / 2 + (sqrt(d^2 + x^2) - 1)^2. */
double energia(Punto s, const Sistema *sist) {
    double l = sqrt(sist->d * sist->d + s.x * s.x);
    return 0.5 * s.v * s.v + (l - 1.0) * (l - 1.0);
}

/* TODO 3: completate UNO SOLO dei due integratori che seguono. Nessuno dei
 * due deve contenere nulla di specifico delle molle: le derivate si ottengono
 * solo chiamando f. */

/* Un passo di velocity Verlet. All'ingresso s->a contiene GIA'
 * l'accelerazione al tempo t (calcolata al passo precedente, oppure in main
 * prima del ciclo).
 *   1. v(t + dt/2) = v(t) + a(t) dt / 2
 *   2. x(t + dt)   = x(t) + v(t + dt/2) dt
 *   3. a(t + dt)   = accelerazione nella nuova posizione
 *   4. v(t + dt)   = v(t + dt/2) + a(t + dt) dt / 2
 * L'accelerazione e' nel campo v di cio' che restituisce f. Con l'attrito
 * l'accelerazione dipende anche dalla velocita' v(t + dt), che al passo 3 non
 * e' ancora nota: al suo posto si usa v(t + dt/2). */
void velocity_verlet(double t, Punto *s, const Sistema *sist, Accelerazione f) {
    double dt = sist->dt;

    /* passo 1: dopo questa riga s->v contiene v(t + dt/2) */
    s->v += 0.5 * dt * s->a;

    /* passo 2 */
    s->x += dt * s->v;
    /* passo 3: f vede la nuova posizione e la velocita' a meta' passo */
    s->a = f(t + dt, *s, sist).v;
    /* passo 4 */
    s->v += 0.5 * dt * s->a;
}

/* Un passo di RK4. Con y = (x, v):
 *   k1 = f(t, y)
 *   k2 = f(t + dt/2, y + k1 dt/2)
 *   k3 = f(t + dt/2, y + k2 dt/2)
 *   k4 = f(t + dt, y + k3 dt)
 *   y(t + dt) = y + (k1 + 2 k2 + 2 k3 + k4) dt / 6
 * Ogni k ha due componenti, nei campi x e v. */
void rk4(double t, Punto *s, const Sistema *sist, Accelerazione f) {
    double dt = sist->dt;

    Punto k1 = f(t, *s, sist);
    Punto tmp = {s->x + 0.5 * dt * k1.x, s->v + 0.5 * dt * k1.v, 0.0};
    Punto k2 = f(t + 0.5 * dt, tmp, sist);

    tmp.x = s->x + 0.5 * dt * k2.x;
    tmp.v = s->v + 0.5 * dt * k2.v;
    Punto k3 = f(t + 0.5 * dt, tmp, sist);
    tmp.x = s->x + dt * k3.x;
    tmp.v = s->v + dt * k3.v;
    Punto k4 = f(t + dt, tmp, sist);
    s->x += dt / 6. * (k1.x + 2. * k2.x + 2. * k3.x + k4.x);
    s->v += dt / 6. * (k1.v + 2. * k2.v + 2. * k3.v + k4.v);
}

/* ------------------------------------------------------------------------
 * Da qui in poi va modificata solo la riga marcata con TODO 4.
 * ------------------------------------------------------------------------ */

void stampa(double t, Punto s, const Sistema *sist) {
    printf("%.10e %.10e %.10e %.10e\n", t, s.x, s.v, energia(s, sist));
}

int main(int argc, char *argv[]) {
    if(argc != 8) {
        fprintf(stderr, "Uso: %s dt nsteps stride x0 v0 d gamma\n", argv[0]);
        return 1;
    }

    Sistema sist;
    sist.dt = atof(argv[1]);
    long nsteps = atol(argv[2]);
    long stride = atol(argv[3]);
    Punto s = {atof(argv[4]), atof(argv[5]), 0.0};
    sist.d = atof(argv[6]);
    sist.gamma = atof(argv[7]);

    if(sist.dt <= 0. || nsteps < 0 || stride <= 0 || sist.d <= 0. || sist.gamma < 0.) {
        fprintf(stderr, "dt, stride e d devono essere positivi, nsteps e gamma non negativi\n");
        return 1;
    }

    /* TODO 4: sostituite NULL con l'integratore scelto, velocity_verlet oppure rk4 */
    Integratore passo = rk4;
    if(passo == NULL) {
        fprintf(stderr, "Errore: scegliete l'integratore in main (TODO 4)\n");
        return 1;
    }

    /* accelerazione iniziale, necessaria a velocity Verlet (rk4 la ignora) */
    s.a = molle(0., s, &sist).v;

    stampa(0., s, &sist);
    for(long n = 1; n <= nsteps; n++) {
        passo((n - 1) * sist.dt, &s, &sist, molle);
        if(n % stride == 0) {
            stampa(n * sist.dt, s, &sist);
        }
    }

    return 0;
}

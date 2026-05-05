#include <stdio.h>
#include <stdlib.h>
#include <math.h>


typedef struct {
    int Nx;
    double dx, dt;
    double c, beta;

    double *u;       
    double *u_prev;
    double *u_next;

    int use_strict_boundry_condistions;
    int use_forcing;
    int forcing_index;   // x0 <-> index
    double omega;

    double *simulation_log;
    long long Nt;
    int sample_rate;
    long long Nt_sampled;

    double* energy_log;
} WaveState;

inline void set_initial_state(WaveState* s)
{
    for (int i = 0; i < s->Nx; i++) {

        double x = i * s->dx;

        s->u[i] = exp(-100 * (x - 0.5)*(x - 0.5)); 

        s->u_prev[i] = s->u[i]; 
    }
}

inline void set_boundary_conditions(WaveState* s)
{
    int Nx = s->Nx;
    if (s->use_strict_boundry_condistions == 1) {
        s->u[0] = 0.0;
        s->u[Nx-1] = 0.0;
        s->u_prev[0] = 0.0;
        s->u_prev[Nx-1] = 0.0;
    } else {
        s->u[0] = s->u[Nx-2];
        s->u[Nx-1] = s->u[1];
    }
}

void verlet_step(WaveState* state, double t)
{
    double *u_prev = state->u_prev;
    double *u = state->u;
    double *u_next = state->u_next;

    double dx = state->dx;
    double dt = state->dt;
    double beta = state->beta;

    double inv_dx2 = 1.0 / (dx * dx);

    int Nx = state->Nx;
    for (int i = 1; i < Nx-1; i++){

        double laplace = (u[i+1] + u[i-1] - 2.0*u[i]) * inv_dx2;

        double v = (u[i] - u_prev[i]) / dt;

        double f = 0.0;

        if (state->use_forcing && i == state->forcing_index) {
            f = cos(state->omega * t);
        }

        u_next[i] = 2.0 *u[i] - u_prev[i] + dt*dt * (laplace - 2.0*beta*v + f);
    }
}

inline double sqr_dx(double u_next, double u_prev, double dx)
{
    double du = (u_next - u_prev) / (2.0 * dx);
    return du * du;
}

inline double sqr_dt(double u, double u_prev, double dt)
{
    double du = (u - u_prev) / dt;
    return du * du;
}

double compute_energy(double *u, double *u_prev,
                      int Nx, double dx, double dt)
{
    double E = 0.0;
    for (int i = 1; i < Nx - 1; i++) {
        double kinetic = sqr_dt(u[i], u_prev[i], dt);
        double potential = sqr_dx(u[i+1], u[i-1], dx);
        E += 0.5 * (kinetic + potential);
    }
    return E * dx;
}




void simulate_verlet(double t_max, double dt, WaveState* state)
{
    if (!state){
        fprintf(stderr, "Null pointer passed to simulate_verlet\n");
        return;
    }
    long long steps = (long long)(t_max / dt);
    //state->Nt = steps;
    int sample = state->sample_rate > 0 ? state->sample_rate : 1;
    set_initial_state(state);
    double E = 0.0;

    for (long long step = 0; step < steps; step++) {

        double t = step * dt;
        //--------
        verlet_step(state, t);
        set_boundary_conditions(state);
        //--------
        E = compute_energy(state->u, state->u_prev, state->Nx, state->dx, state->dt);
        //--------
        if (state->simulation_log && step % sample == 0){
            long long t_idx = step / sample;
            for (int i = 0; i < state->Nx; i++){
                state->simulation_log[t_idx * state->Nx + i] = state->u[i];
            }
        }
        //--------
        if (state->energy_log && step % sample == 0){
            long long t_idx = step / sample;
            state->energy_log[t_idx] = E;
        }
        double *tmp = state->u_prev;
        state->u_prev = state->u;
        state->u = state->u_next;
        state->u_next = tmp;

        if (step % (steps / 100) == 0) {
            printf("\r[DEBUG C] Progress: %d%%", (int)((long long)step * 100 / steps));
            fflush(stdout); 
        }
    }
}

void resonance_scan(WaveState* state,
                    double t_max, int idx_start, int idx_end,
                    double omega_start, double omega_end,
                    int num_omegas,
                    double* scan_results)
{
    double dt = state->dt;
    double d_omega = (omega_end - omega_start) / (num_omegas - 1);

    for (int w = 0; w < num_omegas; w++) {

        double omega = omega_start + w * d_omega;
        state->omega = omega;
        //printf("\r[DEBUG C] Omega: %f\n", omega);

        set_initial_state(state);

        simulate_verlet(t_max, dt, state);

        if (idx_start >= state->Nt_sampled){ 
             printf("[DEBUG C] Warning idx_start > Nt_sampled, skipping this omega: %f\n", omega);
            return;
        }
        if (idx_start < 0){
                printf("[DEBUG C] Warning idx_start < 0, resetting to 0\n");
                idx_start = 0;
        } 
        if (idx_end > state->Nt_sampled) {
            printf("[DEBUG C] Warning idx_end > Nt_sampled, resetting to Nt_sampled\n");
            idx_end = state->Nt_sampled;
        }

        double sum = 0.0;
        int count = 0;
        for (int i = idx_start; i < idx_end; i++) {
            sum += state->energy_log[i];
            count++;
        }
        scan_results[w] = sum / count;
    }
}

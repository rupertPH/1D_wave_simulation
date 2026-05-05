print("Importing python modules...")
import os
from ctypes import *
import matplotlib.pyplot as plt
import numpy as np
print("[OK]")
# --------------------------
print("Loading C library...")
PATH_to_solver = os.path.join(os.path.dirname(__file__),"..","solver/solver_lib.so")
LIB_solver = cdll.LoadLibrary(PATH_to_solver)
print("[OK]")

# ----Prototyping C functions ---
class WaveState(Structure):
    _fields_ = [
        ("Nx", c_int),
        ("dx", c_double),
        ("dt", c_double),
        ("c", c_double),
        ("beta", c_double),

        ("u", POINTER(c_double)),
        ("u_prev", POINTER(c_double)),
        ("u_next", POINTER(c_double)),

        ("use_strict_boundry_condistions", c_int),
        ("use_forcing", c_int),
        ("forcing_index", c_int),
        ("omega", c_double),

        ("simulation_log", POINTER(c_double)),
        ("Nt", c_longlong),
        ("sample_rate", c_int),
        ("Nt_sampled", c_longlong),

        ("energy_log", POINTER(c_double))
    ]


resonance_scan = LIB_solver.resonance_scan
resonance_scan.argtypes = [POINTER(WaveState),
                           c_double, c_int, c_int, 
                           c_double, c_double, c_int,
                           POINTER(c_double)]

resonance_scan.restype = None


#---- Helper functions ----
def check_stability(c, dt, dx):
    CFL = c * dt / dx

    if CFL > 1:
        raise ValueError(
            f"Unstable scheme! CFL = {CFL:.6f} > 1. "
            "Reduce dt or increase dx."
        )
    else: 
        print(f"[OK] Stability condition satisfied. CFL = {CFL:.6f} <= 1.")


#---- Parameters ----

dt = 1e-4 # [s] 
discrete_parts_Nx = 100
length_L = 1
dx = 1.0 / (discrete_parts_Nx - 1)
t_start = 16
t_end = 20 # [s]
#t_max = t_end + t_start
t_max = 25


use_strict_boundry_conditions = 1 # 0 - loose, 1 - strict
use_forcing = 1 #0 - no forcing term, 1 - forcing term 
forcing_position = 0.4
forcing_index = int(forcing_position * (discrete_parts_Nx - 1)) #<-- index of the forcing term

wave_propagation_velocity = 1 # c = 1
beta = 1 # Damping coefficient
omega = np.pi / 2

Nt = int(t_max / dt)
sample_rate = Nt // 1000 # Sample 1000 points
Nt_sampled = Nt // sample_rate
# scan parameters
omega_start = 0
omega_end = 10 * np.pi
omega_steps = 100


time_axis = np.arange(Nt_sampled) * dt * sample_rate
idx_start = np.searchsorted(time_axis, t_start)
idx_end   = np.searchsorted(time_axis, t_end)
print(f"start->{idx_start}")
print(f"end->{idx_end}")

#---- Simulate ----
print("Simulating...\n")

check_stability(wave_propagation_velocity, dt, dx)

u = (c_double * discrete_parts_Nx)()
u_prev = (c_double * discrete_parts_Nx)()
u_next = (c_double * discrete_parts_Nx)()
simulation_log = (c_double * (discrete_parts_Nx * Nt_sampled))()
energy_log = (c_double * Nt_sampled)()
scan_results = (c_double * omega_steps)()

for i in range(discrete_parts_Nx):
    u[i] = 0.0
    u_prev[i] = 0.0
    u_next[i] = 0.0

state = WaveState(
    Nx=discrete_parts_Nx,
    dx=dx,
    dt=dt,
    c=wave_propagation_velocity,
    beta=beta,

    u=u,
    u_prev=u_prev,
    u_next=u_next,

    use_strict_boundry_condistions=use_strict_boundry_conditions,
    use_forcing=use_forcing,
    forcing_index=forcing_index,
    omega=omega,

    simulation_log=simulation_log,
    Nt=Nt,
    sample_rate=sample_rate,
    Nt_sampled=Nt_sampled,

    energy_log=energy_log
)

print("--------------------------")
print("[DEBUG py] Parameters:\n")
print(f"Nx = {state.Nx}")
print(f"u_0 = {state.u[0]}")
print(f"c = {state.c}")
print(f"use_strict_boundry_condistions = {state.use_strict_boundry_condistions}")
print(f"use_forcing = {state.use_forcing}")
print(f"forcing_index = {state.forcing_index}")
print(f"omega = {state.omega}")
print(f"Nt = {state.Nt}")
print(f"sample_rate = {state.sample_rate}")
print(f"Nt_sampled = {state.Nt_sampled}")
print("--------------------------")


resonance_scan(byref(state), 
               t_max, idx_start, idx_end, 
               omega_start, omega_end, omega_steps, 
               scan_results)


print("[DEBUG py] Data preparation for plotting...")

scan_np = np.ctypeslib.as_array(scan_results)

print("Done\n")

print("Plotting...")
omega_axis = np.linspace(omega_start, omega_end, omega_steps)

plt.figure()
plt.plot(omega_axis, scan_np)

plt.xlabel(r"$\omega$")
plt.ylabel(r"$\langle E \rangle$")
plt.title("Resonance scan")
plt.grid(True, linestyle="--", alpha=0.6)
plt.savefig("plots/resonance_scan2.png", dpi=200, bbox_inches="tight")
plt.show()

print("Done\n")
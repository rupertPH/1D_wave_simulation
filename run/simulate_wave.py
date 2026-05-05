print("Importing python modules...")
import os
from ctypes import *
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.animation import FFMpegWriter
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

simulate_verlet_wave = LIB_solver.simulate_verlet
simulate_verlet_wave.argtypes = [
                    c_double, c_double,
                    POINTER(WaveState)]

simulate_verlet_wave.restype = None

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
t_max = 5 # [s]

use_strict_boundry_conditions = 0 # 0 - loose, 1 - strict
use_forcing = 0 #0 - no forcing term, 1 - forcing term 
forcing_position = 0.5
forcing_index = int(forcing_position * (discrete_parts_Nx - 1))

wave_propagation_velocity = 1 # c = 1
beta = 0 # Damping coefficient
omega = np.pi / 2

Nt = int(t_max / dt)
sample_rate = Nt // 1000 # Sample 1000 points
Nt_sampled = Nt // sample_rate
# run options
save_animation = False # True to save animation as mp4; quite slow




#---- Simulate ----
print("Simulating...\n")

check_stability(wave_propagation_velocity, dt, dx)

u = (c_double * discrete_parts_Nx)()
u_prev = (c_double * discrete_parts_Nx)()
u_next = (c_double * discrete_parts_Nx)()
simulation_log = (c_double * (discrete_parts_Nx * Nt_sampled))()
energy_log = (c_double * Nt_sampled)()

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

simulate_verlet_wave(t_max, dt, byref(state))

print("[DEBUG py] Data preparation for plotting...")

sim_log_np = np.ctypeslib.as_array(
    state.simulation_log,
    shape=(state.Nt_sampled, state.Nx)
)

x_axis = np.linspace(0, length_L, state.Nx)
time_axis = np.arange(Nt_sampled) * dt * sample_rate

print("Done\n")

print("Plotting...")
plt.imshow(sim_log_np, aspect='auto', origin='lower', extent=[0, length_L, 0, t_max])
plt.colorbar(label="u(x,t)")
plt.xlabel("x [m]")
plt.ylabel("time [s]")
plt.title("Wave propagation")
plt.savefig("plots/wave_heatmap.png", dpi=300, bbox_inches='tight')
plt.show()

print("Done\n")

print("Animation...\n")

fig, ax = plt.subplots()

line, = ax.plot(x_axis, sim_log_np[0])
ax.set_ylim(sim_log_np.min(), sim_log_np.max())
ax.set_title("Wave propagation")
ax.set_xlabel("x [m]")
ax.set_ylabel("u [m]")
ax.grid(True, linestyle='--', alpha=0.7)
title = ax.set_title("")

def update(frame):
    line.set_ydata(sim_log_np[frame])
    title.set_text(f"t = {time_axis[frame]:.5f} s")
    return line, title

ani = FuncAnimation(
    fig,
    update,
    frames=len(time_axis),
    interval=20,
    blit=False # False necessary to update title, but may reduce performance
)

if(save_animation == True):
    ani.save(
        "plots/wave.mp4",
        writer=FFMpegWriter(fps=15),
        dpi=150
    )

plt.show()

print("DONE\n")

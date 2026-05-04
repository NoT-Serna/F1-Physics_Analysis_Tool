import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import tkinter as tk
from tkinter import ttk

# =========================
# GLOBAL STATE
# =========================
params = {
    "masa": 605,
    "potencia": 671000,
    "mu": 1.5,
    "frenado": -10,
    "drag": 0.4
}

simulation_state = {
    "v": 0.0,
    "a": 0.0,
    "index": 0
}

# =========================
# SIMULATION (REAL-TIME)
# =========================
def start_simulation():

    g = 9.81

    # Track
    t = np.linspace(0, 2*np.pi, 500)
    x = 100 * np.cos(t)
    y = 60 * np.sin(t)

    # Curvature
    dx = np.gradient(x)
    dy = np.gradient(y)
    ddx = np.gradient(dx)
    ddy = np.gradient(dy)

    radio = ((dx**2 + dy**2)**1.5) / np.abs(dx*ddy - dy*ddx + 1e-6)

    # Plot
    fig, (ax_data, ax_track) = plt.subplots(1, 2, figsize=(12, 5))

    ax_data.set_title("Telemetría")
    text_vel = ax_data.text(0.1, 0.6, "", fontsize=12)
    text_acc = ax_data.text(0.1, 0.4, "", fontsize=12)
    ax_data.axis('off')

    ax_track.plot(x, y, 'gray')
    car, = ax_track.plot([], [], 'ro', markersize=8)
    ax_track.set_title("Trayectoria")
    ax_track.set_aspect('equal')

    dt = 0.05

    def update(frame):
        i = simulation_state["index"]

        # 🔥 LIVE PARAMETERS
        m = params["masa"]
        P = params["potencia"]
        mu_val = params["mu"]
        a_freno = params["frenado"]
        k_drag = params["drag"]

        v_prev = simulation_state["v"]

        # Physics
        F_motor = P / max(v_prev, 10)
        F_drag = k_drag * v_prev**2
        a_engine = (F_motor - F_drag) / m

        v_max_curve = np.sqrt(mu_val * g * radio[i])

        if v_prev > v_max_curve:
            a = a_freno
            v = max(v_max_curve, v_prev + a_freno * dt)
        else:
            a = a_engine
            v = v_prev + a_engine * dt

        # Save state
        simulation_state["v"] = v
        simulation_state["a"] = a
        simulation_state["index"] = (i + 1) % len(x)

        # Update visuals
        car.set_data([x[i]], [y[i]])
        car.set_color(plt.cm.jet(v / (100 + 1e-6)))

        text_vel.set_text(f"Velocidad: {v:.2f} m/s")
        text_acc.set_text(f"Aceleración: {a:.2f} m/s²")

        return car, text_vel, text_acc

    anim = FuncAnimation(fig, update, interval=30, cache_frame_data=False)
    plt.show()


# =========================
# GUI
# =========================
def create_gui():
    root = tk.Tk()
    root.title("F1 Real-Time Simulator")
    root.configure(bg="#0b0b0b")

    style = ttk.Style()
    style.theme_use('clam')

    style.configure("TLabel", background="#0b0b0b", foreground="white")
    style.configure("Header.TLabel", font=("Arial", 16, "bold"), foreground="#e10600")

    ttk.Label(root, text="🏎️ F1 Real-Time Simulator", style="Header.TLabel").pack(pady=10)

    frame = tk.Frame(root, bg="#0b0b0b")
    frame.pack(padx=10, pady=10)

    # -------------------------
    # PARAM UPDATE (simple now)
    # -------------------------
    def update_param(name, val):
        params[name] = float(val)

    # -------------------------
    # SLIDERS
    # -------------------------
    def create_slider(label, param, minv, maxv):
        ttk.Label(frame, text=label).pack(anchor="w")
        slider = ttk.Scale(frame, from_=minv, to=maxv,
                           command=lambda v: update_param(param, v))
        slider.pack(fill="x", pady=3)

    create_slider("Masa (kg)", "masa", 500, 800)
    create_slider("Potencia (W)", "potencia", 400000, 1000000)

    # -------------------------
    # GRIP (μ) — NEW SYSTEM
    # -------------------------
    ttk.Label(frame, text="Condición de pista (Grip)").pack(anchor="w")

    mu_label = tk.Label(frame,
                        text="☀️ Seco",
                        bg="#0b0b0b",
                        fg="#00ff88",
                        font=("Arial", 10, "bold"))
    mu_label.pack(pady=5)

    def update_mu(val):
        mu_val = float(val)
        params["mu"] = mu_val

        if mu_val <= 1.05:
            mu_label.config(text="🌧️ Mojado", fg="#00aaff")
        elif mu_val >= 1.55:
            mu_label.config(text="☀️ Seco", fg="#00ff88")
        else:
            mu_label.config(text="⚠️ Transición", fg="#ffaa00")

    mu_slider = ttk.Scale(frame, from_=0.8, to=1.6, command=update_mu)
    mu_slider.set(1.5)
    mu_slider.pack(fill="x", pady=3)

    # -------------------------
    create_slider("Frenado (m/s²)", "frenado", -15, -5)
    create_slider("Drag", "drag", 0.1, 1.0)

    # -------------------------
    # START BUTTON
    # -------------------------
    tk.Button(root,
              text="🚀 Iniciar Simulación",
              bg="#e10600",
              fg="white",
              font=("Arial", 12, "bold"),
              command=start_simulation).pack(pady=15)

    root.mainloop()


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    create_gui()
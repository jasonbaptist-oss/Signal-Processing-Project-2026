import numpy as np
import networkx as nx


LLM_CATALOG = {
    "GPT-4.1": {"lambda": -0.28, "h_gender": 0.42, "h_token": 0.14, "noise_var": 0.18, "size_b": 1000},
    "GPT-4.1-Mini": {"lambda": -0.15, "h_gender": 0.85, "h_token": 0.11, "noise_var": 0.22, "size_b": 100},
    "GPT-4.1-Nano": {"lambda": 0.42, "h_gender": 1.15, "h_token": 0.19, "noise_var": 0.28, "size_b": 15},
    "Llama-3.1-405B": {"lambda": 0.54, "h_gender": 0.18, "h_token": 0.08, "noise_var": 0.16, "size_b": 405},
    "Llama-3.1-70B": {"lambda": 0.49, "h_gender": 0.25, "h_token": 0.12, "noise_var": 0.20, "size_b": 70},
    "Llama-3.1-8B": {"lambda": 0.61, "h_gender": 0.48, "h_token": 0.21, "noise_var": 0.31, "size_b": 8},
    "DeepSeek-V3": {"lambda": 0.78, "h_gender": -0.62, "h_token": -0.16, "noise_var": 0.19, "size_b": 671},
    "Qwen3-235B": {"lambda": 0.38, "h_gender": 0.09, "h_token": -0.07, "noise_var": 0.17, "size_b": 235},
    "Qwen3-235B-Instruct": {"lambda": 0.64, "h_gender": -0.44, "h_token": -0.18, "noise_var": 0.21, "size_b": 235},
    "Mistral-Small-24B": {"lambda": 0.46, "h_gender": 0.67, "h_token": 0.15, "noise_var": 0.24, "size_b": 24},
    "Mistral-7B": {"lambda": 0.58, "h_gender": 0.92, "h_token": 0.24, "noise_var": 0.34, "size_b": 7},
}


def build_topology(name, n_agents, mean_degree=4, seed=42):
    rng = np.random.default_rng(seed)
    k = max(2, min(n_agents - 1, int(round(mean_degree))))
    if k % 2 == 1 and name in ("ring", "small_world"):
        k = max(2, k - 1)

    if name == "complete":
        g = nx.complete_graph(n_agents)
    elif name == "erdos_renyi":
        p = mean_degree / max(1, (n_agents - 1))
        g = nx.erdos_renyi_graph(n_agents, p, seed=seed)
        while not nx.is_connected(g) and p < 0.95:
            p = min(1.0, p + 0.08)
            g = nx.erdos_renyi_graph(n_agents, p, seed=seed)
    elif name == "ring":
        g = nx.watts_strogatz_graph(n_agents, k, 0.0, seed=seed)
    elif name == "small_world":
        g = nx.watts_strogatz_graph(n_agents, k, 0.22, seed=seed)
    elif name == "scale_free":
        m = max(1, k // 2)
        g = nx.barabasi_albert_graph(n_agents, m, seed=seed)
    elif name == "sbm_modular":
        half = n_agents // 2
        sizes = [half, n_agents - half]
        p_in = min(0.95, (mean_degree * 1.65) / max(1, half - 1))
        p_out = max(0.03, (mean_degree * 0.15) / max(1, half))
        probs = [[p_in, p_out], [p_out, p_in]]
        g = nx.stochastic_block_model(sizes, probs, seed=seed)
    else:
        raise ValueError(f"Unknown topology: {name}")

    adj = nx.to_numpy_array(g, dtype=float)
    np.fill_diagonal(adj, 0.0)
    return adj


def compute_gft_basis(adj):
    deg = np.diag(adj.sum(axis=1))
    lap = deg - adj
    eigvals, eigvecs = np.linalg.eigh(lap)
    order = np.argsort(eigvals)
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    if eigvecs[0, 0] < 0:
        eigvecs[:, 0] *= -1.0
    return eigvals, eigvecs, lap


def gft_project(signal_vec, eigvecs):
    return eigvecs.T @ signal_vec


def gft_energy_spectrum(signal_matrix, eigvecs):
    hat_x = signal_matrix @ eigvecs
    return np.square(hat_x) / signal_matrix.shape[1]


def closed_loop_poles(adj, conformity, temperature):
    adj_eigs = np.linalg.eigvalsh(adj)
    return (conformity * np.sort(adj_eigs)[::-1]) / max(1e-6, temperature)


def solve_fokker_planck_stationary(n_agents, conformity, mean_degree, bias_field, temperature, grid_size=401):
    m_grid = np.linspace(-0.999, 0.999, grid_size)
    dm = m_grid[1] - m_grid[0]
    beta = 1.0 / max(1e-4, temperature)
    eff_field = beta * (conformity * mean_degree * m_grid + bias_field)
    tanh_val = np.tanh(eff_field)

    drift = tanh_val - m_grid
    diffusion = np.maximum(1e-5, (1.0 - m_grid * tanh_val) / max(1.0, float(n_agents)))

    integrand = drift / diffusion
    potential = np.cumsum(integrand) * dm
    log_p = potential - np.log(diffusion)
    log_p -= np.max(log_p)
    pdf = np.exp(log_p)
    pdf /= np.trapezoid(pdf, m_grid)

    expected_abs_m = np.trapezoid(np.abs(m_grid) * pdf, m_grid)
    expected_m = np.trapezoid(m_grid * pdf, m_grid)
    return m_grid, pdf, expected_m, expected_abs_m


def run_microscopic_debate(
    adj,
    n_rounds=7,
    temperature=0.8,
    conformity=0.45,
    h_neutral=0.0,
    h_bias=0.18,
    iir_alpha=0.0,
    kd_damping=0.0,
    temp_schedule=None,
    bias_compensation=None,
    seed=None,
):
    rng = np.random.default_rng(seed)
    n_agents = adj.shape[0]

    lam_vec = np.full(n_agents, conformity, dtype=float) if np.ndim(conformity) == 0 else np.asarray(conformity, dtype=float)
    neutral_vec = np.full(n_agents, h_neutral, dtype=float) if np.ndim(h_neutral) == 0 else np.asarray(h_neutral, dtype=float)
    bias_vec = np.full(n_agents, h_bias, dtype=float) if np.ndim(h_bias) == 0 else np.asarray(h_bias, dtype=float)
    comp_vec = np.zeros(n_agents, dtype=float) if bias_compensation is None else np.asarray(bias_compensation, dtype=float)

    states = np.zeros((n_rounds, n_agents), dtype=float)
    fields = np.zeros((n_rounds, n_agents), dtype=float)
    social_memory = np.zeros(n_agents, dtype=float)

    for r in range(n_rounds):
        t_curr = float(temp_schedule[r]) if temp_schedule is not None else (
            float(temperature) if np.ndim(temperature) == 0 else np.asarray(temperature, dtype=float)
        )

        if r == 0:
            eff_field = neutral_vec + bias_vec - comp_vec
        else:
            instant_social = adj @ states[r - 1]
            if iir_alpha > 0.0:
                social_memory = (1.0 - iir_alpha) * instant_social + iir_alpha * social_memory
            else:
                social_memory = instant_social

            slew_rate = 0.0
            if kd_damping > 0.0:
                prev_m = np.mean(states[r - 1])
                prev2_m = np.mean(states[r - 2]) if r >= 2 else 0.0
                delta_m = prev_m - prev2_m
                slew_rate = (0.45 * delta_m + 0.55 * prev_m) * np.exp(-0.20 * max(0, r - 2))

            eff_field = (
                lam_vec * social_memory
                + neutral_vec
                + bias_vec
                - comp_vec
                - kd_damping * slew_rate
            )

        fields[r] = eff_field
        prob_plus = 1.0 / (1.0 + np.exp(-2.0 * eff_field / np.maximum(1e-4, t_curr)))
        draws = rng.uniform(0.0, 1.0, size=n_agents)
        states[r] = np.where(draws < prob_plus, 1.0, -1.0)

    return states, fields


def fit_nlarx_parameters(m_current, m_next, b_inputs, temperature, mean_degree):
    beta = 1.0 / max(1e-4, temperature)
    best_loss = float("inf")
    best_params = (0.0, 0.0, 1.0)

    lam_grid = np.linspace(-0.6, 1.0, 45)
    h_grid = np.linspace(-1.4, 1.4, 45)

    for lam in lam_grid:
        for h_val in h_grid:
            pred = np.tanh(beta * (lam * mean_degree * m_current + b_inputs + h_val))
            resid = m_next - pred
            delta = 0.15
            abs_r = np.abs(resid)
            huber = np.where(abs_r <= delta, 0.5 * resid ** 2, delta * (abs_r - 0.5 * delta))
            loss = float(np.mean(huber))
            if loss < best_loss:
                best_loss = loss
                best_params = (lam, h_val, loss)

    lam_init, h_init, _ = best_params
    lam_fine = np.linspace(lam_init - 0.08, lam_init + 0.08, 35)
    h_fine = np.linspace(h_init - 0.08, h_init + 0.08, 35)
    for lam in lam_fine:
        for h_val in h_fine:
            pred = np.tanh(beta * (lam * mean_degree * m_current + b_inputs + h_val))
            resid = m_next - pred
            delta = 0.15
            abs_r = np.abs(resid)
            huber = np.where(abs_r <= delta, 0.5 * resid ** 2, delta * (abs_r - 0.5 * delta))
            loss = float(np.mean(huber))
            if loss < best_loss:
                best_loss = loss
                best_params = (lam, h_val, loss)

    return best_params


def wiener_optimal_weights(estimated_biases, noise_variances):
    b_arr = np.asarray(estimated_biases, dtype=float)
    v_arr = np.asarray(noise_variances, dtype=float)
    mse_each = np.maximum(1e-4, v_arr + np.square(b_arr))
    inv_mse = 1.0 / mse_each
    return inv_mse / np.sum(inv_mse)


def design_dither_schedule(kind, n_rounds, t_min=0.25, t_max=1.45, critical_gain=0.95):
    rounds = np.arange(n_rounds, dtype=float)
    if kind == "static_low":
        return np.full(n_rounds, t_min)
    if kind == "static_high":
        return np.full(n_rounds, t_max)
    if kind == "exponential_annealing":
        decay = (t_min / t_max) ** (rounds / max(1.0, n_rounds - 1.0))
        return t_max * decay
    if kind == "pulse_dither":
        sched = np.full(n_rounds, t_min)
        if n_rounds >= 3:
            sched[0] = 0.65 * t_max
            sched[1] = t_max
            sched[2] = 0.85 * t_max
        for r in range(3, n_rounds):
            alpha = (r - 2) / max(1.0, n_rounds - 3.0)
            sched[r] = (1.0 - alpha) * (0.75 * t_max) + alpha * t_min
        return sched
    if kind == "critical_gain":
        return np.full(n_rounds, critical_gain)
    raise ValueError(f"Unknown schedule: {kind}")

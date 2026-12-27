"""Agent-based model of passenger-EV adoption in Pakistan.

Each agent is a car-buying household placed on a Watts-Strogatz small-world
network. Every simulated year:

1. EV owners judge their car by its real energy use: owners whose real/rated
   consumption ratio is within their tolerance hold a positive attitude, the
   rest a negative one.
2. Non-owners update their attitude from their friends:
   * a negative non-owner turns positive when at least ``theta`` of its friends
     are positive (threshold rule, Granovetter 1978; Li et al. 2020);
   * a positive non-owner turns negative when at least ``theta_neg`` of its
     friends are negative; if both thresholds are met the attitude is kept.
   EV owners' opinions, which reflect their real energy use, count
   ``owner_weight`` times as much as other friends' opinions.
   A small share of attitudes also flips at random.
3. Households whose car has reached the end of its holding period buy a new
   one. Only households with a positive attitude consider EVs. Each considers
   the models in its own price band and chooses by a multinomial logit on the net
   utility V = W - TCO (Eqs. 1-5 of the paper), which represents bounded
   rationality.

The model returns yearly EV fleet share, EV share of new-car sales and the share
of positive attitudes.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

import networkx as nx
import numpy as np
import scipy.sparse as sp

from .params import Params, VEHICLES


def annuity_factor(rho: float, years: int) -> float:
    """Present value of 1 PKR paid at the end of each year for `years` years."""
    return (1.0 - (1.0 + rho) ** (-years)) / rho


def build_network(n: int, k: int, p: float, rng: np.random.Generator) -> sp.csr_matrix:
    k = max(2, int(k) - int(k) % 2)  # Watts-Strogatz needs an even K
    g = nx.watts_strogatz_graph(n, k, p, seed=int(rng.integers(0, 2**31 - 1)))
    return nx.to_scipy_sparse_array(g, format="csr", dtype=np.float64)


@dataclass
class RunResult:
    years: np.ndarray
    fleet_share: np.ndarray      # share of agents owning an EV at year end
    sales_share: np.ndarray      # EV share of the year's purchases
    positive_share: np.ndarray   # share of agents with a positive attitude
    n_bought: np.ndarray         # new cars bought in the year
    n_ev_bought: np.ndarray      # new EVs bought in the year
    ev_kwh: np.ndarray           # grid electricity drawn by EVs (kWh, real use incl. losses)
    petrol_l: np.ndarray         # petrol burnt by the households' cars (litres)
    model_counts: np.ndarray     # purchases by vehicle model, shape (years, models)


class EVAdoptionModel:
    def __init__(self, params: Params, seed: int = 0):
        self.p = params
        self.rng = np.random.default_rng(seed)
        n = params.n_agents
        rng = self.rng

        # --- static household attributes ---------------------------------------
        self.budget = params.budget_median * np.exp(params.budget_sigma * rng.standard_normal(n))
        self.km = params.km_median * np.exp(params.km_sigma * rng.standard_normal(n))
        self.home = rng.random(n) < params.home_charging_share
        self.theta = np.full(n, params.theta)

        # --- network -------------------------------------------------------------
        self.adj = build_network(n, params.k_neighbours, params.rewire_p, rng)
        self.deg = np.asarray(self.adj.sum(axis=1)).ravel()
        self.deg[self.deg == 0] = 1.0

        # --- dynamic state ---------------------------------------------------------
        self.lifetime = self._draw_lifetime(n)
        self.age = rng.random(n) * self.lifetime
        self.owns_ev = rng.random(n) < params.init_ev_share
        self.gap = np.where(self.owns_ev, self._draw_gap(n), np.nan)
        satisfied = self.gap <= params.tolerance
        self.positive = np.where(self.owns_ev, satisfied, rng.random(n) < params.init_positive)
        # continuous-attitude variant (robustness check): attitudes in [0, 1],
        # positive means >= 0.5; drawn so that the initial positive share is a
        self.attitude = None
        if params.opinion_model == "continuous":
            from scipy.stats import norm
            m = 0.5 + params.opinion_sd0 * norm.ppf(np.clip(params.init_positive, 1e-6, 1 - 1e-6))
            self.attitude = np.clip(m + params.opinion_sd0 * rng.standard_normal(n), 0.0, 1.0)
            self.attitude[self.owns_ev] = satisfied[self.owns_ev].astype(float)
            self.positive = self.attitude >= 0.5

        # --- vehicle table -------------------------------------------------------
        self.is_ev = np.array([v["ev"] for v in VEHICLES])
        self.base_price = np.array([v["price"] for v in VEHICLES], dtype=float)
        self.range_km = np.array([v["range_km"] for v in VEHICLES], dtype=float)
        self.eff = np.array([v["eff"] for v in VEHICLES], dtype=float)
        self.current_levy = np.array([v["levy"] for v in VEHICLES], dtype=float)

        # --- energy bookkeeping (separate random stream: choices are unaffected) --
        aux = np.random.default_rng(seed + 1_000_003)
        ev_idx = np.flatnonzero(self.is_ev)
        self.model_idx = np.full(n, -1)          # -1 = legacy or used petrol car
        self.model_idx[self.owns_ev] = aux.choice(ev_idx, size=int(self.owns_ev.sum()))

    # ------------------------------------------------------------------ helpers
    def _draw_lifetime(self, n: int) -> np.ndarray:
        p = self.p
        return np.clip(p.lifetime_mean + p.lifetime_sd * self.rng.standard_normal(n), 3.0, 15.0)

    def _draw_gap(self, n: int) -> np.ndarray:
        return 1.0 + (self.p.gap_max - 1.0) * self.rng.random(n)

    def prices(self, year: int) -> np.ndarray:
        """Ex-factory prices in `year`: EVs get cheaper, ICEVs can carry a higher levy."""
        p = self.p
        t = year - p.start_year
        t_early = min(t, 2035 - p.start_year)
        t_late = max(0, t - (2035 - p.start_year))
        ev_factor = (1 - p.ev_price_decline) ** t_early * (1 - p.ev_price_decline_late) ** t_late
        price = self.base_price.copy()
        price[self.is_ev] *= ev_factor
        if p.ice_levy >= 0:  # replace the current CSL by a flat levy
            ice = ~self.is_ev
            price[ice] = price[ice] / (1 + self.current_levy[ice]) * (1 + p.ice_levy)
        return price

    def net_utility(self, idx: np.ndarray, year: int) -> np.ndarray:
        """V = W - TCO - xi*EV for households `idx` (rows) and every model (columns)."""
        p = self.p
        price = self.prices(year)
        km = self.km[idx][:, None]
        home = self.home[idx][:, None]

        # Eq. (3): purchase cost after subsidy
        cp = price[None, :] - np.where(self.is_ev, p.ev_subsidy, 0.0)[None, :]

        # annual running cost: energy + maintenance + insurance (+ charging time cost)
        elec = np.where(home,
                        p.home_charge_fraction * p.home_elec_price
                        + (1 - p.home_charge_fraction) * p.public_charge_price,
                        p.public_charge_price)
        energy_ev = km * self.eff[None, :] / 100.0 * elec
        energy_ice = km / self.eff[None, :] * p.petrol_price
        energy = np.where(self.is_ev[None, :], energy_ev, energy_ice)
        maint = km * np.where(self.is_ev, p.maint_ev, p.maint_ice)[None, :]
        insurance = p.insurance_rate * price[None, :]
        time_cost = np.where(self.is_ev[None, :] & ~home, p.no_home_penalty, 0.0)
        annual = energy + maint + insurance + time_cost

        # Eq. (5): resale value at the end of the holding period
        dep = np.where(self.is_ev, p.dep_ev, p.dep_ice)
        resale = price * (1 - dep) ** p.holding_years

        # Eq. (4): total cost of ownership
        tco = (cp + annual * annuity_factor(p.discount_rate, p.holding_years)
               - resale[None, :] / (1 + p.discount_rate) ** p.holding_years)

        # Eq. (2): willingness to pay = value of the car's quality/size class
        # (alpha_k = lambda * list price) + value of its range up to a cap
        wtp = (p.quality_value * self.base_price
               + p.beta_range * np.minimum(self.range_km, p.range_cap_km))[None, :]

        # Eq. (1) plus the calibrated EV-specific barrier
        return wtp - tco - p.ev_asc * self.is_ev[None, :]

    # --------------------------------------------------------------- one year
    def step(self, year: int) -> Dict[str, float]:
        p, rng = self.p, self.rng
        n = p.n_agents

        # 1. adopters judge their EV by its real energy use
        satisfied = self.owns_ev & (self.gap <= p.tolerance)
        self.positive[self.owns_ev] = satisfied[self.owns_ev]

        # 2. non-owners update from friends (synchronous); owners' first-hand
        #    opinions carry weight `owner_weight`
        w = np.where(self.owns_ev, p.owner_weight, 1.0)
        non = ~self.owns_ev
        if self.attitude is None:
            pos_share = (self.adj @ (w * self.positive)) / (self.adj @ w)
            want_pos = pos_share >= self.theta
            want_neg = (1.0 - pos_share) >= p.theta_neg
            # social influence; if both thresholds are met the attitude stays as it is
            turn_pos = non & ~self.positive & want_pos & ~want_neg
            turn_neg = non & self.positive & want_neg & ~want_pos
            self.positive[turn_pos] = True
            self.positive[turn_neg] = False
            flip = non & (rng.random(n) < p.attitude_noise)
            self.positive[flip] = ~self.positive[flip]
        else:
            # continuous variant: DeGroot-type averaging towards friends'
            # weighted mean attitude, plus noise; owners hold 1 (satisfied) or 0
            self.attitude[self.owns_ev] = satisfied[self.owns_ev].astype(float)
            mean_att = (self.adj @ (w * self.attitude)) / (self.adj @ w)
            new = (1 - p.opinion_mu) * self.attitude + p.opinion_mu * mean_att
            new += p.opinion_noise_sd * rng.standard_normal(n)
            self.attitude[non] = np.clip(new[non], 0.0, 1.0)
            self.positive = self.attitude >= 0.5

        # 3. replacement purchases
        self.age += 1.0
        in_market = np.flatnonzero(self.age >= self.lifetime)
        n_ev_bought, n_bought = 0, 0
        counts = np.zeros(len(VEHICLES))
        if in_market.size:
            price = self.prices(year) - np.where(self.is_ev, p.ev_subsidy, 0.0)
            budget = self.budget[in_market][:, None]
            allowed = ~(self.is_ev[None, :] & ~self.positive[in_market][:, None])
            affordable = (price[None, :] <= budget) & allowed
            # households that cannot afford any new car they would buy leave the
            # new-car market for this cycle and buy a used (petrol) car instead
            can_buy = affordable.any(axis=1)
            used = in_market[~can_buy]
            self.owns_ev[used] = False
            self.gap[used] = np.nan
            self.model_idx[used] = -1
            self.age[used] = 0.0
            self.lifetime[used] = self._draw_lifetime(used.size)
            buyers = in_market[can_buy]
            affordable = affordable[can_buy]
            budget = budget[can_buy]
        if in_market.size and buyers.size:
            v = self.net_utility(buyers, year)
            # households look at cars in their own price band (bounded rationality);
            # if the band holds nothing they may buy, they consider everything they can afford
            feasible = affordable & (price[None, :] >= p.band_low * budget)
            empty = ~feasible.any(axis=1)
            feasible[empty] = affordable[empty]
            z = np.where(feasible, v / p.logit_scale, -np.inf)
            z -= z.max(axis=1, keepdims=True)
            prob = np.exp(z)
            prob /= prob.sum(axis=1, keepdims=True)
            u = rng.random(buyers.size)[:, None]
            choice = (prob.cumsum(axis=1) < u).sum(axis=1)
            choice = np.minimum(choice, len(VEHICLES) - 1)
            assert feasible[np.arange(buyers.size), choice].all()
            bought_ev = self.is_ev[choice]
            n_ev_bought = int(bought_ev.sum())
            n_bought = int(buyers.size)

            self.owns_ev[buyers] = bought_ev
            self.model_idx[buyers] = choice
            counts = np.bincount(choice, minlength=len(VEHICLES)).astype(float)
            self.gap[buyers] = np.where(bought_ev, self._draw_gap(buyers.size), np.nan)
            if self.attitude is not None:
                self.attitude[buyers[bought_ev]] = 1.0
            self.age[buyers] = 0.0
            self.lifetime[buyers] = self._draw_lifetime(buyers.size)

        # 4. energy use of the households' cars this year (real-world figures)
        ev = self.owns_ev
        idx = np.where(self.model_idx >= 0, self.model_idx, 0)
        kwh_per_km = self.eff[idx] / 100.0 * np.nan_to_num(self.gap, nan=1.0) / p.charging_efficiency
        ev_kwh = float((self.km * kwh_per_km)[ev].sum())
        fe = np.where(self.model_idx >= 0, self.eff[idx], p.legacy_fuel_economy)
        petrol_l = float((self.km / fe)[~ev].sum())

        return dict(
            fleet_share=self.owns_ev.mean(),
            sales_share=n_ev_bought / n_bought if n_bought else np.nan,
            positive_share=self.positive.mean(),
            n_bought=n_bought, n_ev_bought=n_ev_bought,
            ev_kwh=ev_kwh, petrol_l=petrol_l, model_counts=counts,
        )

    def run(self) -> RunResult:
        years = np.arange(self.p.start_year, self.p.end_year + 1)
        out = [self.step(int(y)) for y in years]
        return RunResult(
            years=years,
            fleet_share=np.array([o["fleet_share"] for o in out]),
            sales_share=np.array([o["sales_share"] for o in out]),
            positive_share=np.array([o["positive_share"] for o in out]),
            n_bought=np.array([o["n_bought"] for o in out], dtype=float),
            n_ev_bought=np.array([o["n_ev_bought"] for o in out], dtype=float),
            ev_kwh=np.array([o["ev_kwh"] for o in out]),
            petrol_l=np.array([o["petrol_l"] for o in out]),
            model_counts=np.vstack([o["model_counts"] for o in out]),
        )


def run_scenario(params: Params, n_reps: Optional[int] = None, seed0: int = 12345) -> Dict[str, np.ndarray]:
    """Run `n_reps` replications; return arrays of shape (reps, years)."""
    reps = n_reps or params.n_reps
    res = [EVAdoptionModel(params, seed=seed0 + r).run() for r in range(reps)]
    return dict(
        years=res[0].years,
        fleet_share=np.vstack([r.fleet_share for r in res]),
        sales_share=np.vstack([r.sales_share for r in res]),
        positive_share=np.vstack([r.positive_share for r in res]),
        n_bought=np.vstack([r.n_bought for r in res]),
        n_ev_bought=np.vstack([r.n_ev_bought for r in res]),
        ev_kwh=np.vstack([r.ev_kwh for r in res]),
        petrol_l=np.vstack([r.petrol_l for r in res]),
        model_counts=np.stack([r.model_counts for r in res]),
    )

"""Model parameters for the Pakistan EV adoption agent-based model.

Every number used by the model is defined here once, together with its unit,
a short description and the source it comes from. `scripts/export_params.py`
turns this table into data/parameters.csv and the LaTeX parameter table used in
the paper, so the code, the data file and the paper cannot drift apart.

Monetary values are in Pakistani rupees (PKR) at late-2026 prices.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace, asdict
from typing import Dict, List, Tuple

# ---------------------------------------------------------------------------
# Vehicle models on sale in Pakistan (late 2026)
# name, powertrain, ex-factory price (PKR), rated range (km, NEDC/WLTP as
# quoted), rated consumption (kWh/100 km for EVs) or fuel economy (km/L for
# ICEVs), CSL levy rate already contained in the listed price, source key
# ---------------------------------------------------------------------------
VEHICLES: List[Dict] = [
    # Battery electric vehicles
    dict(name="Kaiyi e-Qute 04 (300 km)", ev=True,  price=4_490_000, range_km=300,
         eff=28.08 / 300 * 100, levy=0.00, src="Kaiyi2026"),
    dict(name="Kaiyi e-Qute 04 (400 km)", ev=True,  price=5_190_000, range_km=400,
         eff=39.8 / 400 * 100,  levy=0.00, src="Kaiyi2026"),
    dict(name="Jaecoo J5 BEV",            ev=True,  price=5_999_000, range_km=405,
         eff=49.5 / 405 * 100,  levy=0.00, src="Jaecoo2026"),
    dict(name="BYD Atto 2",               ev=True,  price=7_290_000, range_km=380,
         eff=45.12 / 380 * 100, levy=0.00, src="BYD2026"),
    dict(name="BYD Atto 3",               ev=True,  price=8_990_000, range_km=410,
         eff=49.92 / 410 * 100, levy=0.00, src="BYD2026"),
    # Internal combustion engine vehicles (prices include the 2025-26 CSL)
    dict(name="Suzuki Alto VXR",          ev=False, price=2_994_861, range_km=600,
         eff=19.0, levy=0.01, src="Suzuki2026"),
    dict(name="Suzuki Cultus VXR",        ev=False, price=4_089_490, range_km=600,
         eff=16.0, levy=0.01, src="Suzuki2026"),
    dict(name="Honda City 1.2 CVT",       ev=False, price=4_737_000, range_km=600,
         eff=14.0, levy=0.01, src="Honda2026"),
    dict(name="Toyota Corolla 1.6 MT",    ev=False, price=6_099_000, range_km=600,
         eff=13.0, levy=0.02, src="Toyota2026"),
    dict(name="Kia Sportage L 2.0 FWD",   ev=False, price=10_499_000, range_km=600,
         eff=11.0, levy=0.03, src="Kia2026"),
]


@dataclass(frozen=True)
class Params:
    # --- simulation set-up ---------------------------------------------------
    n_agents: int = 1000            # car-buying households in the network
    start_year: int = 2026
    end_year: int = 2040
    n_reps: int = 100               # Monte Carlo replications per scenario

    # --- social network (Watts-Strogatz small world) -------------------------
    k_neighbours: int = 6           # K: each agent linked to K/2 on each side
    rewire_p: float = 0.10          # rewiring probability

    # --- attitudes -------------------------------------------------------------
    init_positive: float = 0.60     # a: initial share with a positive attitude
    theta: float = 0.50             # share of positive friends needed to turn positive
    theta_neg: float = 0.50         # share of negative friends needed to turn negative
    owner_weight: float = 2.0       # weight of an EV owner's (first-hand) opinion relative to a non-owner's
    attitude_noise: float = 0.01    # yearly probability of a spontaneous attitude flip

    # --- real-world energy use of EVs -----------------------------------------
    gap_max: float = 1.35           # real/rated consumption ~ U(1, gap_max)
    tolerance: float = 1.20         # adopters stay positive if real/rated <= tolerance

    # --- initial market ---------------------------------------------------------
    init_ev_share: float = 0.01     # share of agents owning an EV in 2026

    # --- households -------------------------------------------------------------
    budget_median: float = 5.5e6    # PKR, log-normal median of purchase budget
    budget_sigma: float = 0.69      # log-normal shape; ABC posterior median (scripts/abc_analysis.py)
    km_median: float = 12_000       # km per year, log-normal median
    km_sigma: float = 0.35
    home_charging_share: float = 0.60  # share of households able to charge at home
    home_charge_fraction: float = 0.90 # share of charging done at home when possible
    lifetime_mean: float = 8.0      # years a household keeps a car before replacing it
    lifetime_sd: float = 2.0

    # --- utility (Eqs. 1-5) ------------------------------------------------------
    quality_value: float = 0.70     # share of a model's price valued as quality/size (alpha_k = lambda*price_k)
    beta_range: float = 2_000.0     # PKR per km of rated range (WTP for range), capped
    range_cap_km: float = 500.0     # range above which extra km add no value
    holding_years: int = 8          # planning horizon in the TCO
    discount_rate: float = 0.12     # rho
    dep_ice: float = 0.08           # annual depreciation, ICEV
    dep_ev: float = 0.12            # annual depreciation, EV
    insurance_rate: float = 0.02    # yearly insurance as share of price
    maint_ice: float = 3.0          # PKR/km maintenance, ICEV
    maint_ev: float = 1.0           # PKR/km maintenance, EV
    no_home_penalty: float = 60_000.0  # PKR/yr time cost for households without home charging
    ev_asc: float = 2.57e6          # calibrated EV-specific barrier (PKR); scripts/calibrate.py
    logit_scale: float = 0.5e6      # PKR; bounded rationality in model choice
    band_low: float = 0.60          # households consider cars priced between band_low*budget and budget

    # --- prices and policy levers ---------------------------------------------
    petrol_price: float = 305.0     # PKR/L
    home_elec_price: float = 50.0   # PKR/kWh incl. taxes
    public_charge_price: float = 120.0  # PKR/kWh, market price at public chargers
    ev_subsidy: float = 0.0         # PKR per EV purchased
    ice_levy: float = -1.0          # flat levy on ICEVs; -1 keeps the current 1-3% CSL
    ev_price_decline: float = 0.04  # yearly real decline in EV prices to 2035
    ev_price_decline_late: float = 0.01  # after 2035

    # --- energy accounting (does not affect choices) ----------------------------
    legacy_fuel_economy: float = 14.0   # km/L of petrol cars owned before 2026 or bought used
    charging_efficiency: float = 0.90   # grid-to-battery efficiency (charging losses)

    # --- opinion model (robustness check) ---------------------------------------
    opinion_model: str = "threshold"    # "threshold" (default) or "continuous"
    opinion_mu: float = 0.30            # continuous model: weight on friends' mean attitude per year
    opinion_sd0: float = 0.20           # continuous model: spread of initial attitudes
    opinion_noise_sd: float = 0.05      # continuous model: yearly attitude noise

    def with_(self, **kw) -> "Params":
        return replace(self, **kw)


# ---------------------------------------------------------------------------
# Documentation table: (field, symbol, description, unit, source key)
# ---------------------------------------------------------------------------
PARAM_DOCS: List[Tuple[str, str, str, str, str]] = [
    ("n_agents", "$N$", "Car-buying households (agents)", "--", "assumption"),
    ("k_neighbours", "$K$", "Network neighbours per agent (Watts--Strogatz)", "--", "Watts1998; Li2020"),
    ("rewire_p", "$p$", "Rewiring probability", "--", "Watts1998"),
    ("init_positive", "$a$", "Initial share of positive attitudes", "--", "LeeJ2021; Li2020"),
    ("theta", "$\\theta$", "Share of positive friends needed to turn positive", "--", "Li2020; Granovetter1978"),
    ("theta_neg", "$\\theta_{-}$", "Share of negative friends needed to turn negative", "--", "assumption"),
    ("owner_weight", "$w$", "Weight of an EV owner's opinion (first-hand experience)", "--", "assumption"),
    ("gap_max", "$\\gamma$", "Upper bound of real/rated EV consumption", "--", "ICCT2024; BloomAtto2"),
    ("tolerance", "$\\tau$", "Consumption gap tolerated by adopters", "--", "Li2020; assumption"),
    ("init_ev_share", "$e_0$", "Initial share of EV owners (2026)", "--", "BYDReuters2025; APP2025"),
    ("budget_median", "$\\tilde{B}$", "Median purchase budget", "PKR", "calibrated"),
    ("budget_sigma", "$\\sigma_B$", "Log-normal shape of budget", "--", "calibrated (ABC)"),
    ("km_median", "$\\tilde{D}$", "Median annual distance", "km", "assumption"),
    ("home_charging_share", "$h$", "Households able to charge at home", "--", "assumption"),
    ("lifetime_mean", "$\\bar{L}$", "Mean car holding period", "years", "assumption"),
    ("quality_value", "$\\lambda$", "Share of a model's price valued as quality ($\\alpha_k=\\lambda\\,\\mathit{price}_k$)", "--", "assumption"),
    ("beta_range", "$\\beta$", "Willingness to pay per km of range", "PKR/km", "Dimitropoulos2013 (scaled)"),
    ("range_cap_km", "$R_{\\max}$", "Range beyond which extra km add no value", "km", "assumption"),
    ("holding_years", "$Y$", "Planning horizon of the TCO", "years", "assumption"),
    ("discount_rate", "$\\rho$", "Discount rate", "--", "SBP2026"),
    ("dep_ice", "$d_{\\mathrm{ICE}}$", "Annual depreciation, ICEV", "--", "assumption"),
    ("dep_ev", "$d_{\\mathrm{EV}}$", "Annual depreciation, EV", "--", "assumption"),
    ("insurance_rate", "$\\iota$", "Insurance, share of price per year", "--", "assumption"),
    ("maint_ice", "$m_{\\mathrm{ICE}}$", "Maintenance, ICEV", "PKR/km", "assumption"),
    ("maint_ev", "$m_{\\mathrm{EV}}$", "Maintenance, EV", "PKR/km", "BYD2026; assumption"),
    ("no_home_penalty", "$\\kappa$", "Time cost without home charging", "PKR/yr", "assumption"),
    ("ev_asc", "$\\xi$", "EV-specific barrier (calibrated constant)", "PKR", "calibrated to APP2025"),
    ("band_low", "$\\omega$", "Lower bound of the price band considered (share of budget)", "--", "assumption"),
    ("logit_scale", "$\\mu$", "Logit scale (bounded rationality)", "PKR", "assumption"),
    ("petrol_price", "$p_{\\mathrm{fuel}}$", "Petrol price", "PKR/L", "OGRA2026"),
    ("home_elec_price", "$p_{\\mathrm{home}}$", "Home electricity price incl. taxes", "PKR/kWh", "NEPRA2025b"),
    ("public_charge_price", "$p_{\\mathrm{pub}}$", "Public charging price", "PKR/kWh", "PSA2026; NEPRA2025a"),
    ("ev_price_decline", "$g$", "Real EV price decline per year to 2035", "--", "IEA2025"),
]

SOURCE_NOTES = {
    "assumption": "Modelling assumption, varied in the sensitivity analysis.",
    "calibrated": "Chosen so that the 2026 EV share of new-car sales matches observed data.",
}


def as_dict(p: Params) -> Dict:
    return asdict(p)

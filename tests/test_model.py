"""Verification tests (boundary and consistency checks) for the ABM.

Run with:  python -m pytest -q
"""
import numpy as np

from evabm import Params, EVAdoptionModel, run_scenario


def test_no_positive_attitudes_means_no_adoption():
    # nobody positive and no EV owners -> no EV can ever be bought
    p = Params(init_positive=0.0, init_ev_share=0.0, attitude_noise=0.0)
    r = run_scenario(p, n_reps=5)
    assert np.nanmax(r["sales_share"]) == 0.0
    assert r["fleet_share"].max() == 0.0


def test_impossible_threshold_freezes_negative_attitudes():
    # theta > 1 means no negative agent can ever turn positive
    p = Params(init_positive=0.0, init_ev_share=0.0, theta=1.01, attitude_noise=0.0)
    m = EVAdoptionModel(p, seed=1)
    m.run()
    assert m.positive.sum() == 0


def test_large_subsidy_raises_adoption():
    base = run_scenario(Params(), n_reps=10)
    high = run_scenario(Params(ev_subsidy=3_000_000), n_reps=10)
    assert np.nanmean(high["sales_share"][:, 4]) > np.nanmean(base["sales_share"][:, 4])


def test_higher_petrol_price_raises_adoption():
    lo = run_scenario(Params(petrol_price=200.0), n_reps=10)
    hi = run_scenario(Params(petrol_price=450.0), n_reps=10)
    assert np.nanmean(hi["sales_share"]) > np.nanmean(lo["sales_share"])


def test_shares_are_valid_proportions():
    r = run_scenario(Params(), n_reps=5)
    for key in ("fleet_share", "sales_share", "positive_share"):
        a = r[key]
        assert np.nanmin(a) >= 0.0 and np.nanmax(a) <= 1.0


def test_unaffordable_households_never_get_an_ev():
    # households that cannot afford a car they would consider buy used and are
    # never assigned a new EV
    p = Params(ice_levy=0.5, init_positive=0.0, attitude_noise=0.0, init_ev_share=0.0)
    r = run_scenario(p, n_reps=5)
    assert np.nanmax(r["sales_share"]) == 0.0


def test_reproducible_with_seed():
    a = EVAdoptionModel(Params(), seed=42).run()
    b = EVAdoptionModel(Params(), seed=42).run()
    assert np.array_equal(a.fleet_share, b.fleet_share)


def test_energy_accounting_consistent():
    """No EVs -> no EV electricity; petrol use is positive and EV use non-negative."""
    from evabm import Params
    from evabm.model import EVAdoptionModel
    r = EVAdoptionModel(Params(init_positive=0.0, init_ev_share=0.0, attitude_noise=0.0), seed=3).run()
    assert (r.ev_kwh == 0).all()
    assert (r.petrol_l > 0).all()
    r2 = EVAdoptionModel(Params(), seed=3).run()
    assert (r2.ev_kwh >= 0).all() and r2.ev_kwh[-1] > 0
    assert np.allclose(r2.model_counts.sum(axis=1), r2.n_bought)


def test_continuous_opinion_model_runs():
    from evabm import Params
    from evabm.model import EVAdoptionModel
    r = EVAdoptionModel(Params(opinion_model="continuous", ev_asc=2.35e6), seed=5).run()
    assert ((r.positive_share >= 0) & (r.positive_share <= 1)).all()
    assert np.nanmax(r.sales_share) > 0

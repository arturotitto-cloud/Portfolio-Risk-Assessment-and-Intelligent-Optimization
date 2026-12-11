"""Offline checks of the functions defined in the actual standalone notebook."""
import ast
from pathlib import Path
import numpy as np
import pandas as pd
import nbformat
import pytest
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf

NB = Path(__file__).resolve().parents[1] / "Portfolio_Risk_Lab_MXN.ipynb"
N = nbformat.read(NB, as_version=4)
ENV = dict(np=np,pd=pd,minimize=minimize,LedoitWolf=LedoitWolf,WF_MIN_TEST=63,RF_MIN_COVERAGE=.95)
NAMES = {"position_values","concentration","align_rf","choose_rf","metrics","wf_backtest"}
for cell in N.cells:
    if cell.cell_type != "code" or cell.source.lstrip().startswith("%"):
        continue
    nodes = [x for x in ast.parse(cell.source).body if isinstance(x,ast.FunctionDef) and x.name in NAMES]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(NB),"exec"),ENV)

def test_notebook_structure():
    nbformat.validate(N)
    assert NAMES <= ENV.keys()
    assert not any(c.outputs for c in N.cells if c.cell_type=="code")

def test_positions_and_concentration():
    x=ENV['position_values']({'A':2,'B':1},{'A':10,'B':20},20)
    assert np.allclose(x.weight,.5)
    assert x.market_value_base.sum()==800
    assert ENV['concentration'](x.weight)['effective_positions']==2

def test_invalid_shares_and_prices():
    with pytest.raises(ValueError): ENV['position_values']({'A':1.2},{'A':10},20)
    with pytest.raises(ValueError): ENV['position_values']({'A':1},{'A':np.nan},20)

def test_monthly_rate_lag_and_no_future():
    sessions=pd.bdate_range('2025-02-01','2025-04-15')
    obs=pd.Series([9.,8.,7.],index=pd.to_datetime(['2024-12-01','2025-01-01','2025-02-01']))
    a=ENV['align_rf'](obs,sessions,sessions[1:],True)
    assert (a.available_date<=a.interval_start).all()
    assert a.loc['2025-02-10','annual_pct']==9
    assert a.loc['2025-03-10','annual_pct']==8

def test_reject_stale_rate():
    sessions=pd.bdate_range('2025-06-01','2025-06-30')
    obs=pd.Series([9.],index=pd.to_datetime(['2024-01-01']))
    source,a,attempts=ENV['choose_rf']([('old',obs,True)],sessions,sessions[1:])
    assert source=='unavailable' and a.rf_daily.isna().all()

def test_metrics_wealth_and_drawdown():
    d=pd.bdate_range('2025-01-01',periods=3)
    r=pd.Series([.1,-.2,.05],index=d); z=pd.Series(0.,index=d)
    m=ENV['metrics'](r,r,z)
    assert np.isclose(m.CAGR,(1+r).prod()**84-1)
    assert np.isclose(m.drawdown,-.2)

def test_walk_forward_chronology_and_future_perturbation():
    ix=pd.bdate_range('2024-01-01',periods=160)
    r=pd.DataFrame(np.random.default_rng(42).normal(.0003,.01,(160,7)),index=ix,columns=['A','B','C','D','E','F','SPY'])
    d,t,w=ENV['wf_backtest'](r,train=60,step=21,fee_bps=20,cap=.25)
    assert (t.train_end<t.execution_date).all() and (t.execution_date<t.first_test_date).all()
    assert np.allclose(w.groupby(['strategy','signal_date']).weight.sum(),1)
    assert (t.fee_fraction_pre>=0).all()
    r2=r.copy(); r2.iloc[100:]*=1.5
    _,_,w2=ENV['wf_backtest'](r2,train=60,step=21,fee_bps=20,cap=.25)
    pd.testing.assert_frame_equal(w[w.signal_date<ix[100]].reset_index(drop=True),w2[w2.signal_date<ix[100]].reset_index(drop=True))

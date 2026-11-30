import numpy_financial as npf
import streamlit as st
import numpy as np
import pandas as pd

st.set_page_config(page_title="Institutional Real Estate Analyzer", layout="wide")
st.title("🏢 Institutional Real Estate Analyzer")

with st.sidebar:
    st.header("Projektparameter")
    investment = st.number_input("Gesamtinvestition (€)", value=10000000)
    equity = st.number_input("Eigenkapital (€)", value=3000000)
    debt = st.number_input("Fremdkapital (€)", value=7000000)
    annual_noi = st.number_input("NOI p.a. (€)", value=650000)
    exit_value = st.number_input("Exit Value Jahr 10 (€)", value=15000000)
    interest = st.slider("Zins (%)", 0.0, 10.0, 4.0)/100

ltv = debt/investment if investment else 0
niy = annual_noi/investment if investment else 0
roe = (annual_noi-debt*interest)/equity if equity else 0

col1,col2,col3=st.columns(3)
col1.metric('LTV',f'{ltv:.1%}')
col2.metric('NIY',f'{niy:.1%}')
col3.metric('ROE',f'{roe:.1%}')

st.subheader('Monte-Carlo-Simulation')
iterations=st.slider('Anzahl Simulationen',1000,20000,5000,1000)

profits=[]
irrs=[]
for _ in range(iterations):
    cost_factor=np.random.normal(1.0,0.08)
    exit_factor=np.random.normal(1.0,0.10)
    rate_factor=np.random.normal(interest,0.01)

    costs=investment*cost_factor
    exit_sim=exit_value*exit_factor
    yearly=max(annual_noi-(debt*rate_factor),0)

    profit=exit_sim-costs+yearly*10
    profits.append(profit)

    cf=[-equity]+[yearly]*9+[yearly+exit_sim]
    try:
        irr=npf.irr(cf)
    except:
        irr=0
    irrs.append(irr)

avg_profit=float(np.mean(profits))
loss_prob=float(np.mean(np.array(profits)<0))
profit_p5=float(np.percentile(profits,5))

c1,c2,c3=st.columns(3)
c1.metric('Erwarteter Gewinn',f'{avg_profit:,.0f} €')
c2.metric('Verlustwahrscheinlichkeit',f'{loss_prob:.1%}')
c3.metric('Worst Case (5%)',f'{profit_p5:,.0f} €')

st.bar_chart(pd.DataFrame({'Gewinn':profits[:500]}))

if loss_prob<0.1:
    st.success('🟢 Robustes Investment')
elif loss_prob<0.25:
    st.warning('🟡 Mittleres Risiko')
else:
    st.error('🔴 Hohes Risiko')

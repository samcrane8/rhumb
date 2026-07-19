# AI in Flight Route Optimization — Prior Art & Positioning

*Landscape of AI/ML applied to flight routing, and what it means for Rhumb · Draft v1 · July 2026*

> **One-line takeaway:** the core routing problem is *solved optimization*, not AI — decades of RL/ML research remain research-stage because you can't certify or explain a black-box route. AI's real, deployed value sits in the **prediction/preference layers around** the optimizer. Rhumb should be a transparent, verifiable optimization core that *consumes* ML-derived cost layers, not an "AI routing" black box.

---

## 1. The shape of the field

Applying AI to flight-route/trajectory optimization is an active, sizable research area — large enough to have dedicated survey papers — but with a wide gap between publication volume and operational deployment. Two realities to hold at once:

- **Academic side:** lots of reinforcement learning and ML-assisted optimization, almost all experimental.
- **Deployed side:** a small number of real systems, and in every case the "AI" is *advisory* or sits in a *prediction* layer — the actual route search is still classical optimization.

---

## 2. Academic research (large, but research-stage)

Main threads:

- **Reinforcement learning** — DQN / Double-DQN / D3QN, PPO, and multi-agent A3C for dynamic re-routing, fuel-efficient planning, and airspace-hotspot / separation problems. Heavily studied for UAVs, stratospheric airships, and climate-aware network-level planning.
- **ML-assisted optimization** — learn a fast surrogate for an expensive term (fuel burn, weather cost) that feeds a *classical* optimizer, rather than replacing it.
- **Meteorological route optimization** — wind/weather-optimal trajectory research; much of it is optimal control, with ML layered onto the forecasting.

**Why it stays in the lab** (the surveys are blunt about this — same barriers that block open-source dispatch generally):
- **No formal verification** of deep RL policies for safety-critical use.
- **Sim-to-reality gap** — training environments never match the real NAS; distribution shift degrades learned policies.
- **Black-box / unexplainable** decisions — a dispatch release must be justifiable; a neural net's route isn't.
- Low sample efficiency, limited real-world testing due to cost/safety.

Net: high research volume, near-zero certified deployment.

---

## 3. Deployed systems (all "ML-assisted," not "AI routing")

### Airspace Intelligence — "Flyways" (Alaska Airlines, 2021)
The most-cited deployment; marketed as the first airline to use AI for dispatch. **What it actually does:** ML learns patterns between weather/traffic inputs and *dispatcher decisions*, then **advises** — a human dispatcher accepts or rejects each suggestion.
**Trial results:** ~**32%** of suggestions accepted; ~**2.7 minutes saved per flight**; thousands of tons of CO₂ avoided. Real but incremental, and explicitly human-in-the-loop.

### Google + American Airlines — contrail avoidance
ML **nowcasts** which airspace regions will form warming contrails; flights adjust altitude to avoid them. Test flights showed large contrail reductions (~50%+ in the 2023 trial; a 2026 report cites **62%**). Note this is AI applied to a **prediction** problem (where contrails form), *not* to route search.

### Incumbents (Jeppesen/Boeing, Lufthansa Systems, Sabre)
Fold ML into **forecasting layers** — ETA, demand, weather, fuel-burn estimation — while the **core planners remain classical optimization**, not learned policies.

---

## 4. Where AI genuinely adds value (the layers around the optimizer)

The prior art clusters here, and so should any Rhumb "AI" story:

- **Better inputs** — weather/wind nowcasting, turbulence & convection prediction, contrail forecasting (Google's contribution).
- **Learned preferences** — modeling what a dispatcher actually accepts/rejects (Flyways' entire thesis).
- **Uncertainty & real-time re-routing** — RL for adaptive decisions under evolving conditions (still largely research).
- **Performance surrogates** — faster-than-physics fuel-burn / trajectory estimators feeding the optimizer.

---

## 5. Positioning implication for Rhumb

**The core of Rhumb — wind-optimal routing over an airway graph — is a solved optimization problem, not an AI problem.** A*/Dijkstra and optimal control already return the true optimum given the inputs; a neural net can only approximate it, and can't be certified or explained. "AI-native flight planner" is therefore marketing overreach for the core, and this buyer base is rightly skeptical of black-box routing.

**Do this instead:**
- Lead with a **transparent, verifiable optimization core** — frame explainability as a *feature* vs. black boxes.
- Design the cost model to **consume optional ML-derived layers**: contrail-aware costs, learned wind/forecast corrections, dispatcher-preference weighting. AI as a *pluggable input*, not the decision-maker.
- If/when an "AI" narrative is needed, put it exactly where the deployed systems put it (prediction + preference), and cite that this mirrors Flyways and Google — not the un-deployable RL-routing literature.

**Competitive note:** Airspace Intelligence is the closest analog to watch — but it's a proprietary, human-in-the-loop advisory layer sold to large carriers, *not* an open optimization engine, and *not* aimed at the un-incumbented edge (drones/UTM/eVTOL). That's whitespace Rhumb's positioning still owns.

---

## 6. Sources

- [A Survey on Reinforcement Learning in Aviation Applications (arXiv 2211.02147)](https://arxiv.org/html/2211.02147v3)
- [Survey of route optimisation and planning based on meteorological conditions — The Aeronautical Journal](https://www.cambridge.org/core/journals/aeronautical-journal/article/survey-of-route-optimisation-and-planning-based-on-meteorological-conditions/B3E1C7746A6D423361CC639779F8BCD5)
- [Machine-Learning-Assisted Optimization of Aircraft Trajectories — AIAA JGCD](https://arc.aiaa.org/doi/10.2514/1.G007038)
- [Alaska Airlines × Airspace Intelligence partnership announcement](https://news.alaskaair.com/newsroom/alaska-airlines-and-airspace-intelligence-announce-first-of-its-kind-partnership-to-optimize-air-traffic-flow-with-artificial-intelligence-and-machine-learning/)
- [Alaska Airlines first to use AI to plan flight routes — Fortune](https://fortune.com/2021/07/27/alaska-airlines-ai-flight-dispatch-airspace-intelligence/)
- [AI: how it's delivering sharper route planning — Aerospace America](https://aerospaceamerica.aiaa.org/features/ai-how-its-delivering-sharper-route-planning/)
- [American Airlines & Google cut contrails 62% with AI](https://aerospaceglobalnews.com/news/american-airlines-google-contrails-ai/)
- [Google Research — contrail avoidance](https://blog.google/innovation-and-ai/models-and-research/google-research/contrail-avoidance-research/)

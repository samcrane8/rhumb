# Rhumb — Licensing Constraints

*Companion to [`ecosystem-stack.md`](./ecosystem-stack.md) and
[`tech-stack-analysis.md`](./tech-stack-analysis.md) · Draft v1 · July 2026*

> ⚠️ **Not legal advice.** This is an engineering summary to keep the codebase clean, written by
> reading each dependency's published licence. Before a commercial launch, a redistribution of
> third-party data, or any decision with real liability attached, have counsel review it.
> Licences and ownership change — the facts here were verified on **2026-07-18** (sources at the
> end).

---

## TL;DR — the direct answer

**Question: given what the code uses, do we have to adopt / change to any licence?**

**No. Rhumb can stay [Apache-2.0](../pyproject.toml).** Nothing currently used forces a relicence.
The only copyleft dependency in the code today is **OpenAP (LGPL-3.0)**, and the LGPL is
purpose-built to let a differently-licensed (even proprietary) program *use* the library without
inheriting its copyleft — **as long as OpenAP stays a separate, replaceable dependency and we
don't fork its source into our tree.** It already is: it's an optional `performance` extra
(`openap>=2.6.0`), dynamically imported by a thin adapter.

There are **obligations** (preserve notices) and **two hard rules** that keep it that way:

1. **Never make a GPL-only library (e.g. BlueSky, GPL-3.0) a runtime dependency of Rhumb.** That
   *would* force the whole engine to GPL. Reference it, shell out to it, learn from it — but do
   not `import` it into the distributed package.
2. **Never bundle non-commercial or restricted-licence *data* (OpenAIP CC BY-NC-SA; BADA).** Keep
   them as opt-in, user-supplied adapters, never shipped inside Rhumb.

Everything else Rhumb is likely to use (OR-Tools, PuLP, SciPy, networkx, cfgrib, xarray, MetPy,
OurAirports data) is permissive (Apache/MIT/BSD/CC0) and imposes only attribution/notice duties.

---

## 1. Rhumb's own licence: Apache-2.0

Set in [`pyproject.toml`](../pyproject.toml) (`license = { text = "Apache-2.0" }`). Chosen for
the open-core, community-magnet strategy (permissive → maximal adoption and commercial embedding).

**What Apache-2.0 obligates *downstream users of Rhumb* to do** (when they redistribute Rhumb or a
derivative):

- Keep the licence and copyright notices; include any `NOTICE` file contents.
- State significant changes they made to the files.
- It grants an **express patent licence** from contributors (a reason enterprises prefer Apache
  over MIT/BSD) with a patent-retaliation termination clause.

**What it does *not* require:** sharing their own source, using the same licence for their code,
or any copyleft. That's the whole point — it keeps Rhumb friendly to commercial adopters, which is
the pitch's monetization thesis.

**Action item (open gap):** as of 2026-07-18 there is **no `LICENSE` file in the repo root** —
`pyproject.toml` declares Apache-2.0 but the licence text isn't shipped. **Add a top-level
`LICENSE`** (full Apache-2.0 text) before any release, plus a `NOTICE` file once we ship
third-party notices. Without the `LICENSE` file the declared licence is effectively unenforceable
and the release is non-conformant.

---

## 2. The core legal question — does any dependency force a relicence?

### The one that matters: OpenAP (LGPL-3.0)

OpenAP is Rhumb's only copyleft dependency in the code, and it's **optional** (the `performance`
extra). The **LGPL** (*Lesser* GPL) differs from the GPL precisely here: a program may *use* an
LGPL library while remaining under its own (even proprietary) licence, if it satisfies LGPL-3.0
§4's conditions. For a pip-installed Python library those conditions are met by:

| LGPL-3.0 condition | How Rhumb satisfies it |
|---|---|
| The library must stay **separable / replaceable** by a modified version | OpenAP is a *separate pip package* imported at runtime; a user can `pip install` a modified `openap` and Rhumb picks it up. ✅ |
| Don't create a **derivative of the library** and relicense it | `rhumb/performance/openap_backend.py` *calls OpenAP's public API* — it's an independent work that **uses** the library, not a modified copy of it. ✅ |
| **Preserve notices**; if you convey the library, provide its source + a copy of the (L)GPL | Don't strip OpenAP's copyright/licence; if we ever redistribute OpenAP itself (e.g. a bundled wheel), ship its source offer. ✅ (obligation to uphold) |

**Conclusion:** Apache-2.0 core + LGPL OpenAP as an optional, dynamically-imported, un-forked
dependency is **compatible**. No relicence required. The obligations are *notice* and
*keep-it-separate*, not *relicense*.

> **Nuance to confirm with counsel:** LGPL was written around C dynamic linking; whether a Python
> `import` is "dynamic linking" or "a combined work" is a settled-in-practice-but-not-in-court
> question. The conservative posture we already follow — OpenAP as a **separate, swappable,
> unmodified pip dependency**, never vendored into the source tree — satisfies the strict reading
> either way. **Keep it that way:** do not copy OpenAP source files into `rhumb/`.

### The trap to never spring: GPL-3.0 (BlueSky, and anything GPL-only)

The **GPL** is *strong* copyleft. If Rhumb's distributed package **links/imports** a GPL-only
library, the **combined work must be released under the GPL** — which would force the entire
engine off Apache-2.0. [BlueSky](https://github.com/TUDelft-CNS-ATM/bluesky) (GPL-3.0) is the
in-scope example from our [ecosystem map](./ecosystem-stack.md).

- **Rule:** BlueSky (and any GPL-only lib) may be **referenced, studied, or invoked as a separate
  process**, but **never made a runtime dependency** of the Rhumb package.
- Note the one-way street: Apache-2.0 code *can* be incorporated *into* a GPLv3 project (Apache→
  GPLv3 is compatible), but you **cannot** pull GPL code into Apache-2.0 and stay Apache. Direction
  matters.

---

## 3. Dependency & data-source licence inventory

**Legend — copyleft class:** *Permissive* (attribution only) · *Weak copyleft* (file/library-level;
safe to use unmodified) · *Strong copyleft* (viral; avoid as a dependency) · *Data licence* (governs
data redistribution, not code).

### 3a. Code — actually in the project today

| Package | Licence | Class | In Rhumb as | Obligation / constraint |
|---|---|---|---|---|
| **OpenAP** `openap>=2.6.0` | **LGPL-3.0** | Weak copyleft | `performance` **extra** (optional) | Keep separate & unmodified; preserve notices. **Do not vendor/fork.** ✅ compatible |
| **pytest** | MIT | Permissive | `dev` group | Dev-only — **not distributed** with the wheel → no obligation on shipped artifact |
| **pytest-cov** | MIT | Permissive | `dev` group | Dev-only — same as above |
| **Rhumb core** | Apache-2.0 | (outbound) | the package | Ship `LICENSE`/`NOTICE`; grants patent licence to users |

### 3b. Code — prospective (per the [roadmap](./ROADMAP.md); confirm licence at adoption)

| Package | Licence | Class | Likely capability | Note |
|---|---|---|---|---|
| OR-Tools | Apache-2.0 | Permissive | `route-optimizer` | Clean |
| PuLP | MIT | Permissive | `route-optimizer` | Clean (MILP modelling layer) |
| CBC (COIN-OR) | **EPL-2.0** | Weak copyleft | `route-optimizer` (solver behind PuLP) | Fine as a **separate solver binary**; copyleft only triggers if we modify CBC's *own* source |
| SciPy | BSD-3-Clause | Permissive | optimizer / numerics | Clean |
| NetworkX | BSD-3-Clause | Permissive | `route-network` graph | Clean |
| cfgrib | Apache-2.0 | Permissive | `wind-model` | Clean (wraps ecCodes) |
| ecCodes | Apache-2.0 | Permissive | `wind-model` (via cfgrib) | Clean (ECMWF C lib) |
| xarray | Apache-2.0 | Permissive | `wind-model` | Clean |
| MetPy | BSD-3-Clause | Permissive | `wind-model`, `weather-hazards` | Clean |
| pygrib | MIT / (Apache-2.0 or BSD-2) | Permissive | `wind-model` (alt to cfgrib) | Clean |
| FastAPI + Pydantic | MIT | Permissive | `api-service` | Clean |
| Typer / Click | MIT / BSD-3 | Permissive | `cli` | Clean |

> None of the prospective code deps are strong-copyleft. The optimizer stack is the one to watch —
> some MILP/solver libraries in the wild are GPL (e.g. certain interfaces or solvers); **check each
> solver's licence before adding it**, and prefer Apache/MIT/BSD/EPL options (OR-Tools, PuLP+CBC,
> SciPy).

### 3c. Data sources — the constraint that bites hardest

Data licences don't relicense our *code*, but they govern what we may **bundle or redistribute** —
and this is where the open-core plan is most exposed.

| Source | Licence | Bundle in Rhumb? | Handling |
|---|---|---|---|
| **OurAirports** | **CC0 / public domain** | ✅ Yes | Cleanest open navdata brick; safe as the **bundled default** |
| Public **AIPs** | varies (mostly govt/public) | ⚠️ Case-by-case | Confirm per-state terms; generally usable |
| **OpenAIP** | **CC BY-NC-SA** | ❌ **No** | **Non-commercial + share-alike** → cannot ship in a commercial product. **Opt-in, user-supplied adapter only** (or a separate commercial licence from OpenAIP) |
| **BADA** (EUROCONTROL) | Restricted licence (datasets); `pyBADA` code open | ❌ **No** | User brings **their own EUROCONTROL licence**; adapter only, never redistribute the data |
| **GFS / ECMWF open** winds | Open data (GFS US-Govt PD; ECMWF open terms) | ⚠️ Fetch, don't repackage | Prefer runtime fetch; check ECMWF open-data attribution terms |

**This is the load-bearing constraint on the whole strategy:** the pluggable
[`route-network`](./ROADMAP.md) / [`performance-model`](./ROADMAP.md) interfaces exist *precisely*
so that non-commercial (OpenAIP) and restricted (BADA) sources stay **outside** the Apache core as
opt-in adapters, while a **CC0/public-domain default** (OurAirports/AIPs) is what actually ships.
See [`ecosystem-stack.md`](./ecosystem-stack.md#the-open-core-seam-drawn-on-the-stack).

---

## 4. Guardrails — the rules that keep the licence clean

1. **Apache-2.0 stays the outbound licence.** Add `LICENSE` + `NOTICE`; preserve third-party
   notices in the shipped artifact.
2. **Copyleft firewall.** Copyleft dependencies (OpenAP LGPL) live behind the extras boundary as
   **separate, unmodified pip packages**. Never copy their source into `rhumb/`.
3. **No GPL in the dependency graph.** GPL-only libraries (BlueSky, etc.) are reference-only —
   never an `import` in the distributed package. Vet every new dep's licence before `uv add`.
4. **NC/restricted data is adapter-only.** OpenAIP (NC) and BADA (restricted) are never bundled;
   ship a CC0/public-domain default and load the others as user-supplied.
5. **Attribution hygiene.** Every permissive dep (Apache/MIT/BSD) requires keeping its notice —
   aggregate them (e.g. a `THIRD_PARTY_NOTICES` file) at release.
6. **Vet at adoption.** For each prospective dep, confirm the *current* licence at `uv add` time
   (licences change across versions) and record it here.

**A simple test before adding any dependency:**
> Is it GPL/AGPL (strong copyleft)? → **Don't import it into Rhumb.**
> Is it LGPL/EPL/MPL (weak copyleft)? → **OK if used unmodified as a separate package.**
> Is it Apache/MIT/BSD/CC0? → **OK; preserve its notice.**
> Is it *data* that's NC or restricted? → **Adapter-only; never bundle.**

---

## 5. Open questions to settle

- **`LICENSE` file is missing** (confirmed absent 2026-07-18) — add the Apache-2.0 text to the
  repo root before any release; add `NOTICE` when third-party notices need shipping. **This is the
  one concrete action to take now.**
- **CBC/EPL-2.0**: confirm we consume CBC as an unmodified separate binary (fine) and never patch
  its source (would trigger EPL file-level copyleft). (→ `route-optimizer` design)
- **ECMWF open-data attribution**: exact attribution/terms for redistributing derived wind
  products. (→ `wind-model` design)
- **Contributor licensing**: do we need a CLA or DCO for outside contributions to keep the Apache
  grant clean? Decide before opening the repo to contributors.
- **The LGPL "combined work" question** for Python imports — get a one-time counsel read to bless
  the "separate optional extra" posture we're relying on.

---

## Sources & verification

Verified against each project's published licence on **2026-07-18**.

- Rhumb licence: [`pyproject.toml`](../pyproject.toml) (`Apache-2.0`) · [Apache License 2.0 text](https://www.apache.org/licenses/LICENSE-2.0)
- OpenAP — LGPL-3.0: [github.com/TUDelft-CNS-ATM/openap](https://github.com/TUDelft-CNS-ATM/openap)
- LGPL vs GPL mechanics: [GNU LGPL-3.0](https://www.gnu.org/licenses/lgpl-3.0.html) · [GPL FAQ — LGPL & proprietary use](https://www.gnu.org/licenses/gpl-faq.html)
- BlueSky — GPL-3.0: [github.com/TUDelft-CNS-ATM/bluesky](https://github.com/TUDelft-CNS-ATM/bluesky/blob/master/LICENSE)
- OR-Tools — Apache-2.0: [github.com/google/or-tools](https://github.com/google/or-tools/blob/stable/LICENSE) · PuLP — MIT: [github.com/coin-or/pulp](https://github.com/coin-or/pulp/blob/master/LICENSE) · CBC — EPL-2.0: [github.com/coin-or/Cbc](https://github.com/coin-or/cbc)
- cfgrib / ecCodes / xarray — Apache-2.0: [cfgrib](https://github.com/ecmwf/cfgrib) · [eccodes](https://confluence.ecmwf.int/display/ECC/License) · [xarray](https://github.com/pydata/xarray/blob/main/LICENSE) · MetPy — BSD-3: [PyPI](https://pypi.org/project/MetPy/) · pygrib — MIT/Apache/BSD: [PyPI](https://pypi.org/project/pygrib/)
- OurAirports — CC0/public domain: [ourairports.com/data](https://ourairports.com/data/) · OpenAIP — CC BY-NC-SA: [openaip.net/legal](https://www.openaip.net/legal)
- BADA — restricted EUROCONTROL licence; `pyBADA` open: [eurocontrol.int/model/bada](https://www.eurocontrol.int/model/bada)
- pytest — MIT: [docs.pytest.org](https://docs.pytest.org/) · pytest-cov — MIT: [PyPI](https://pypi.org/project/pytest-cov/)

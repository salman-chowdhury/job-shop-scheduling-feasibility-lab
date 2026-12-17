# Which orders will be late?

[Try the interactive print shop](https://salman-chowdhury.github.io/portfolio/workshop/) · [Browser engine](planner.js) · [Python reference](../src/job_shop_lab/scheduler.py) · [Comparison test](../tests/test_browser_parity.py)

The printer has failed before a shift. The operator needs to decide which job to run first and which pickups to check. Everything runs locally on five fictional job cards. There is no account, customer data, connection to a machine or production deployment.

## A one-minute review

1. At 60 minutes compare booking order with earliest pickup. Both plans start printing at 09:00. The menu order moves from 10:50 to 09:45, before its 10:30 pickup.
2. Set the delay to 90 minutes. Banners now miss pickup by five minutes. Switching to the shortest step first also puts the menus at risk.
3. Open the input table or download both plans. Each of the 30 CSV rows shows one operation, its start and finish, plus the job’s final ready time and lateness. Aggregate lateness **once per job and plan**. Three rows share the job total.

| Printer delay | Booking order on time | Earliest pickup on time | Earliest pickup total late minutes |
| ---: | ---: | ---: | ---: |
| 0 min | 5/5 | 5/5 | 0 |
| 30 min | 4/5 | 5/5 | 0 |
| 60 min | 2/5 | 5/5 | 0 |
| 90 min | 1/5 | 4/5 | 5 |

These are computed schedule outcomes for a designed example. Real-world performance was never measured.

## Individual project and design

I built the original independent Python lab to explore scheduling rules. This AI-assisted extension translates that work into a narrower decision a shift supervisor can inspect. I kept the Python lab as a reference and cross-checked the separate JavaScript implementation. The example uses new fictional orders. No course code, team work or employer records are included.

- **Input.** All orders are available at 08:00. A through E encode booking order. A printer, trimmer and packing bench each handle one operation at a time. No step is interrupted. Durations are whole minutes. Only the printer can start late.
- **Decision.** Consider the next step of each unfinished job. Its earliest start is the later of job readiness and station availability. Compare earliest starts before applying the selected rule. Ties resolve deterministically. The maximum candidate set is five jobs.
- **Output.** [The interface](board.js) draws an SVG timeline and builds a text table and CSV from the same computed schedules. Each job counts once when its last step ends by pickup. No network or storage is needed after load. If JavaScript is disabled, the initial table remains readable.
- **Boundary.** No routing to substitute machines, staffing, preparation time, stock or transit. These are heuristics with no global optimum guarantee. The Python lab’s general six-job fixture has different inputs and time units.

## Reproduce from the repository root

Use Python 3.11+ and Node 20+. The web demo has no npm dependencies.

```sh
python -m http.server 8000 --directory showcase --bind 127.0.0.1
```

Open [the local demo](http://127.0.0.1:8000/). In another shell run

```sh
node --test showcase/planner.test.js
python -m pip install -e ".[dev]"
python -m pytest -q
```

The parity test calls Node once and builds an equivalent validated Python scenario for every integer outage from zero through 90 minutes, under four rules. It compares 364 schedules, 5,460 operation intervals, completion times, summed late minutes and on-time fractions. It skips explicitly if Node is unavailable. Agreement with a reference implementation cannot validate the physical assumptions. The independent JS tests also check process order, exclusivity, downtime, boundary times, bad inputs and CSV shape.

The four static files published under the portfolio’s `workshop/` path mirror this directory’s HTML, CSS, controller and solver. Update them together. See the [MIT licence](../LICENSE).

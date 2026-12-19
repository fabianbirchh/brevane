"""Runs app/revenue.py on the real exports, as of the app's day.

    python3 analysis/revenue_check.py
"""
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import revenue, rules

today = date(2026, 12, 1)

w = revenue.billing_watch(today)
print(f"1. Not billed yet, still in time: {len(w)} visits, €{sum(x['amount_ht'] for x in w):,.0f}; "
      f"older than a week (not the normal delay): {sum(x['late'] for x in w)}, €{sum(x['amount_ht'] for x in w if x['late']):,.0f}; "
      f"lost within 7 days: {sum(x['days_left'] <= 7 for x in w)}, €{sum(x['amount_ht'] for x in w if x['days_left'] <= 7):,.0f}")
print("   by site:", {s: round(sum(x["amount_ht"] for x in w if x["site"] == s)) for s in ("PARIS", "LYON")})

g = revenue.guarantee_test()
print(f"3. Guarantee, picked on Dec 2024-Nov 2025, priced on Dec 2025-Nov 2026: {g['customers']} customers {g['tiers']}")
print(f"   would have been owed a credit: {g['owed_credit']} ({g['owed_credit'] / g['customers']:.0%}), €{g['credit']:,} "
      f"against €{g['fees']:,} of fees")
print(f"   Brévane's revenue in year 2 if all signed: per visit €{g['revenue_per_visit']:,}, contract €{g['revenue_contract']:,}, "
      f"contract with guarantee €{g['revenue_guarantee']:,}: the guarantee loses money, so it is not offered")

visit = next(v for v in revenue._visits() if v["client"] == rules.contract_prospects()[0]["client"] and v["type"] == "depannage")
print("2. Invoice footer, example:\n   " + revenue.invoice_footer(visit)["text"].replace("\n", "\n   "))

f = revenue.fgas_due(today)
print(f"4. Leak checks late, at customers visited in the last year: {len(f)} machines, {len({x['client'] for x in f})} customers, "
      f"€{sum(x['price_ht'] for x in f):,} if all accepted; never checked: {sum(x['last_check'] is None for x in f)}")

t = revenue.profile_test()
print("5. Profiles on 1 June 2026, invoices due June-August, still unpaid on 30 November:")
for k, v in sorted(t.items(), key=lambda kv: -kv[1]["unpaid_rate"]):
    print(f"     {k:15} {v['invoices']:>6,} invoices  {v['unpaid_rate']:>6.1%} unpaid  €{v['unpaid_ttc']:,}")

print("6. Monday:")
for m in revenue.monday(today):
    print(f"     {m['figure']}: {m['value']} ({m['detail']}) -> {m['action']}")

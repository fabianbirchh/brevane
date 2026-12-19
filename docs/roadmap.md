# Sitôt · From the Lyon pilot to the 2029 target

**Start in Lyon.** The branch accounts for €154,297 of the €203,001 in annual work we found missing from invoices. Test whether getting the technician’s report to the office immediately turns more completed work into paid invoices.

[Download the brief and calculator](roadmap-calculator.zip?raw=true) · [Pilot proposal](proposal/sitot-proposal.pdf) · [Board brief](../data/context-en/documents/cr_codir_2026-11-19.md)

## What we can show today

- **Predict the missing part.** On 1,898 [held-out breakdowns](evidence.md#parts), our [top three suggestions](model.md) included the right part family 95.1% of the time and the exact reference 71.4% of the time (1,356 cases). In 694 cases (36.6%), the local warehouse also had it in the November stock snapshot. A prediction alone cannot establish a first-visit fix.
- **Sell the time saved.** In Paris, 378 linked return visits involved 304.6 hours of travel over 23 weeks. Avoiding every trip would release up to **689 hours a year**. Sell 450 hours at €92, allow 225 hours for new journeys and keep 14 hours spare. That gives **€41,400 in extra labour sales**. The repair itself still takes time.
- **Put office time to work.** Use customer self-service and dictated reports to free staff for overdue invoices, renewals and leak checks on existing routes. Measure collections separately. Count each saved trip once across the predictor, van kit and [route planner](dispatch-demo.md).

## What to do next

| When | Action and decision |
|---|---|
| 11 Jan–10 Apr 2027 | Run the proposed 90-day Lyon pilot. Review flagged, invoiced and paid amounts on days 30, 60 and 90. The €4,900 fee applies only if flagged work invoiced reaches €4,900. |
| Before 30 Jun 2027 | Give the court a recovery plan with first-half cash evidence. Seek approval for Paris. Compare three vans (€8,115) with similar vans on the old kit. Measure first-time fixes, travel and hours actually sold. The full €168,276 purchase needs approval. |
| 2027–28 | Reserve predicted parts before dispatch, replenish by site and test preventive maintenance offers. Expand only where measured contribution covers the cost. |
| 2028–29 | Build a quoting assistant. Test human-approved quotes within 48 hours against the usual process. Track orders delivered, margin and capacity under the hiring freeze. |

## What it would take to reach €1M a year

The board wants **€1M better annual net results**. The deadline in June 2027 is for the plan. **2029 is our proposed stretch date.** These figures are annual assumptions at full adoption, based on the synthetic case data.

| Best-case calculation | Annual contribution |
|---|---:|
| Prevent all [billing omissions](figures.md#billing), correct excess charges and pay for 62 licences (€203,001 − €47,697 − €29,016) | €126,288 |
| Sell recovered hours after 20% variable costs and lower minimum labour charges (€41,400 − €8,280 − €17,576) | €15,544 |
| **Current product potential** | **€141,832** |
| Future quoting assistant, assuming €2,181,742 of additional delivered sales at 40% contribution | €872,697 |
| Assumed reserve for other costs | −€10,000 |
| **Illustrative annual improvement** | **€1,004,529** |

**Only €4,529 of headroom.** Any further costs above that, including tax, finance or rollout costs outside the reserve, put the net target out of reach. The current product alone falls short. The commercial case needs separate delivery capacity and a validated margin.

<details>
<summary>How to check the assumptions</summary>

- The [proposal](proposal/sitot-proposal.pdf) estimates up to 1,475 returns involving roughly 2,300 hours across both sites. Those hours include repair work. We value only recorded travel in Paris, where the data links visits to their origins. Lyon lacks travel times.
- For the first 23 weeks from 1 June 2026, link completed Paris returns to correctly predicted, locally stocked parts via `intervention_origine`. Annualise 304.63 travel hours by 52/23. Reprice billed, non-contract pairs with positive durations as one job using [the tariff rules](../analysis/brevane.py). Losing the second minimum reduces annualised labour charges by €17,576.
- For 3,050 [equipment and installation quotes](../data/commerce/devis.csv) over 24 months, compare accepted euros divided by quoted euros for quotes sent within two days versus later. Exclude unsent and pending quotes. Apply each category’s early rate to later quotes, subtract actual accepted value and divide by two. Annual differences are €1,255,485 in replacements, €315,021 in extensions and €611,236 in installations.
- Faster quotes may be easier orders. Capturing the entire historical gap, delivering every extra order and retaining 40% are unproven assumptions. At 35%, the same model yields about €895,442. The calculator lets you vary these inputs.

</details>

# Controlled mutation experiment

Baseline: corrected code, both suites passing. One mutant is applied at a time to a temporary copy; the source files are never changed.
Rerun with `python mutation/run_mutation.py rerun`. Full output: `evidence/mutation_final.log` and `.json`.

| ID | File:line | Original | Mutant | Starter | Expanded | Classification (expanded) | Killing tests |
|---|---|---|---|---|---|---|---|
| M01 | bookstore/pricing.py:4 | `premium and subtotal >= 10000` | `premium and subtotal > 10000` | survived | killed | killed | test_discount_decision_table[10000-True-True-15]<br>test_discount_decision_table[10000-True-False-15]<br>test_premium_discount_boundaries[10000-15]<br>test_order_total[10000-True-False-False-9000] |
| M02 | bookstore/pricing.py:16 | `subtotal >= 15000` | `subtotal > 15000` | survived | killed | killed | test_shipping_decision_table[15000-True-True-0]<br>test_shipping_decision_table[15000-True-False-0]<br>test_shipping_decision_table[15000-False-True-0]<br>test_shipping_decision_table[15000-False-False-0]<br>test_free_shipping_boundaries[15000-0]<br>test_order_total[15000-False-True-True-14250]<br>test_order_total[15000-True-True-False-12750] |
| M03 | bookstore/pricing.py:19 | `return 500` | `return 501` | survived | killed | killed | test_place_stores_order_with_total<br>test_place_forwards_flags[flags0-2300]<br>test_shipping_decision_table[14999-True-True-500]<br>test_shipping_decision_table[14999-True-False-500]<br>test_order_total[1009-True-False-False-1409]<br>test_order_total[10000-True-False-False-9000] |
| M04 | bookstore/pricing.py:9 | `return 5` | `return 6` | survived | killed | killed | test_place_forwards_flags[flags1-2900]<br>test_discount_decision_table[10000-False-True-5]<br>test_discount_decision_table[9999-False-True-5]<br>test_order_total[999-False-True-False-1950]<br>test_order_total[10000-False-True-True-11000]<br>test_order_total[15000-False-True-True-14250] |
| M05 | bookstore/pricing.py:27 | `return subtotal - discount +` | `return subtotal + discount +` | survived | killed | killed | test_place_stores_order_with_total<br>test_place_forwards_flags[flags0-2300]<br>test_place_forwards_flags[flags1-2900]<br>test_order_total[999-False-True-False-1950]<br>test_order_total[1009-True-False-False-1409]<br>test_order_total[10000-True-False-False-9000]<br>test_order_total[10000-False-True-True-11000]<br>test_order_total[15000-False-True-True-14250]<br>test_order_total[15000-True-True-False-12750] |
| M06 | bookstore/pricing.py:26 | `// 100` | `/ 100` | survived | killed | killed | test_order_total[0-False-False-False-1000]<br>test_order_total[999-False-True-False-1950]<br>test_order_total[1009-True-False-False-1409]<br>test_order_total[10000-True-False-False-9000]<br>test_order_total[10000-False-True-True-11000]<br>test_order_total[15000-False-True-True-14250]<br>test_order_total[15000-True-True-False-12750] |
| M07 | bookstore/pricing.py:4 | `premium and subtotal >= 10000` | `premium and subtotal > 9999` | survived | survived | equivalent | none |
| M08 | bookstore/orders.py:14 | `quantity > self.stock[sku]` | `quantity >= self.stock[sku]` | survived | killed | killed | test_valid_quantity_is_accepted[5]<br>test_no_order_possible_with_zero_stock |
| M09 | bookstore/orders.py:12 | `unit_price <= 0` | `unit_price < 0` | survived | killed | killed | test_invalid_order_changes_nothing[A-1-0] |
| M10 | bookstore/orders.py:12 | `quantity <= 0 or unit_price <= 0` | `quantity <= 0 and unit_price <= 0` | survived | killed | killed | test_invalid_order_changes_nothing[A-0-100]<br>test_invalid_order_changes_nothing[A-1-0] |
| M11 | bookstore/orders.py:32 | `self.stock[order['sku']] += order` | `self.stock[order['sku']] -= order` | survived | killed | killed | test_cancel_placed_order_restores_stock |
| M12 | bookstore/orders.py:9 | `coupon=False, express=False` | `coupon=True, express=False` | survived | killed | killed | test_place_forwards_flags[flags2-3500] |
| M13 | bookstore/orders.py:9 | `express=False):` | `express=True):` | survived | killed | killed | test_unit_price_of_one_is_accepted<br>test_place_forwards_flags[flags1-2900] |
| M14 | bookstore/orders.py:8 | `premium=False,` | `premium=True,` | survived | killed | killed | test_unit_price_of_one_is_accepted<br>test_place_forwards_flags[flags1-2900]<br>test_place_forwards_flags[flags2-3500] |

## Scores

Score = killed / (killed + non-equivalent survived) x 100

| Suite | Killed | Non-equivalent survived | Equivalent | Invalid | Timeout | Score |
|---|---|---|---|---|---|---|
| Starter | 0 | 13 | 1 | 0 | 0 | 0% |
| Expanded | 13 | 0 | 1 | 0 | 0 | 100% |

**M07 is equivalent:** subtotals are integers, so `subtotal >= 10000` and `subtotal > 9999` accept exactly the same values.

**Surviving mutants:** the 13 non-equivalent starter survivors are killed by the expanded suite. The added tests were designed from the requirements before the mutants were run, and no non-equivalent mutant survived them, so no extra mutation-driven test was added.

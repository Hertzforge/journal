"""Repeats the arithmetic this survey does itself, and writes ../data/arithmetic_checks.csv.

Each row is one number printed in the article: where it stands, what it is, the calculation, the
value found here and the value as printed. The inputs are the figures the article prints beside the
number. The script stops with an error if a value found here does not round to the printed one.
It needs only Python 3.8 or later, with no other package.
"""

import csv
import math
import pathlib
import random

OUT = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'arithmetic_checks.csv'
ROWS = []


def check(section, what, how, value, printed, unit, digits):
    """One row. `digits` is the number of decimal places the article prints."""
    assert round(value, digits) == printed, f'Section {section}, {what}: {value} against {printed}'
    ROWS.append([section, what, how, f'{value:.6g}', f'{printed:.{max(digits, 0)}f}', unit])


# Section 3: field records
beyond = math.erfc(4 / math.sqrt(2))
check('3.2', 'share of Gaussian values beyond four standard deviations', '100 erfc(4/sqrt(2))',
      100 * beyond, 0.00633, 'percent', 5)
check('3.2', 'values beyond four standard deviations in 1,000,000', '1,000,000 erfc(4/sqrt(2))',
      1e6 * beyond, 63, 'values', 0)
check('3.4', 'random error, 32 separate blocks', '100/sqrt(32)', 100 / math.sqrt(32), 18, 'percent', 0)
check('3.4', 'random error, 32 blocks at 50 percent overlap counted as 16', '100/sqrt(16)',
      100 / math.sqrt(16), 25, 'percent', 0)
check('3.4', 'complete blocks of 1,024 samples, 0.1 percent lost', '100 x 0.999^1024',
      100 * 0.999 ** 1024, 36, 'percent', 0)
check('3.4', 'complete blocks of 4,096 samples, 0.1 percent lost', '100 x 0.999^4096',
      100 * 0.999 ** 4096, 1.7, 'percent', 1)
check('3.7', 'phase error at 2,000 Hz from one sample at 10,000 samples/s', '360 x 2,000 x 0.0001',
      360 * 2000 * 0.0001, 72, 'degrees', 0)

# Section 4: tolerance limits, with the factors printed in NASA-HDBK-7005, Table 6.1
for samples, limit, factor, printed in ((3, 'P95/50', 1.94, 5.8), (3, 'P99/90', 7.34, 22.0),
                                        (10, 'P95/50', 1.70, 5.1), (10, 'P99/90', 3.53, 10.6)):
    check('4.4', f'{limit} above the mean, {samples} samples, standard deviation 3 dB',
          f'{factor} x 3', factor * 3, printed, 'dB', 1)
check('4.6', 'confidence that the largest of 14 samples covers 95 percent', '100 (1 - 0.95^14)',
      100 * (1 - 0.95 ** 14), 51, 'percent', 0)
check('4.6', 'confidence that the largest of 230 samples covers 99 percent', '100 (1 - 0.99^230)',
      100 * (1 - 0.99 ** 230), 90, 'percent', 0)
check('4.6', 'fewest samples for an envelope to be a P95/50 limit', 'least n with 1 - 0.95^n >= 0.50',
      next(n for n in range(1, 999) if 1 - 0.95 ** n >= 0.50), 14, 'samples', 0)
check('4.6', 'fewest samples for an envelope to be a P99/90 limit', 'least n with 1 - 0.99^n >= 0.90',
      next(n for n in range(1, 999) if 1 - 0.99 ** n >= 0.90), 230, 'samples', 0)

# Section 6: tolerance against margin
check('6.5', 'bottom of a qualification band, 3 dB margin and 3 dB tolerance', '3 - 3', 3 - 3, 0, 'dB', 0)
check('6.5', 'bottom of the tighter qualification band', '3 - 1.5', 3 - 1.5, 1.5, 'dB', 1)

# Section 7: the inverse power law and a factor on damage
check('7.4', 'time factor for a doubled density, m = 7.5', '2^(7.5/2)', 2 ** 3.75, 13, 'times', 0)
check('7.4', 'time factor for a doubled density, m = 5', '2^(5/2)', 2 ** 2.5, 5.7, 'times', 1)
check('7.6', 'rise in rms from a factor of 2 on damage, b = 8', '100 (2^(1/8) - 1)',
      100 * (2 ** (1 / 8) - 1), 9, 'percent', 0)

# Section 9: the peak of a sine with the rms of a band one tenth of f0 wide
check('9.3', 'peak over rms of a sine, the constant of the propeller formula', 'sqrt(2)',
      math.sqrt(2), 1.414, 'ratio', 3)

# Section 11: cross terms and averaging before the time ratio
gain = 10 ** (3 / 10)
check('11.2', 'coherence left when both autospectra rise 3 dB and the cross term does not',
      '1/(10^(3/10))^2', 1 / gain ** 2, 0.25, 'of the original', 2)
share, loud, power = 0.10, 2.0, 7
averaged = math.sqrt((1 - share) + share * loud ** 2)
summed = ((1 - share) + share * loud ** power) ** (1 / power)
check('11.2', 'rms of the averaged power, quiet condition = 1', 'sqrt(0.9 + 0.1 x 2^2)', averaged, 1.14, 'times', 2)
check('11.2', 'equivalent rms with the seventh power applied first', '(0.9 + 0.1 x 2^7)^(1/7)', summed, 1.45, 'times', 2)
check('11.2', 'the second over the first', '20 log10(1.453/1.140)', 20 * math.log10(summed / averaged), 2.1, 'dB', 1)
check('11.2', 'test time at the louder level, from the average', '100 (1.140/2)^7',
      100 * (averaged / loud) ** power, 2, 'percent', 0)
check('11.2', 'test time at the louder level, conditions summed first', '100 (0.9 + 0.1 x 2^7)/2^7',
      100 * (summed / loud) ** power, 11, 'percent', 0)

# Section 11.2 also says the averaged level is the lower whenever the conditions differ and the
# exponent on rms is above 2. That is the power mean inequality; here it is tried at random.
draw = random.Random(0)
trials = lower = 0
while trials < 10000:
    count = draw.randint(2, 6)
    shares = [draw.random() for _ in range(count)]
    levels = [draw.uniform(0.1, 10) for _ in range(count)]
    exponent = draw.uniform(2.1, 12)
    total = sum(shares)
    mean = math.sqrt(sum(s * r ** 2 for s, r in zip(shares, levels)) / total)
    equivalent = (sum(s * r ** exponent for s, r in zip(shares, levels)) / total) ** (1 / exponent)
    trials += 1
    lower += mean < equivalent
assert lower == trials
ROWS.append(['11.2', 'random cases in which the averaged level is the lower of the two',
             f'{trials} draws of 2 to 6 conditions, exponent 2.1 to 12', str(lower), 'whenever', 'cases'])

OUT.parent.mkdir(exist_ok=True)
with OUT.open('w', newline='', encoding='utf-8') as handle:
    writer = csv.writer(handle, lineterminator='\n')
    writer.writerow(['section', 'quantity', 'calculation', 'value', 'printed', 'unit'])
    writer.writerows(ROWS)
print(f'{len(ROWS)} rows, every value agrees with the article')

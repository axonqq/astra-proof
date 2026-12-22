"""Run identical CSV round trips against two exporter implementations."""
import argparse
import csv
from io import StringIO
import unittest


def round_trip(order_id, fixed):
    buffer = StringIO(newline="")
    writer = csv.writer(buffer)
    # Converting identifiers to integers silently loses leading zeros.
    if fixed:
        writer.writerow([order_id, "29.00"])
    else:
        writer.writerow([int(order_id), "29.00"])
    buffer.seek(0)
    return next(csv.reader(buffer))[0]


class Orders(unittest.TestCase):
    fixed = False

    def test_leading_zeros(self):
        self.assertEqual(round_trip("00731", self.fixed), "00731")


def ordinary(order_id):
    def check(self):
        self.assertEqual(round_trip(order_id, self.fixed), order_id)
    return check


def run(fixed):
    Orders.fixed = fixed
    for n in range(1000):
        setattr(Orders, f"test_id_{n:03d}", ordinary(str(n)))
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Orders)
    return unittest.TextTestRunner(verbosity=2).run(suite)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixed", action="store_true")
    args = parser.parse_args()
    raise SystemExit(0 if run(args.fixed).wasSuccessful() else 1)

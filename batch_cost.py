"""Split a shared dyeing cost by fabric weight using exact integer arithmetic."""
import argparse
import re


def units(value, places):
    """Convert a decimal string into paise or grams without floating-point rounding."""
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1," + str(places) + r"})?", value):
        raise ValueError(f"Expected a nonnegative number with at most {places} decimal places")
    whole, _, fraction = value.partition(".")
    return int(whole + fraction.ljust(places, "0"))


def split_cost(rupees, weights):
    cost = units(rupees, 2)
    grams = [units(weight, 3) for weight in weights]
    if not grams or min(grams) == 0:
        raise ValueError("Provide at least one weight and use positive weights only")
    total = sum(grams)
    shares, remainders = zip(*(divmod(cost * g, total) for g in grams))
    amounts = list(shares)
    # A tie goes to the earlier order.
    priority = sorted(range(len(grams)), key=remainders.__getitem__, reverse=True)
    for i in priority[:cost - sum(amounts)]:
        amounts[i] += 1
    return amounts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rupees", help="shared cost in INR, up to two decimal places")
    parser.add_argument("kg", nargs="+", help="order weights in kg, up to three decimal places")
    args = parser.parse_args()
    try:
        amounts = split_cost(args.rupees, args.kg)
    except ValueError as error:
        parser.error(str(error))
    for index, amount in enumerate(amounts, 1):
        print(f"Order {index}: INR {amount // 100:,}.{amount % 100:02d}")

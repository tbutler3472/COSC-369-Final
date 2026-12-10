from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Same integers used in Questions 1-3
numbers = [7, 12, 15, 16, 27, 30, 36, 42,
           49, 60, 66, 70, 77, 105, 121]

# Positive training examples
classifications = {
    "prime_power": [7, 16, 27, 49, 121],
    "semiprime": [15, 49, 77, 121],
    "sphenic": [30, 42, 66, 70, 105]
}

# Calculate prime factors and exponents
def factorize(number):
    factors = {}
    divisor = 2

    while divisor * divisor <= number:
        while number % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            number //= divisor
        divisor += 1

    if number > 1:
        factors[number] = factors.get(number, 0) + 1

    return factors


# Generate background knowledge
def generate_background(dataset):
    facts = []

    for number in dataset:
        factors = factorize(number)
        distinct = len(factors)
        total = sum(factors.values())

        facts.append(f"number_value({number}).")

        for prime, exponent in factors.items():
            facts.append(
                f"factor({number},{prime},{exponent})."
            )

        if distinct == 1:
            facts.append(f"one_distinct_factor({number}).")

        if distinct == 2:
            facts.append(f"two_distinct_factors({number}).")

        if distinct == 3:
            facts.append(f"three_distinct_factors({number}).")

        if total == 2:
            facts.append(f"two_total_factors({number}).")

        if all(e == 1 for e in factors.values()):
            facts.append(f"all_exponents_one({number}).")
        else:
            facts.append(f"repeated_factor({number}).")

    return "\n".join(sorted(facts)) + "\n"


# Background predicates available to Popper
predicates = [
    "number_value",
    "one_distinct_factor",
    "two_distinct_factors",
    "three_distinct_factors",
    "two_total_factors",
    "all_exponents_one",
    "repeated_factor"
]

# Generate training files for each classification
for category, positives in classifications.items():
    folder = BASE_DIR / category
    folder.mkdir(exist_ok=True)

    # Background knowledge
    background = generate_background(numbers)
    (folder / "bk.pl").write_text(background)

    # Positive and negative examples
    examples = []

    for number in numbers:
        if number in positives:
            examples.append(f"pos({category}({number})).")
        else:
            examples.append(f"neg({category}({number})).")

    (folder / "exs.pl").write_text(
        "\n".join(examples) + "\n"
    )

    # Learning bias
    bias = [
        "max_vars(1).",
        "max_body(3).",
        f"head_pred({category},1)."
    ]

    for predicate in predicates:
        bias.append(f"body_pred({predicate},1).")

    (folder / "bias.pl").write_text(
        "\n".join(bias) + "\n"
    )

    print(f"Created training files for {category}")
    print(f"Positive examples: {len(positives)}")
    print(f"Negative examples: {len(numbers) - len(positives)}")
    print()

# Background knowledge for unseen test integers
test_numbers = [2, 8, 9, 18, 21, 25, 28, 35,
                64, 84, 110, 125, 130, 143, 169]

(BASE_DIR / "test_background.pl").write_text(
    generate_background(test_numbers)
)

print("Created background knowledge for unseen test integers.")
print("All files generated successfully.")
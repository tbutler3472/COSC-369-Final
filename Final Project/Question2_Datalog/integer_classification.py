from pyDatalog import pyDatalog

pyDatalog.clear()

pyDatalog.create_terms(
    'N, P, Q, R, E, F, '
    'factor, integer, repeated, multiple_factors, '
    'three_factors, four_factors, '
    'prime, prime_power, semiprime, sphenic, square_free'
)

# Prime factorization data
data = {
    7: [(7, 1)],
    12: [(2, 2), (3, 1)],
    15: [(3, 1), (5, 1)],
    16: [(2, 4)],
    27: [(3, 3)],
    30: [(2, 1), (3, 1), (5, 1)],
    36: [(2, 2), (3, 2)],
    42: [(2, 1), (3, 1), (7, 1)],
    49: [(7, 2)],
    60: [(2, 2), (3, 1), (5, 1)],
    66: [(2, 1), (3, 1), (11, 1)],
    70: [(2, 1), (5, 1), (7, 1)],
    77: [(7, 1), (11, 1)],
    105: [(3, 1), (5, 1), (7, 1)],
    121: [(11, 2)]
}

# Store Datalog facts
for number, factors in data.items():
    +integer(number)

    for p, e in factors:
        +factor(number, p, e)

# Supporting rules
repeated(N) <= factor(N, P, E) & (E > 1)

multiple_factors(N) <= (
    factor(N, P, E) &
    factor(N, Q, F) &
    (P < Q)
)

three_factors(N) <= (
    factor(N, P, E) &
    factor(N, Q, F) &
    factor(N, R, E) &
    (P < Q) &
    (Q < R)
)

# Use separate variables for factor exponents
pyDatalog.create_terms('A, B, C, D, S')

three_factors(N) <= (
    factor(N, P, A) &
    factor(N, Q, B) &
    factor(N, R, C) &
    (P < Q) &
    (Q < R)
)

four_factors(N) <= (
    factor(N, P, A) &
    factor(N, Q, B) &
    factor(N, R, C) &
    factor(N, S, D) &
    (P < Q) &
    (Q < R) &
    (R < S)
)

# Classification rules
prime(N) <= factor(N, N, 1)

prime_power(N) <= (
    integer(N) & ~multiple_factors(N)
)

square_free(N) <= (
    integer(N) & ~repeated(N)
)

semiprime(N) <= (
    factor(N, P, 2) & ~multiple_factors(N)
)

semiprime(N) <= (
    multiple_factors(N) &
    square_free(N) &
    ~three_factors(N)
)

sphenic(N) <= (
    three_factors(N) &
    square_free(N) &
    ~four_factors(N)
)

# Classification queries
categories = {
    "prime": prime,
    "prime_power": prime_power,
    "semiprime": semiprime,
    "sphenic": sphenic,
    "square_free": square_free
}

results = {}

for name, relation in categories.items():
    results[name] = sorted(
        row[0] for row in relation(N).data
    )

# Display all integers
print("INTEGER CLASSIFICATION RESULTS")
print("-" * 40)

classifications = {}

for number in data:
    classes = [
        name for name, numbers in results.items()
        if number in numbers
    ]

    classifications[number] = classes
    print(f"{number}: {classes}")

# Display results by category
print("\nCLASSIFICATION CATEGORIES")
print("-" * 40)

for name, numbers in results.items():
    print(f"{name}: {numbers}")

# Display overlapping classifications
print("\nOVERLAPPING CLASSIFICATIONS")
print("-" * 40)

for number, classes in classifications.items():
    if len(classes) > 1:
        print(f"{number}: {classes}")

# Individual queries
print("\nINDIVIDUAL INTEGER QUERIES")
print("-" * 40)

for number in [49, 30]:
    print(f"{number}: {classifications[number]}")
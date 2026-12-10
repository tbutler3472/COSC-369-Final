% Question 1 - Prolog Integer Classification

% Prime factorization facts
factorization(7,   [7-1]).
factorization(12,  [2-2, 3-1]).
factorization(15,  [3-1, 5-1]).
factorization(16,  [2-4]).
factorization(27,  [3-3]).
factorization(30,  [2-1, 3-1, 5-1]).
factorization(36,  [2-2, 3-2]).
factorization(42,  [2-1, 3-1, 7-1]).
factorization(49,  [7-2]).
factorization(60,  [2-2, 3-1, 5-1]).
factorization(66,  [2-1, 3-1, 11-1]).
factorization(70,  [2-1, 5-1, 7-1]).
factorization(77,  [7-1, 11-1]).
factorization(105, [3-1, 5-1, 7-1]).
factorization(121, [11-2]).

% Classification rules
prime(N) :-
    factorization(N, [N-1]).

prime_power(N) :-
    factorization(N, [_-E]),
    E >= 1.

total_exponents([], 0).

total_exponents([_-E | Rest], Total) :-
    total_exponents(Rest, Remaining),
    Total is E + Remaining.

semiprime(N) :-
    factorization(N, Factors),
    total_exponents(Factors, 2).

sphenic(N) :-
    factorization(N, [_-1, _-1, _-1]).

all_exponents_one([]).

all_exponents_one([_-1 | Rest]) :-
    all_exponents_one(Rest).

square_free(N) :-
    factorization(N, Factors),
    all_exponents_one(Factors).

% Classification queries
classification(N, prime) :-
    prime(N).

classification(N, prime_power) :-
    prime_power(N).

classification(N, semiprime) :-
    semiprime(N).

classification(N, sphenic) :-
    sphenic(N).

classification(N, square_free) :-
    square_free(N).

classify(N, Classes) :-
    factorization(N, _),
    findall(Class, classification(N, Class), Classes).

% Test all 15 integers
run_tests :-
    writeln('INTEGER CLASSIFICATION RESULTS'),
    writeln('----------------------------------------'),
    forall(
        factorization(N, _),
        (
            classify(N, Classes),
            format('~w: ~w~n', [N, Classes])
        )
    ),
    writeln('----------------------------------------').

% Display results by category
category_results :-
    writeln('CLASSIFICATION CATEGORIES'),
    writeln('----------------------------------------'),
    forall(
        member(Category,
            [prime, prime_power, semiprime,
             sphenic, square_free]),
        (
            findall(N, classification(N, Category), Numbers),
            format('~w: ~w~n', [Category, Numbers])
        )
    ).

% Display overlapping classifications
overlapping_classes :-
    writeln('OVERLAPPING CLASSIFICATIONS'),
    writeln('----------------------------------------'),
    forall(
        (
            factorization(N, _),
            classify(N, Classes),
            length(Classes, Count),
            Count > 1
        ),
        format('~w: ~w~n', [N, Classes])
    ).
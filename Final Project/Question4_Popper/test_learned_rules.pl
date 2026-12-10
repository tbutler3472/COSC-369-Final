% Load background knowledge for unseen integers
:- consult('test_background.pl').

% Rules discovered by Popper
prime_power(V0):- one_distinct_factor(V0).

semiprime(V0):- two_total_factors(V0).

sphenic(V0):- three_distinct_factors(V0),
              all_exponents_one(V0).

% Classification queries
classification(N, prime_power):- prime_power(N).
classification(N, semiprime):- semiprime(N).
classification(N, sphenic):- sphenic(N).

classify(N, Classes):-
    findall(C, classification(N, C), Classes).

% Expected classifications for unseen integers
expected(2, [prime_power]).
expected(8, [prime_power]).
expected(9, [prime_power, semiprime]).
expected(18, []).
expected(21, [semiprime]).
expected(25, [prime_power, semiprime]).
expected(28, []).
expected(35, [semiprime]).
expected(64, [prime_power]).
expected(84, []).
expected(110, [sphenic]).
expected(125, [prime_power]).
expected(130, [sphenic]).
expected(143, [semiprime]).
expected(169, [prime_power, semiprime]).

% Test each unseen integer
test_integer(N, Expected, Score):-
    classify(N, Actual),
    (Actual == Expected ->
        Status = 'PASS',
        Score = 1
    ;
        Status = 'FAIL',
        Score = 0
    ),
    format('~w | Predicted: ~w | Expected: ~w | ~w~n',
           [N, Actual, Expected, Status]).

% Run all tests and calculate accuracy
run_tests:-
    writeln('=== POPPER UNSEEN INTEGER TESTS ==='),
    nl,

    findall(Score,
        (expected(N, Expected),
         test_integer(N, Expected, Score)),
        Scores),

    sum_list(Scores, Correct),
    length(Scores, Total),
    Accuracy is (Correct / Total) * 100,

    nl,
    writeln('=== TEST RESULTS ==='),
    format('Correct: ~w/~w~n', [Correct, Total]),
    format('Accuracy: ~2f%~n', [Accuracy]).

% Display integers with overlapping classifications
overlapping_classes:-
    nl,
    writeln('=== OVERLAPPING CLASSIFICATIONS ==='),
    forall(
        (expected(N, _),
         classify(N, Classes),
         length(Classes, Count),
         Count > 1),
        format('~w: ~w~n', [N, Classes])
    ).

% Run all testing queries
main:-
    run_tests,
    overlapping_classes.
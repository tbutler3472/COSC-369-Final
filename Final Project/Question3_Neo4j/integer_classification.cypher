// Create integers and their prime factors
UNWIND [
    {number: 7, factors: [[7,1]]},
    {number: 12, factors: [[2,2],[3,1]]},
    {number: 15, factors: [[3,1],[5,1]]},
    {number: 16, factors: [[2,4]]},
    {number: 27, factors: [[3,3]]},
    {number: 30, factors: [[2,1],[3,1],[5,1]]},
    {number: 36, factors: [[2,2],[3,2]]},
    {number: 42, factors: [[2,1],[3,1],[7,1]]},
    {number: 49, factors: [[7,2]]},
    {number: 60, factors: [[2,2],[3,1],[5,1]]},
    {number: 66, factors: [[2,1],[3,1],[11,1]]},
    {number: 70, factors: [[2,1],[5,1],[7,1]]},
    {number: 77, factors: [[7,1],[11,1]]},
    {number: 105, factors: [[3,1],[5,1],[7,1]]},
    {number: 121, factors: [[11,2]]}
] AS data
MERGE (n:Integer {value: data.number})
UNWIND data.factors AS factor
MERGE (p:Prime {value: factor[0]})
MERGE (n)-[r:HAS_FACTOR]->(p)
SET r.exponent = factor[1];


// Create classification categories
UNWIND [
    'prime',
    'prime_power',
    'semiprime',
    'sphenic',
    'square_free'
] AS category
MERGE (:Classification {name: category});


// Identify prime numbers
MATCH (n:Integer)-[r:HAS_FACTOR]->(p:Prime)
WITH n, count(p) AS factors, sum(r.exponent) AS total
WHERE factors = 1 AND total = 1
MATCH (c:Classification {name: 'prime'})
MERGE (n)-[:BELONGS_TO]->(c);


// Identify prime powers
MATCH (n:Integer)-[r:HAS_FACTOR]->(p:Prime)
WITH n, count(p) AS factors
WHERE factors = 1
MATCH (c:Classification {name: 'prime_power'})
MERGE (n)-[:BELONGS_TO]->(c);


// Identify semiprime numbers
MATCH (n:Integer)-[r:HAS_FACTOR]->(p:Prime)
WITH n, sum(r.exponent) AS total
WHERE total = 2
MATCH (c:Classification {name: 'semiprime'})
MERGE (n)-[:BELONGS_TO]->(c);


// Identify sphenic numbers
MATCH (n:Integer)-[r:HAS_FACTOR]->(p:Prime)
WITH n, count(p) AS factors, max(r.exponent) AS highest
WHERE factors = 3 AND highest = 1
MATCH (c:Classification {name: 'sphenic'})
MERGE (n)-[:BELONGS_TO]->(c);


// Identify square-free numbers
MATCH (n:Integer)-[r:HAS_FACTOR]->(p:Prime)
WITH n, max(r.exponent) AS highest
WHERE highest = 1
MATCH (c:Classification {name: 'square_free'})
MERGE (n)-[:BELONGS_TO]->(c);


// Display integers and their prime factors
MATCH (n:Integer)-[r:HAS_FACTOR]->(p:Prime)
RETURN n.value AS Integer,
       p.value AS PrimeFactor,
       r.exponent AS Exponent
ORDER BY Integer, PrimeFactor;


// Display classifications for all 15 integers
MATCH (n:Integer)
OPTIONAL MATCH (n)-[:BELONGS_TO]->(c:Classification)
WITH n, c
ORDER BY c.name
RETURN n.value AS Integer,
       collect(c.name) AS Classifications
ORDER BY Integer;


// Display integers belonging to each category
MATCH (c:Classification)
OPTIONAL MATCH (n:Integer)-[:BELONGS_TO]->(c)
WITH c, n
ORDER BY n.value
RETURN c.name AS Classification,
       collect(n.value) AS Integers
ORDER BY Classification;


// Display overlapping classifications
MATCH (n:Integer)-[:BELONGS_TO]->(c:Classification)
WITH n, c
ORDER BY c.name
WITH n, collect(c.name) AS classifications
WHERE size(classifications) > 1
RETURN n.value AS Integer,
       classifications AS Classifications
ORDER BY Integer;


// Individual integer queries
MATCH (n:Integer)
WHERE n.value IN [49, 30]
OPTIONAL MATCH (n)-[:BELONGS_TO]->(c:Classification)
WITH n, c
ORDER BY c.name
RETURN n.value AS Integer,
       collect(c.name) AS Classifications
ORDER BY Integer;


// Graph visualization of five integers
MATCH (n:Integer)-[r:HAS_FACTOR]->(p:Prime)
WHERE n.value IN [7, 15, 30, 49, 60]
OPTIONAL MATCH (n)-[b:BELONGS_TO]->(c:Classification)
RETURN n, r, p, b, c;
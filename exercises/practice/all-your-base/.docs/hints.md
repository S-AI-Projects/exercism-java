# Hints

## Java primitive digits and boxed values

The reference accepts and returns `int[]`, so the digits are primitive `int`
values. Java can box a primitive into an `Integer` when an API needs an object,
and it can unbox an `Integer` back to `int`:

```java
int digit = 7;
Integer boxedDigit = digit;
System.out.println("digit=" + digit + ", boxed=" + boxedDigit);
```

Output:

```text
digit=7, boxed=7
```

Unboxing needs a real `Integer` value. A null boxed value cannot become an
`int`:

```java
Integer missingDigit = null;
int digit = missingDigit; // throws NullPointerException
```

That is a useful reason to keep the exercise's digit representation as `int[]`
unless an object collection is needed. The input bases and digit bounds still
need the `IllegalArgumentException` checks required by the exercise; boxing
does not replace those checks. See the [Java autoboxing tutorial](https://docs.oracle.com/javase/tutorial/java/data/autoboxing.html).

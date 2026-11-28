# Hints

## Choosing a distance calculation

The reference first calculates the Euclidean distance from the dart to the
origin, then compares that distance with radii 1, 5, and 10. This follows the
geometry directly, though `sqrt` is extra work when the only question is which
circle contains the point.

For example, the point `(3, 4)` has squared distance `3² + 4² = 25`, so its
distance is exactly 5 and it scores 5 points. A second approach can compare
the squared distance with squared radii (1, 25, and 100). It avoids the square
root and still needs only constant extra space; the radius comparisons must
keep the same inclusive boundaries as the specification. The distance form
can be easier to read when explaining the geometry, while squared comparisons
are useful when only threshold membership matters.

class Darts {
    private static final double[] SQUARED_RADII = {1.0, 25.0, 100.0};
    private static final int[] SCORES = {10, 5, 1};

    int score(double x, double y) {
        double squaredDistance = x * x + y * y;
        for (int ring = 0; ring < SQUARED_RADII.length; ring++) {
            if (squaredDistance <= SQUARED_RADII[ring]) {
                return SCORES[ring];
            }
        }
        return 0;
    }
}

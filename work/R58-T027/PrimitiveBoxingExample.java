class PrimitiveBoxingExample {
    public static void main(String[] args) {
        int digit = 7;
        Integer boxedDigit = digit;
        System.out.println("digit=" + digit + ", boxed=" + boxedDigit);

        Integer missingDigit = null;
        try {
            int unboxedDigit = missingDigit;
            System.out.println("unexpected=" + unboxedDigit);
        } catch (NullPointerException exception) {
            System.out.println("null unboxing throws NullPointerException");
        }
    }
}

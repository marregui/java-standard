package dev.example.fixture;

import java.util.function.IntUnaryOperator;

// G-10.8: braces on every block; arrow cases, lambdas and else-if need none of their own.
final class NeedBracesOk {
    int pick(final int x) {
        final IntUnaryOperator next = y -> y + 1;
        final int r = switch (x) {
            case 1 -> 10;
            case 2 -> next.applyAsInt(x);
            default -> 0;
        };
        if (x > 0) {
            return r;
        } else if (x < 0) {
            return -r;
        }
        return 0;
    }
}

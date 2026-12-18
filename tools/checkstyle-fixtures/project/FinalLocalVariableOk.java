package dev.example.fixture;

import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.function.IntUnaryOperator;

// G-10.2: final where never reassigned; bare where reassigned or where nothing is assigned.
abstract class FinalLocalVariableOk {
    private int data;

    long sum(final List<Long> values, final int from) {
        long total = 0;
        for (int i = from, n = values.size(); i < n; i++) {
            final long v = values.get(i);
            total += v;
        }
        return total;
    }

    // a reassigned parameter stays bare
    int reassigned(int x) {
        x = x + 1;
        return x;
    }

    // lambda parameters, pattern variables and record patterns stay bare
    int patterns(final Object o) {
        final IntUnaryOperator f = x -> x + 1;
        if (o instanceof String s) {
            return s.length();
        }
        if (o instanceof Point(int px, int py)) {
            return px + py;
        }
        return switch (o) {
            case Integer i -> f.applyAsInt(i);
            default -> 0;
        };
    }

    int resources(final InputStream source) {
        try (final InputStream in = source) {
            return in.read();
        } catch (final IOException | RuntimeException e) {
            return -1;
        }
    }

    int unnamed(final List<String> items) {
        int count = 0;
        for (final String _ : items) {
            count++;
        }
        try {
            return count / items.size();
        } catch (final ArithmeticException _) {
            return 0;
        }
    }

    // statements before super() in a constructor (G-16.8)
    static final class Child extends FinalLocalVariableOk {
        private final int limit;

        Child(final int limit) {
            if (limit < 0) {
                throw new IllegalArgumentException("negative limit [limit=" + limit + "]");
            }
            this.limit = limit;
            super();
        }

        @Override
        void abs(final int a) {
            data = a + limit;
        }
    }

    // the parameters of a method without a body stay bare
    abstract void abs(int a);

    native void nat(int a);

    interface Shape {
        int area(int scale);

        default int twice(final int scale) {
            return 2 * area(scale);
        }
    }

    record Point(int x, int y) {
        Point(final int x) {
            this(x, 0);
        }
    }
}

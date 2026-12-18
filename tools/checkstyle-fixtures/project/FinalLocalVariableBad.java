package dev.example.fixture;

import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.function.IntUnaryOperator;

// G-10.2: declarations never reassigned and not final, in the shapes the build reports.
class FinalLocalVariableBad {
    private int seed;

    FinalLocalVariableBad(int seed) {
        this.seed = seed;
    }

    long sum(List<Long> values) {
        long total = 0;
        long unused = 5;
        for (Long v : values) {
            total += v;
        }
        return total + unused + seed;
    }

    int resources(final InputStream source) {
        try {
            return source.read();
        } catch (IOException e) {
            return -1;
        }
    }

    int unnamed(final List<String> items) {
        try {
            return items.size();
        } catch (ArithmeticException _) {
            return 0;
        }
    }

    int lambda(final int k) {
        final IntUnaryOperator f = q -> {
            int u = q + 1;
            return u;
        };
        var list = new java.util.ArrayList<String>();
        return f.applyAsInt(k) + list.size();
    }

    interface Shape {
        default int twice(int scale) {
            return 2 * scale;
        }

        static int none(int scale) {
            return scale * 0;
        }
    }

    record Point(int x, int y) {
        Point(int x) {
            this(x, 0);
        }
    }

    enum Kind {
        A(1);

        private final int code;

        Kind(int code) {
            this.code = code;
        }
    }

    Object anon() {
        return new Object() {
            int id(int v) {
                return v;
            }
        };
    }
}

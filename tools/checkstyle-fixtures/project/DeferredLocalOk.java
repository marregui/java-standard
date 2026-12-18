package dev.example.fixture;

import java.util.function.IntUnaryOperator;

// G-10.2: a local declared without an initialiser and assigned later stays bare, in a block, a
// case group, an arrow block and a lambda block.
final class DeferredLocalOk {
    int pick(final boolean b, final int k) {
        int y;
        if (b) {
            y = 1;
        } else {
            y = 2;
        }
        switch (k) {
            case 1:
                int z;
                z = 2;
                return z + y;
            default:
                break;
        }
        final int r = switch (k) {
            case 2 -> {
                int w;
                w = 3;
                yield w;
            }
            default -> 0;
        };
        final IntUnaryOperator f = q -> {
            int u;
            u = q + 1;
            return u;
        };
        return r + f.applyAsInt(y);
    }
}

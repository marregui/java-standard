package dev.example.fixture;

// G-10.8: if, else, for, enhanced for, while and do without braces, and an empty while body.
final class NeedBracesBad {
    int pick(final int x) {
        if (x > 0) return 1;
        if (x < -5)
            return 2;
        else
            return 3;
    }

    int sum(final int x, final boolean b) {
        int s = 0;
        for (int i = 0; i < x; i++) s += i;
        for (final int k : new int[] {1}) s += k;
        while (s > 100) s--;
        do s++; while (s < 0);
        while (b);
        return s;
    }
}

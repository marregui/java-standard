package dev.example.fixture;

// G-10.2: a local with an initialiser and never reassigned is not a deferred local; it is reported.
final class DeferredLocalBad {
    int pick(final boolean b) {
        int y = b ? 1 : 2;
        return y;
    }
}

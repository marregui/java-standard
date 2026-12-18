package dev.example.fixture;

import org.junit.jupiter.api.Test;

import java.util.List;

// G-10.11: the third-party group before the JDK group.
final class CustomImportOrderGroupBad {
    private final List<String> names = List.of();

    @Test
    void run() {
        names.clear();
    }
}

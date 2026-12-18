package dev.example.fixture;

import java.util.List;
import org.junit.jupiter.api.Test;

// G-10.11: no blank line between the JDK group and the third-party group.
final class CustomImportOrderBlankBad {
    private final List<String> names = List.of();

    @Test
    void run() {
        names.clear();
    }
}

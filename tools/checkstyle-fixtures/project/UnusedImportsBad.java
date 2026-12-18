package dev.example.fixture;

import java.util.List;
import java.util.Map;

// G-10.11: an import nothing uses.
final class UnusedImportsBad {
    private final List<String> names = List.of();

    List<String> names() {
        return names;
    }
}

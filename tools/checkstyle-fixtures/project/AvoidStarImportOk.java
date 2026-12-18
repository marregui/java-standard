package dev.example.fixture;

import java.util.List;

// G-10.11: single-type imports.
final class AvoidStarImportOk {
    private final List<String> names = List.of();

    List<String> names() {
        return names;
    }
}

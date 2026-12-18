package dev.example.fixture;

import module java.base;

// G-16.10: an import module declaration.
final class ImportModuleBad {
    private final List<String> names = List.of();

    List<String> names() {
        return names;
    }
}

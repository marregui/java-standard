package dev.example.fixture;

import java.util.*;

// G-10.11: a wildcard import.
final class AvoidStarImportBad {
    private final List<String> names = List.of();

    List<String> names() {
        return names;
    }
}

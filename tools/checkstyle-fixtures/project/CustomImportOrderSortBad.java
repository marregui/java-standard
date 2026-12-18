package dev.example.fixture;

import java.util.Map;
import java.util.List;

// G-10.11: a group not sorted.
final class CustomImportOrderSortBad {
    private final Map<String, List<String>> names = Map.of();

    Map<String, List<String>> names() {
        return names;
    }
}

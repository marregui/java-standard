package dev.example.fixture;

import java.util.List;
import java.util.Map;

/** G-10.11: a type named only in a {@link Map} of a doc comment counts as used. */
final class UnusedImportsOk {
    private final List<String> names = List.of();

    List<String> names() {
        return names;
    }
}

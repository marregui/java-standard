package dev.example.fixture;

import java.util.List;

import dev.example.core.Engine;

import static java.util.Objects.requireNonNull;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static dev.example.core.Engine.start;

// G-10.11: static imports ordered by group (JDK, third-party, project), not as one sorted group.
final class CustomImportOrderStaticBad {
    private final List<Engine> engines = List.of();

    void run() {
        assertEquals(0, requireNonNull(engines).size());
        start();
    }
}

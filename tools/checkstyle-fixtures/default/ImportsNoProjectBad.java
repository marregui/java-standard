package dev.example.fixture;

import java.util.List;

import com.sun.jna.Native;
import org.junit.jupiter.api.Test;

import dev.example.core.Engine;

// G-10.11 with no projectPackagePattern set: a separate project group is reported until the property names it.
final class ImportsNoProjectBad {
    private final List<Native> natives = List.of();
    private final Engine engine = null;

    @Test
    void run() {
        engine.start(natives);
    }
}

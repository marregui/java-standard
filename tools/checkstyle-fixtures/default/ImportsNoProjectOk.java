package dev.example.fixture;

import java.util.List;

import com.sun.jna.Native;
import dev.example.core.Engine;
import org.junit.jupiter.api.Test;

// G-10.11 with no projectPackagePattern set: the project's own imports sort with the third-party group.
final class ImportsNoProjectOk {
    private final List<Native> natives = List.of();
    private final Engine engine = null;

    @Test
    void run() {
        engine.start(natives);
    }
}

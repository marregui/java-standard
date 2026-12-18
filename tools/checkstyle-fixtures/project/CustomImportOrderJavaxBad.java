package dev.example.fixture;

import java.util.List;

import javax.annotation.Nullable;
import org.junit.jupiter.api.Test;

// G-10.11: a third-party javax package filed under third-party; every javax package is JDK.
final class CustomImportOrderJavaxBad {
    @Nullable
    private final List<String> names = null;

    @Test
    void run() {
        names.clear();
    }
}

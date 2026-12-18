package dev.example.fixture;

import java.util.List;

// G-16.10: single-type imports; a comment that quotes the declaration is not reported:
// import module java.base;
/*
import module java.base;
*/
final class ImportModuleOk {
    private final List<String> names = List.of();

    // a text block that holds Java source is not a declaration
    private final String source = """
        import module java.base;
        """;

    List<String> names() {
        return names;
    }

    String source() {
        return source;
    }
}

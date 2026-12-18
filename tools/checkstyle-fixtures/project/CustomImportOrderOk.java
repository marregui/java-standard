package dev.example.fixture;

import com.sun.net.httpserver.HttpServer;
import java.util.List;
import javax.annotation.Nullable;
import org.w3c.dom.Document;

import com.sun.jna.Native;
import org.junit.jupiter.api.Test;

import dev.example.core.Engine;

import static dev.example.core.Engine.start;
import static java.util.Objects.requireNonNull;
import static org.junit.jupiter.api.Assertions.assertEquals;

// G-10.11: the JDK group (exported com.sun and org.w3c packages and every javax package
// included), then third-party, then the project's own, then static imports as one sorted group.
final class CustomImportOrderOk {
    private final HttpServer server = null;
    @Nullable
    private final List<Document> documents = null;
    private final Native library = null;
    private final Engine engine = null;

    @Test
    void run() {
        start(server, library, engine);
        assertEquals(0, requireNonNull(documents).size());
    }
}

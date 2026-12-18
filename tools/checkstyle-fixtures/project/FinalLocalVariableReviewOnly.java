package dev.example.fixture;

import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.function.IntSupplier;

// G-10.2: shapes the rule asks final for that FinalLocalVariable does not report (Checkstyle
// 14.3.0), left to review: a field, a try-with-resources variable, a multi-catch parameter, a
// basic-for initialiser, an unnamed enhanced-for variable and an unnamed local. Nothing here
// is reported.
final class FinalLocalVariableReviewOnly {
    private int never = 1;

    int resources(final InputStream source) {
        try (InputStream in = source) {
            return in.read() + never;
        } catch (IOException | RuntimeException e) {
            return -1;
        }
    }

    int loops(final List<String> items) {
        int count = 0;
        for (int i = 0; i < 1; ) {
            count += i;
            break;
        }
        for (String _ : items) {
            count++;
        }
        return count;
    }

    int unnamed(final IntSupplier s) {
        int _ = s.getAsInt();
        return 0;
    }
}

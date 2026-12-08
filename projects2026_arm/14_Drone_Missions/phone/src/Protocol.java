package soc3050.drone;

import java.util.Locale;

final class Protocol {
    private Protocol() {}

    static String frame(String body) {
        return String.format(Locale.ROOT, "$%s*%02X\n", body, checksum(body));
    }

    static String body(String line) {
        int star = line.length() - 3;
        if (star < 2 || line.charAt(0) != '$' || line.charAt(star) != '*') return null;
        int hi = Character.digit(line.charAt(star + 1), 16);
        int lo = Character.digit(line.charAt(star + 2), 16);
        if (hi < 0 || lo < 0) return null;
        String body = line.substring(1, star);
        return checksum(body) == (hi << 4 | lo) ? body : null;
    }

    private static int checksum(String body) {
        int value = 0;
        for (int i = 0; i < body.length(); i++) value ^= body.charAt(i);
        return value;
    }
}

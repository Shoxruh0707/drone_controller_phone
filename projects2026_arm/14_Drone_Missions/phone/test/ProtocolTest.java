package soc3050.drone;

public final class ProtocolTest {
    public static void main(String[] args) {
        check("$PHONE,TAKEOFF*24\n".equals(Protocol.frame("PHONE,TAKEOFF")));
        check("$PHONE,STICK,-100,50*2F\n".equals(Protocol.frame("PHONE,STICK,-100,50")));
        check("POS,0,HOLD,0,0,20,0,-1,100".equals(Protocol.body("$POS,0,HOLD,0,0,20,0,-1,100*6C")));
        check(Protocol.body("$POS,0,HOLD,0,0,20,0,-1,100*7C") == null);
        check(Protocol.body("step cost") == null);
        System.out.println("Phone protocol: 5 checks passed");
    }

    private static void check(boolean condition) {
        if (!condition) throw new AssertionError("Incorrect Wokwi serial frame");
    }
}

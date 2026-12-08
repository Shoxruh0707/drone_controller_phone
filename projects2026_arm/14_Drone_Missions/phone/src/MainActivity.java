package soc3050.drone;

import android.app.Activity;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.os.Bundle;
import android.os.SystemClock;
import android.text.InputType;
import android.view.MotionEvent;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.SocketTimeoutException;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ConcurrentLinkedQueue;

public final class MainActivity extends Activity {
    private EditText host;
    private TextView status, telemetry;
    private Button connect, takeOff, land;
    private Stick stick, rotation;
    private Session session;

    @SuppressWarnings("deprecation") // Legacy insets also keep the controls clear on API 23–29.
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        int margin = dp(16);
        layout.setOnApplyWindowInsetsListener((view, insets) -> {
            view.setPadding(margin + insets.getSystemWindowInsetLeft(), margin + insets.getSystemWindowInsetTop(),
                    margin + insets.getSystemWindowInsetRight(), margin + insets.getSystemWindowInsetBottom());
            return insets;
        });
        TextView title = new TextView(this);
        title.setText("SOC3050 Drone");
        title.setTextSize(24);
        layout.addView(title);
        host = new EditText(this);
        host.setSingleLine(true);
        host.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        host.setHint("Simulator IP address");
        host.setText(getPreferences(MODE_PRIVATE).getString("host", "192.168.1.4"));
        layout.addView(host);
        connect = button("Connect", () -> {
            if (session != null) disconnect("Disconnected");
            else startConnection();
        });
        layout.addView(connect);
        status = new TextView(this);
        status.setText("Disconnected");
        layout.addView(status);
        telemetry = new TextView(this);
        telemetry.setText("Waiting for telemetry");
        layout.addView(telemetry);

        LinearLayout actions = new LinearLayout(this);
        takeOff = button("Take Off", () -> { if (session != null) session.commands.add("TAKEOFF"); });
        land = button("Land", () -> { if (session != null) session.commands.add("LAND"); });
        actions.addView(takeOff, new LinearLayout.LayoutParams(0, -2, 1));
        actions.addView(land, new LinearLayout.LayoutParams(0, -2, 1));
        layout.addView(actions);
        LinearLayout joysticks = new LinearLayout(this);
        joysticks.setMotionEventSplittingEnabled(true);
        stick = new Stick(this, false);
        rotation = new Stick(this, true);
        addStick(joysticks, "Move", stick);
        addStick(joysticks, "Rotate / Height", rotation);
        layout.addView(joysticks, new LinearLayout.LayoutParams(-1, 0, 1));
        controls(false);
        setContentView(layout);
    }

    private int dp(int value) { return Math.round(value * getResources().getDisplayMetrics().density); }

    private void addStick(LinearLayout row, String label, Stick control) {
        LinearLayout column = new LinearLayout(this);
        column.setOrientation(LinearLayout.VERTICAL);
        TextView caption = new TextView(this);
        caption.setText(label);
        caption.setGravity(android.view.Gravity.CENTER);
        column.addView(caption);
        column.addView(control, new LinearLayout.LayoutParams(-1, 0, 1));
        row.addView(column, new LinearLayout.LayoutParams(0, -1, 1));
    }

    private Button button(String label, Runnable action) {
        Button button = new Button(this);
        button.setText(label);
        button.setOnClickListener(view -> action.run());
        return button;
    }

    private void controls(boolean enabled) {
        takeOff.setEnabled(enabled);
        land.setEnabled(enabled);
        stick.setEnabled(enabled);
        rotation.setEnabled(enabled);
        if (!enabled) {
            stick.center();
            rotation.center();
        }
    }

    private void startConnection() {
        String address = host.getText().toString().trim();
        if (address.isEmpty()) { status.setText("Enter the simulator IP"); return; }
        getPreferences(MODE_PRIVATE).edit().putString("host", address).apply();
        session = new Session(address);
        host.setEnabled(false);
        status.setText("Connecting to port 4000…");
        connect.setText("Disconnect");
        new Thread(session, "drone-tcp").start();
    }

    private void disconnect(String message) {
        Session current = session;
        session = null;
        if (current != null) {
            try { current.socket.close(); } catch (IOException ignored) { }
        }
        controls(false);
        host.setEnabled(true);
        connect.setText("Connect");
        telemetry.setText("Waiting for telemetry");
        status.setText(message);
    }

    @Override protected void onStop() {
        disconnect("Disconnected");
        super.onStop();
    }

    private final class Session implements Runnable {
        final Socket socket = new Socket();
        final ConcurrentLinkedQueue<String> commands = new ConcurrentLinkedQueue<>();
        final String address;
        volatile String axes = "0,0";
        volatile String yawClimb = "0,0";
        private boolean piloting;
        private final StringBuilder line = new StringBuilder();
        private boolean discardLine;

        Session(String address) { this.address = address; }

        @Override public void run() {
            try {
                socket.connect(new InetSocketAddress(address, 4000), 3000);
                socket.setTcpNoDelay(true);
                socket.setSoTimeout(40);
                InputStream input = socket.getInputStream();
                OutputStream output = socket.getOutputStream();
                byte[] bytes = new byte[1024];
                runOnUiThread(() -> {
                    if (session == this) { status.setText("Connected"); controls(true); }
                });
                long next = SystemClock.elapsedRealtime();
                while (!socket.isClosed()) {
                    String action;
                    while ((action = commands.poll()) != null) {
                        send(output, action);
                        if ("LAND".equals(action)) piloting = false;
                    }
                    long now = SystemClock.elapsedRealtime();
                    if (piloting && now >= next) {
                        send(output, "STICK," + axes + "," + yawClimb);
                        next = now + 100;
                    }
                    try {
                        int count = input.read(bytes);
                        if (count < 0) throw new IOException("Simulator closed the connection");
                        for (int i = 0; i < count; i++) receive(bytes[i] & 255);
                    } catch (SocketTimeoutException idle) {
                        // An idle serial link still needs the next joystick update.
                    }
                }
            } catch (IOException error) {
                runOnUiThread(() -> {
                    if (session == this) disconnect("Connection ended: " + error.getMessage());
                });
            } finally {
                try { socket.close(); } catch (IOException ignored) { }
            }
        }

        private void send(OutputStream out, String command) throws IOException {
            out.write(Protocol.frame("PHONE," + command).getBytes(StandardCharsets.US_ASCII));
        }

        private void receive(int value) {
            if (value == '\r' || value == '\n') {
                String body = discardLine ? null : Protocol.body(line.toString());
                line.setLength(0);
                discardLine = false;
                if (body != null) showFrame(body);
            } else if (!discardLine) {
                if (line.length() < 256) line.append((char) value);
                else discardLine = true;
            }
        }

        private void showFrame(String body) {
            String[] fields = body.split(",");
            if (fields[0].equals("POS") && fields.length == 9) {
                String mode = fields[2];
                if (mode.equals("LAND") || mode.equals("RTL") || mode.equals("MISSION")) {
                    piloting = false;
                }
                final String label;
                try {
                    label = mode + "  ·  " + (Integer.parseInt(fields[5]) / 10.0) + " m  ·  " + fields[8] + "% battery";
                } catch (NumberFormatException badAltitude) { return; }
                runOnUiThread(() -> { if (session == this) telemetry.setText(label); });
            } else if (fields[0].equals("ACK") && fields.length >= 4 && fields[1].equals("PHONE")) {
                if (fields[2].equals("TAKEOFF") && fields[3].equals("OK")) piloting = true;
                if (!fields[2].equals("STICK")) {
                    String result = fields[2] + " " + fields[3] + (fields.length > 4 ? " " + fields[4] : "");
                    runOnUiThread(() -> { if (session == this) status.setText(result); });
                }
            }
        }
    }

    private final class Stick extends View {
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final boolean yawAndClimb;
        private float x, y;
        private int pointer = -1;

        Stick(Context context, boolean yawAndClimb) {
            super(context);
            this.yawAndClimb = yawAndClimb;
            setContentDescription(yawAndClimb ? "Rotate left or right, climb or descend" : "Horizontal flight joystick");
        }

        private float radius() { return Math.max(1, Math.min(getWidth(), getHeight()) * 0.37f); }

        @Override protected void onDraw(Canvas canvas) {
            float cx = getWidth() / 2f, cy = getHeight() / 2f, r = radius();
            paint.setColor(0xffdeebef);
            canvas.drawCircle(cx, cy, r, paint);
            paint.setColor(isEnabled() ? 0xff135a78 : 0xff6e7e85);
            canvas.drawCircle(cx + x * r, cy + y * r, r * 0.23f, paint);
        }

        @Override public boolean onTouchEvent(MotionEvent event) {
            if (!isEnabled()) return false;
            int action = event.getActionMasked();
            if (action == MotionEvent.ACTION_DOWN) pointer = event.getPointerId(0);
            if (action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_CANCEL
                    || (action == MotionEvent.ACTION_POINTER_UP && event.getPointerId(event.getActionIndex()) == pointer)) {
                center();
                if (action == MotionEvent.ACTION_UP) performClick();
                return true;
            }
            int index = event.findPointerIndex(pointer);
            if (index >= 0) {
                x = (event.getX(index) - getWidth() / 2f) / radius();
                y = (event.getY(index) - getHeight() / 2f) / radius();
                float scale = Math.max(1, (float) Math.hypot(x, y));
                x /= scale;
                y /= scale;
                sendPosition();
                invalidate();
            }
            return true;
        }

        @Override public boolean performClick() { return super.performClick(); }

        void center() {
            pointer = -1;
            x = y = 0;
            sendPosition();
            invalidate();
        }

        private void sendPosition() {
            if (session == null) return;
            String axes = Math.round(x * 100) + "," + Math.round(-y * 100);
            if (yawAndClimb) session.yawClimb = axes;
            else session.axes = axes;
        }
    }
}

package fanmod.streetsofrage.vr;

import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.os.Bundle;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.WindowManager;
import java.io.*;
import java.util.zip.*;

/** The headset part. Unpacks the program the first time, then hands over to Python. */
public class VrActivity extends Activity {
    static { System.loadLibrary("python3.13"); System.loadLibrary("openxr_loader"); System.loadLibrary("sor"); }
    native void start(String app, String home, String libs);
    static native void axis(int i, float v);
    static native void button(int i, int down);
    static native void leave();
    private static boolean started;

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (started) { finish(); System.exit(0); }                 // one game per run: a second start gets a clean slate
        started = true;
        new Thread(() -> {
            try { File app = unpack(); start(app.getPath(), home(this).getPath(), getApplicationInfo().nativeLibraryDir); }
            catch (Exception e) { problem("Could not unpack the game: " + e); }
        }).start();
    }

    /** Where the game file, the saves and the log live: Android/data/fanmod.streetsofrage.vr/files */
    static File home(Activity a) { File f = a.getExternalFilesDir(null); if (f == null) f = a.getFilesDir(); f.mkdirs(); return f; }

    private File unpack() throws Exception {
        PackageInfo p = getPackageManager().getPackageInfo(getPackageName(), 0);
        String name = "app-" + p.versionCode + "-" + p.lastUpdateTime; File to = new File(getFilesDir(), name), half = new File(getFilesDir(), "unpacking");
        if (to.isDirectory()) return to;
        File[] old = getFilesDir().listFiles();
        if (old != null) for (File f : old) if (f.getName().startsWith("app-") || f.equals(half)) wipe(f);
        String root = half.getCanonicalPath() + File.separator; byte[] b = new byte[1 << 16];
        try (ZipInputStream z = new ZipInputStream(new BufferedInputStream(getAssets().open("app.zip"), 1 << 16))) {
            for (ZipEntry e; (e = z.getNextEntry()) != null; ) {
                File f = new File(half, e.getName());
                if (!f.getCanonicalPath().startsWith(root)) throw new IOException("bad name in the package");
                if (e.isDirectory()) { f.mkdirs(); continue; }
                f.getParentFile().mkdirs();
                try (OutputStream o = new FileOutputStream(f)) { for (int n; (n = z.read(b)) > 0; ) o.write(b, 0, n); }
            }
        }
        if (!half.renameTo(to)) throw new IOException("no room?");
        return to;
    }
    private static void wipe(File f) { File[] in = f.listFiles(); if (in != null) for (File g : in) wipe(g); f.delete(); }

    // ---- called from Python
    void pick(String unused) { panel(null); }
    void problem(String text) { panel(text == null || text.isEmpty() ? "Something went wrong." : text); }
    void done(String unused) { runOnUiThread(() -> { finishAndRemoveTask(); System.exit(0); }); }
    private void panel(String text) {
        runOnUiThread(() -> { Intent i = new Intent(this, PanelActivity.class); i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); if (text != null) i.putExtra("problem", text); startActivity(i); });
    }

    @Override protected void onDestroy() { leave(); super.onDestroy(); }

    // ---- a gamepad
    private static final int[] KEYS = {KeyEvent.KEYCODE_BUTTON_A, KeyEvent.KEYCODE_BUTTON_B, KeyEvent.KEYCODE_BUTTON_X, KeyEvent.KEYCODE_BUTTON_Y, KeyEvent.KEYCODE_BUTTON_L1, KeyEvent.KEYCODE_BUTTON_R1,
        KeyEvent.KEYCODE_BUTTON_SELECT, KeyEvent.KEYCODE_BUTTON_START, KeyEvent.KEYCODE_BUTTON_MODE, KeyEvent.KEYCODE_BUTTON_THUMBL, KeyEvent.KEYCODE_BUTTON_THUMBR,
        KeyEvent.KEYCODE_DPAD_UP, KeyEvent.KEYCODE_DPAD_RIGHT, KeyEvent.KEYCODE_DPAD_DOWN, KeyEvent.KEYCODE_DPAD_LEFT};
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        if ((e.getSource() & InputDevice.SOURCE_GAMEPAD) == InputDevice.SOURCE_GAMEPAD)
            for (int i = 0; i < KEYS.length; i++) if (KEYS[i] == e.getKeyCode()) { button(i, e.getAction() == KeyEvent.ACTION_DOWN ? 1 : 0); return true; }
        return super.dispatchKeyEvent(e);
    }
    @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
        if ((e.getSource() & InputDevice.SOURCE_JOYSTICK) != InputDevice.SOURCE_JOYSTICK || e.getAction() != MotionEvent.ACTION_MOVE) return super.dispatchGenericMotionEvent(e);
        axis(0, e.getAxisValue(MotionEvent.AXIS_X)); axis(1, e.getAxisValue(MotionEvent.AXIS_Y)); axis(2, e.getAxisValue(MotionEvent.AXIS_Z)); axis(3, e.getAxisValue(MotionEvent.AXIS_RZ));
        axis(4, 2 * Math.max(e.getAxisValue(MotionEvent.AXIS_LTRIGGER), e.getAxisValue(MotionEvent.AXIS_BRAKE)) - 1); axis(5, 2 * Math.max(e.getAxisValue(MotionEvent.AXIS_RTRIGGER), e.getAxisValue(MotionEvent.AXIS_GAS)) - 1);
        float x = e.getAxisValue(MotionEvent.AXIS_HAT_X), y = e.getAxisValue(MotionEvent.AXIS_HAT_Y);
        button(11, y < -.5f ? 1 : 0); button(12, x > .5f ? 1 : 0); button(13, y > .5f ? 1 : 0); button(14, x < -.5f ? 1 : 0);
        return true;
    }
}

package fanmod.streetsofrage.vr;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.*;
import java.io.*;

/** A flat window over the game: to choose the game file, or to say what went wrong. */
public class PanelActivity extends Activity {
    private TextView text;

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        String problem = getIntent().getStringExtra("problem"); int p = (int) (24 * getResources().getDisplayMetrics().density);
        LinearLayout box = new LinearLayout(this); box.setOrientation(LinearLayout.VERTICAL); box.setGravity(Gravity.CENTER_HORIZONTAL); box.setPadding(p, p, p, p); box.setBackgroundColor(0xFF05060F);
        text = new TextView(this); text.setTextColor(0xFFFFFFFF); text.setTextSize(problem == null ? 20 : 14); text.setTextIsSelectable(problem != null);
        text.setText(problem == null ? getString(R.string.choose) : getString(R.string.sorry) + "\n\n" + problem);
        ScrollView s = new ScrollView(this); s.addView(text); box.addView(s, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1));
        Button b = new Button(this); b.setText(problem == null ? R.string.button : R.string.close); b.setTextSize(20); box.addView(b);
        b.setOnClickListener(v -> { if (problem == null) choose(); else { finishAffinity(); System.exit(0); } });
        setContentView(box);
        if (problem == null && saved == null) choose();
    }

    private void choose() {
        try { startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), 1); }
        catch (Exception e) { text.setText(R.string.by_cable); }
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        if (result != RESULT_OK || data == null || data.getData() == null) return;
        Uri from = data.getData(); File home = VrActivity.home(this), half = new File(home, ".copying"), to = new File(home, "chosen game.md"); long n = 0;
        try (InputStream i = getContentResolver().openInputStream(from); OutputStream o = new FileOutputStream(half)) {
            byte[] b = new byte[1 << 16]; for (int k; (k = i.read(b)) > 0 && n < (16 << 20); n += k) o.write(b, 0, k);
        } catch (Exception e) { half.delete(); text.setText("Could not read that file: " + e.getMessage()); return; }
        to.delete(); half.renameTo(to);                            // Python looks at what is in it, and says so if it is the wrong one
        finishAndRemoveTask();
    }
}

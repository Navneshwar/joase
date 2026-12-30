package app.joase.mobile;

import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONException;
import org.json.JSONObject;

/** Updates JOASE, and only when the learner presses the button. Android checks by itself that the new version has the same signature, and asks before it installs. */
class Update {
    private static final String NEWEST = "https://navneshwar.github.io/joase/latest.json", FILES = "https://github.com/Navneshwar/joase/releases/download/";
    private static volatile String state = "none", note = "";
    private static volatile long done, total;
    private final Context app;
    private final ExecutorService work = Executors.newSingleThreadExecutor();

    Update(Context app) { this.app = app; }

    /** Tells the learner what is wrong, in words that the page shows as they are. */
    private static class Problem extends Exception { Problem(String text) { super(text); } }

    private static void now(String next, String text) { note = text; state = next; }

    String state() {
        try { return new JSONObject().put("state", state).put("done", done).put("total", total).put("note", note).toString(); }
        catch (JSONException e) { return "{\"state\":\"none\"}"; }
    }

    synchronized void begin() {
        if (state.equals("looking") || state.equals("loading")) return;
        now("looking", "");
        work.execute(() -> {
            try { run(); }
            catch (Problem e) { now("broken", e.getMessage()); }
            catch (Exception e) { now("broken", "JOASE could not reach its website. Check your internet and try again."); }
        });
    }

    private void run() throws Exception {
        JSONObject newest = new JSONObject(new String(read(NEWEST), StandardCharsets.UTF_8)), file = newest.getJSONObject("android");
        String[] part = newest.getString("version").split("\\.");
        // The same rule as in mobile/apk.py.
        long code = Integer.parseInt(part[0]) * 10000L + Integer.parseInt(part[1]) * 100L + Integer.parseInt(part[2]);
        if (code <= app.getPackageManager().getPackageInfo(app.getPackageName(), 0).getLongVersionCode()) { now("newest", ""); return; }
        if (!app.getPackageManager().canRequestPackageInstalls()) {
            app.startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + app.getPackageName())).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
            throw new Problem("Android needs your permission first. Allow JOASE to install updates, come back and press the button again.");
        }
        File apk = new File(app.getCacheDir(), "update.apk");
        try {
            download(file.getString("url"), file.getString("sha256"), file.getLong("size"), apk);
            now("installing", "");
            install(apk);
        } finally { apk.delete(); }
    }

    private static HttpURLConnection open(String address) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(address).openConnection();
        c.setConnectTimeout(15_000);
        c.setReadTimeout(30_000);
        c.setUseCaches(false);
        if (c.getResponseCode() != 200) { c.disconnect(); throw new IOException("status " + c.getResponseCode()); }
        return c;
    }

    private static byte[] read(String address) throws IOException {
        HttpURLConnection c = open(address);
        try (InputStream in = c.getInputStream()) {
            ByteArrayOutputStream all = new ByteArrayOutputStream();
            byte[] part = new byte[8192];
            for (int n; (n = in.read(part)) > 0 && all.size() < 1 << 16;) all.write(part, 0, n);
            return all.toByteArray();
        } finally { c.disconnect(); }
    }

    private void download(String address, String sha256, long size, File to) throws Exception {
        if (!address.startsWith(FILES)) throw new Problem("The address of the new version looks wrong, so JOASE did not open it.");
        if (app.getCacheDir().getUsableSpace() < size * 3) throw new Problem("The phone has too little free space for the update.");
        done = 0;
        total = size;
        now("loading", "");
        MessageDigest sum = MessageDigest.getInstance("SHA-256");
        HttpURLConnection c = open(address);
        try (InputStream in = c.getInputStream(); OutputStream out = new FileOutputStream(to)) {
            byte[] part = new byte[1 << 16];
            for (int n; (n = in.read(part)) > 0 && done <= size; done += n) { sum.update(part, 0, n); out.write(part, 0, n); }
        } finally { c.disconnect(); }
        StringBuilder hex = new StringBuilder();
        for (byte b : sum.digest()) hex.append(String.format("%02x", b));
        if (done != size || !sha256.contentEquals(hex)) throw new Problem("The download did not arrive complete, so nothing was changed. Try again.");
    }

    private void install(File apk) throws IOException {
        PackageInstaller installer = app.getPackageManager().getPackageInstaller();
        PackageInstaller.SessionParams what = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
        what.setAppPackageName(app.getPackageName());
        try (PackageInstaller.Session session = installer.openSession(installer.createSession(what))) {
            try (InputStream in = new FileInputStream(apk); OutputStream out = session.openWrite("joase", 0, apk.length())) {
                byte[] part = new byte[1 << 16];
                for (int n; (n = in.read(part)) > 0;) out.write(part, 0, n);
                session.fsync(out);
            }
            // Android writes its answer into this intent, so it must be changeable. Only this app can receive it.
            session.commit(PendingIntent.getBroadcast(app, 0, new Intent(app, Answer.class), PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0)).getIntentSender());
        }
    }

    /** What Android says about the installation. Not exported, so no other app can send anything here. */
    public static class Answer extends BroadcastReceiver {
        @Override public void onReceive(Context c, Intent answer) {
            int status = answer.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
            if (status == PackageInstaller.STATUS_PENDING_USER_ACTION) {
                Intent ask = answer.getParcelableExtra(Intent.EXTRA_INTENT);
                if (ask != null) c.startActivity(ask.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
            } else if (status == PackageInstaller.STATUS_FAILURE_ABORTED) now("broken", "The update was cancelled. Nothing was changed.");
            else if (status != PackageInstaller.STATUS_SUCCESS) now("broken", "Android could not install the new version. Nothing was changed.");
        }
    }
}

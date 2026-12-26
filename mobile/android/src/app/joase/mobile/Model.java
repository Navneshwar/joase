package app.joase.mobile;

import android.app.DownloadManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONException;
import org.json.JSONObject;

/** The AI on the phone: one download, checked against a known fingerprint, then llama.cpp as a child process that only this app can talk to. */
class Model {
    // One fixed version of one file. Another file, even under the same name, is refused.
    private static final String FILE = "qwen2.5-coder-1.5b-instruct-q4_k_m.gguf";
    private static final String FROM = "https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/f86cb2c1fa58255f8052cc32aeede1b7482d4361/" + FILE;
    private static final long SIZE = 1117320768L;
    private static final String SHA256 = "cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046";

    interface Tell { void done(boolean ok, String text); }

    private final Context app;
    private final SharedPreferences kept;
    private final DownloadManager downloads;
    private final ExecutorService asking = Executors.newSingleThreadExecutor(), checking = Executors.newSingleThreadExecutor();
    private volatile boolean busy;
    private volatile Process server;
    private int port;
    private String key;

    Model(Context app) {
        this.app = app;
        kept = app.getSharedPreferences("model", Context.MODE_PRIVATE);
        downloads = app.getSystemService(DownloadManager.class);
    }

    /** The manager can only write here. Before every use the file is compared with what was checked. */
    private File file() { return new File(app.getExternalFilesDir(null), FILE); }
    private String mark() { return SHA256 + file().length() + ":" + file().lastModified(); }
    private boolean ready() { return file().length() == SIZE && mark().equals(kept.getString("checked", "")); }

    synchronized String state() {
        String state = "none", note = "";
        long done = 0, id = kept.getLong("download", -1);
        if (ready()) state = "ready";
        else if (busy) state = "checking";
        else if (id >= 0) {
            try (Cursor c = downloads.query(new DownloadManager.Query().setFilterById(id))) {
                if (c == null || !c.moveToFirst()) { forget(); state = "none"; }
                else {
                    int status = c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_STATUS)), why = c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_REASON));
                    done = Math.max(0, c.getLong(c.getColumnIndexOrThrow(DownloadManager.COLUMN_BYTES_DOWNLOADED_SO_FAR)));
                    if (status == DownloadManager.STATUS_SUCCESSFUL) { state = "checking"; check(); }
                    else if (status == DownloadManager.STATUS_FAILED) { state = "broken"; note = why == DownloadManager.ERROR_INSUFFICIENT_SPACE ? "The phone has too little free space for the AI." : "The download stopped. Check your internet and try again."; }
                    else { state = "loading"; if (status == DownloadManager.STATUS_PAUSED) note = "Waiting for the internet. It goes on by itself."; }
                }
            }
        } else if (kept.getBoolean("wrong", false)) { state = "broken"; note = "The file did not arrive complete, so JOASE deleted it."; }
        File folder = app.getExternalFilesDir(null);
        try { return new JSONObject().put("state", state).put("done", done).put("total", SIZE).put("name", "Qwen2.5-Coder 1.5B").put("free", folder == null ? 0 : folder.getUsableSpace()).put("note", note).toString(); }
        catch (JSONException e) { return "{\"state\":\"none\"}"; }
    }

    private void forget() { kept.edit().remove("download").apply(); }

    synchronized void fetch() {
        if (ready() || busy) return;
        drop();
        long id = downloads.enqueue(new DownloadManager.Request(Uri.parse(FROM)).setTitle("The AI for JOASE").setDestinationInExternalFilesDir(app, null, FILE)
            .setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE));
        kept.edit().putLong("download", id).apply();
    }

    synchronized void drop() {
        stop();
        long id = kept.getLong("download", -1);
        if (id >= 0) downloads.remove(id);
        kept.edit().clear().apply();
        file().delete();
    }

    private boolean genuine() {
        try (InputStream in = new FileInputStream(file())) {
            MessageDigest sum = MessageDigest.getInstance("SHA-256");
            byte[] part = new byte[1 << 20];
            for (int n; (n = in.read(part)) > 0;) sum.update(part, 0, n);
            StringBuilder hex = new StringBuilder();
            for (byte b : sum.digest()) hex.append(String.format("%02x", b));
            return SHA256.contentEquals(hex);
        } catch (Exception e) { return false; }
    }

    private void check() {
        if (busy) return;
        busy = true;
        checking.execute(() -> {
            boolean good = genuine();
            synchronized (this) {
                if (good) kept.edit().remove("download").remove("wrong").putString("checked", mark()).apply();
                else { file().delete(); kept.edit().clear().putBoolean("wrong", true).apply(); }
                busy = false;
            }
        });
    }

    /** One question after the other: the phone has one processor for all of them. */
    void ask(String body, Tell tell) {
        asking.execute(() -> {
            try {
                begin();
                tell.done(true, call("/v1/chat/completions", body, 180_000));
            } catch (Exception e) { tell.done(false, "The AI did not answer."); }
        });
    }

    private void begin() throws Exception {
        if (server != null && server.isAlive()) return;
        // On Android 10 other apps can still write into this folder, so there the whole file is read again before every start.
        if (!ready() || (Build.VERSION.SDK_INT < 30 && !genuine())) throw new IOException("no model");
        try (ServerSocket free = new ServerSocket(0, 1, InetAddress.getByName("127.0.0.1"))) { port = free.getLocalPort(); }
        // Other apps can see the port. Without this key they get no answer.
        byte[] random = new byte[32];
        new SecureRandom().nextBytes(random);
        StringBuilder hex = new StringBuilder();
        for (byte b : random) hex.append(String.format("%02x", b));
        key = hex.toString();
        String libs = app.getApplicationInfo().nativeLibraryDir;
        int threads = Math.max(2, Math.min(4, Runtime.getRuntime().availableProcessors() / 2));
        ProcessBuilder p = new ProcessBuilder(libs + "/libllama-server.so", "-m", file().getPath(), "--host", "127.0.0.1", "--port", String.valueOf(port),
            "-c", "4096", "-np", "1", "-t", String.valueOf(threads), "--no-webui", "--no-slots", "--offline", "--no-warmup", "--cache-ram", "0", "--sleep-idle-seconds", "300");
        p.environment().put("LD_LIBRARY_PATH", libs);
        p.environment().put("LLAMA_API_KEY", key);
        p.environment().put("HOME", app.getCacheDir().getPath());
        p.directory(app.getCacheDir()).redirectErrorStream(true);
        Process mine = server = p.start();
        Thread drain = new Thread(() -> { try (BufferedReader r = new BufferedReader(new InputStreamReader(mine.getInputStream()))) { for (String l; (l = r.readLine()) != null;) if (l.contains("error")) android.util.Log.w("joase", l); } catch (IOException ignored) { } });
        drain.setDaemon(true);
        drain.start();
        for (int i = 0; i < 240 && mine.isAlive(); i++) {
            try { call("/health", null, 2000); return; } catch (IOException e) { Thread.sleep(500); }
        }
        stop();
        throw new IOException("The model did not start.");
    }

    private String call(String path, String body, int wait) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL("http://127.0.0.1:" + port + path).openConnection(java.net.Proxy.NO_PROXY);
        try {
            c.setConnectTimeout(2000);
            c.setReadTimeout(wait);
            c.setRequestProperty("Authorization", "Bearer " + key);
            if (body != null) {
                c.setDoOutput(true);
                c.setRequestProperty("Content-Type", "application/json");
                c.getOutputStream().write(body.getBytes(StandardCharsets.UTF_8));
            }
            if (c.getResponseCode() != 200) throw new IOException("status " + c.getResponseCode());
            java.io.ByteArrayOutputStream all = new java.io.ByteArrayOutputStream();
            byte[] part = new byte[8192];
            try (InputStream in = c.getInputStream()) { for (int n; (n = in.read(part)) > 0 && all.size() < 1 << 20;) all.write(part, 0, n); }
            return new String(all.toByteArray(), StandardCharsets.UTF_8);
        } finally { c.disconnect(); }
    }

    void stop() { Process p = server; server = null; if (p != null) p.destroyForcibly(); }
}

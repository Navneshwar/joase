package app.joase.mobile;

import android.app.Activity;
import android.content.ContentValues;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.speech.tts.TextToSpeech;
import android.view.View;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ServiceWorkerClient;
import android.webkit.ServiceWorkerController;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import org.json.JSONObject;

/** The window of JOASE. Everything the page asks for comes out of the app itself, and nothing from the internet can enter it. */
public class MainActivity extends Activity {
    /** An address that Android keeps free for pages inside of apps. It never leaves the phone. */
    static final String HOST = "appassets.androidplatform.net";
    static final String RULES = "default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; worker-src 'self'; img-src 'self' data: blob:; "
        + "font-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-src 'none'; form-action 'none'";
    private WebView web;
    private Model model;
    private Update update;
    private TextToSpeech voice;
    private boolean canSpeak;
    private ValueCallback<Uri[]> chosen;

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        model = new Model(getApplicationContext());
        update = new Update(getApplicationContext());
        ServiceWorkerController.getInstance().setServiceWorkerClient(new ServiceWorkerClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebResourceRequest r) { return serve(r); }
        });
        build();
    }

    private void build() {
        // Only a test build can be inspected from a computer.
        WebView.setWebContentsDebuggingEnabled((getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        s.setSafeBrowsingEnabled(false); // it asks Google about pages, and there are none
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.addJavascriptInterface(new Bridge(), "JoaseShell");
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return serve(r); }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !HOST.equals(r.getUrl().getHost()); }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
                // The phone ran out of memory. Everything typed is saved, so begin again without the model.
                model.stop();
                v.destroy();
                build();
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> tell, FileChooserParams p) {
                if (chosen != null) chosen.onReceiveValue(null);
                chosen = tell;
                try { startActivityForResult(new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), 1); }
                catch (RuntimeException e) { chosen = null; tell.onReceiveValue(null); }
                return true;
            }
        });
        setContentView(web);
        web.loadUrl("https://" + HOST + "/index.html");
    }

    @Override protected void onActivityResult(int code, int result, Intent data) {
        if (chosen == null) return;
        chosen.onReceiveValue(result == RESULT_OK && data != null && data.getData() != null ? new Uri[] { data.getData() } : null);
        chosen = null;
    }

    private static final Map<String, String> TYPES = new HashMap<>();
    static {
        String[] all = { "html", "text/html", "js", "text/javascript", "mjs", "text/javascript", "css", "text/css", "wasm", "application/wasm", "json", "application/json",
            "svg", "image/svg+xml", "png", "image/png", "woff2", "font/woff2", "zip", "application/zip", "webmanifest", "application/manifest+json" };
        for (int i = 0; i < all.length; i += 2) TYPES.put(all[i], all[i + 1]);
    }

    private WebResourceResponse serve(WebResourceRequest r) {
        Uri u = r.getUrl();
        String path = u.getPath() == null || u.getPath().equals("/") ? "/index.html" : u.getPath(), type = TYPES.get(path.substring(path.lastIndexOf('.') + 1));
        Map<String, String> head = new HashMap<>();
        head.put("Content-Security-Policy", RULES);
        head.put("X-Content-Type-Options", "nosniff");
        head.put("Cache-Control", "no-cache");
        if ("https".equals(u.getScheme()) && HOST.equals(u.getHost()) && type != null && !path.contains("..")) {
            try { return new WebResourceResponse(type, type.startsWith("text/") ? "utf-8" : null, 200, "OK", head, getAssets().open("web" + path)); } catch (IOException ignored) { }
        }
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", head, new ByteArrayInputStream(new byte[0]));
    }

    private void js(String code) { runOnUiThread(() -> { if (web != null) web.evaluateJavascript(code, null); }); }

    @Override public void onBackPressed() {
        web.evaluateJavascript("window.joaseBack ? joaseBack() : false", did -> {
            if ("true".equals(did)) return;
            if (web.canGoBack()) web.goBack(); else moveTaskToBack(true);
        });
    }

    @Override protected void onPause() { super.onPause(); js("window.joasePause && joasePause()"); if (voice != null) voice.stop(); }
    @Override protected void onDestroy() { model.stop(); if (voice != null) voice.shutdown(); web.destroy(); super.onDestroy(); }

    /** What the page may ask of the phone. Android calls these on a thread of its own. */
    private class Bridge {
        @JavascriptInterface public String model() { return model.state(); }
        @JavascriptInterface public void fetchModel() { model.fetch(); }
        @JavascriptInterface public void dropModel() { model.drop(); }
        @JavascriptInterface public void update() { update.begin(); }
        @JavascriptInterface public String updateState() { return update.state(); }
        @JavascriptInterface public void ask(int id, String body) { model.ask(body, (ok, text) -> js("joaseAnswer(" + id + "," + ok + "," + JSONObject.quote(text) + ")")); }

        @JavascriptInterface public void save(String name, String type, String text) {
            String safe = name.replaceAll("[^A-Za-z0-9._-]", "-");
            ContentValues v = new ContentValues();
            v.put(MediaStore.Downloads.DISPLAY_NAME, safe);
            v.put(MediaStore.Downloads.MIME_TYPE, type);
            v.put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
            String said = safe + " is in your Downloads.";
            try {
                Uri to = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                try (OutputStream out = getContentResolver().openOutputStream(to)) { out.write(text.getBytes(StandardCharsets.UTF_8)); }
            } catch (IOException | RuntimeException e) { said = "The file could not be saved. Is the storage full?"; }
            String shown = said;
            runOnUiThread(() -> Toast.makeText(MainActivity.this, shown, Toast.LENGTH_LONG).show());
        }

        @JavascriptInterface public void open(String url) {
            Uri u = Uri.parse(url);
            if (!"https".equals(u.getScheme())) return;
            try { startActivity(new Intent(Intent.ACTION_VIEW, u).addCategory(Intent.CATEGORY_BROWSABLE)); } catch (RuntimeException ignored) { }
        }

        @JavascriptInterface public void speak(String text) {
            runOnUiThread(() -> {
                if (voice != null && canSpeak) { say(text); return; }
                if (voice == null) voice = new TextToSpeech(MainActivity.this, ok -> { canSpeak = ok == TextToSpeech.SUCCESS; if (canSpeak) { voice.setLanguage(new Locale("en", "IN")); say(text); } });
            });
        }
        private void say(String text) { voice.setPitch(0.8f); voice.speak(text.substring(0, Math.min(text.length(), 3000)), TextToSpeech.QUEUE_FLUSH, null, "joase"); }
        @JavascriptInterface public void hush() { runOnUiThread(() -> { if (voice != null) voice.stop(); }); }

        @JavascriptInterface public void color(String back, String bar) {
            runOnUiThread(() -> {
                try {
                    int top = Color.parseColor(back), low = Color.parseColor(bar.isEmpty() ? back : bar);
                    getWindow().setStatusBarColor(top);
                    getWindow().setNavigationBarColor(low);
                    getWindow().getDecorView().setSystemUiVisibility((Color.luminance(top) > 0.4 ? View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR : 0) | (Color.luminance(low) > 0.4 ? View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR : 0));
                } catch (IllegalArgumentException ignored) { }
            });
        }
    }
}

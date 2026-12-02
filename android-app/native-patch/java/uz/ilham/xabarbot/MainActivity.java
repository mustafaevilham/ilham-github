package uz.ilham.xabarbot;

import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    // Must match capacitor.config.json's server.url.
    private static final String BASE_URL = "https://xabarbot.onrender.com";
    private static final String BASE_HOST = Uri.parse(BASE_URL).getHost();

    @Override
    public void onCreate(Bundle savedInstanceState) {
        // Plugin registration must happen before super.onCreate() (Capacitor requirement).
        registerPlugin(GpsBackgroundPlugin.class);
        super.onCreate(savedInstanceState);
        // The bridge/WebView exist only after super.onCreate(), so navigate after it.
        handleTargetPathIntent(getIntent());
    }

    @Override
    public void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        handleTargetPathIntent(intent);
    }

    // Two ways this app gets told to open a specific page instead of just
    // coming to the foreground:
    //   1. The tracking notification's PendingIntent sets a "target_path"
    //      extra (e.g. the employee message panel).
    //   2. The employee taps their https://.../consent/<token> link (SMS,
    //      Telegram, ...) and the OS routes it here via the deep-link
    //      intent-filter (AndroidManifest, applied by native-patch/apply.py) —
    //      this is what lets the consent/tracking page detect it's running
    //      inside the native app and hand off to the real background
    //      service + system notification, instead of showing the
    //      page-must-stay-open browser fallback.
    private void handleTargetPathIntent(Intent intent) {
        if (intent == null) return;
        String path = intent.getStringExtra("target_path");
        if (path == null || path.isEmpty()) {
            Uri data = intent.getData();
            if (data != null && BASE_HOST.equals(data.getHost())) {
                String query = data.getQuery();
                path = data.getPath() + (query != null ? "?" + query : "");
            }
        }
        if (path == null || path.isEmpty()) return;
        if (getBridge() != null && getBridge().getWebView() != null) {
            getBridge().getWebView().loadUrl(BASE_URL + path);
        }
    }
}

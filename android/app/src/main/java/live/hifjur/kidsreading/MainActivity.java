package live.hifjur.kidsreading;

import android.annotation.SuppressLint;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

import androidx.appcompat.app.AppCompatActivity;

/**
 * Hifjur Kids Reading — WebView shell.
 *
 * Loads the bundled kids learning app from local assets
 * (file:///android_asset/index.html) with its 363 Bengali voice
 * MP3s (assets/audio/). Fully offline: no website, no internet,
 * no permissions needed.
 *
 * Polish (per Hafiz's quality bar):
 * - The activity window background is the warm app gradient
 *   (themes.xml -> splash_background), so the WebView NEVER shows
 *   a blank white flash while loading.
 * - A splash overlay (book icon + app name + spinner) sits over
 *   the WebView and fades out once the page has finished loading
 *   (with a safety timeout so it can never stick forever).
 * - The WebView background is the app's cream colour (#FFF7E6),
 *   matching index.html's body, so there is no colour flash
 *   between splash and content.
 * - Hardware acceleration on, wide viewport, zoom controls off
 *   (clean, kid-friendly, no clutter), media playback without a
 *   user gesture so taps play audio instantly.
 * - Classic file:// loading: setAllowFileAccessFromFileURLs +
 *   setAllowUniversalAccessFromFileURLs, same proven pattern as
 *   the Hifjur Messenger / Live Chat shells.
 */
public class MainActivity extends AppCompatActivity {

    private static final String HOME_URL = "file:///android_asset/index.html";
    private static final long SPLASH_MAX_WAIT_MS = 8000;

    private WebView webView;
    private View splash;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private boolean splashHidden = false;

    private final Runnable hideSplashFallback = this::hideSplash;

    private void hideSplash() {
        if (splashHidden) return;
        splashHidden = true;
        handler.removeCallbacks(hideSplashFallback);
        if (splash == null) return;
        splash.animate()
                .alpha(0f)
                .setDuration(350)
                .withEndAction(() -> {
                    if (splash != null) splash.setVisibility(View.GONE);
                })
                .start();
    }

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        webView = findViewById(R.id.webview);
        splash = findViewById(R.id.splash);

        // Cream background behind the WebView = index.html body colour.
        webView.setBackgroundColor(0xFFFFF7E6);

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(true);
        // file:// page + local audio: file access from file URLs must
        // be allowed explicitly, or the WebView can refuse local
        // resources on some devices. Both switches set, as in the
        // proven Messenger shell.
        settings.setAllowFileAccessFromFileURLs(true);
        settings.setAllowUniversalAccessFromFileURLs(true);
        // Taps play audio instantly; no gesture gate on media.
        settings.setMediaPlaybackRequiresUserGesture(false);
        // Clean, kid-friendly viewport: page fits the screen width,
        // no zoom controls cluttering the UI.
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        settings.setSupportZoom(false);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);
        settings.setTextZoom(100);

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                hideSplash();
            }
        });

        if (savedInstanceState == null) {
            webView.loadUrl(HOME_URL);
        } else {
            // Restored (e.g. rotation): page is already there.
            hideSplash();
        }
        // Safety: never leave the splash up forever.
        handler.postDelayed(hideSplashFallback, SPLASH_MAX_WAIT_MS);
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onDestroy() {
        handler.removeCallbacks(hideSplashFallback);
        if (webView != null) {
            ((FrameLayout) webView.getParent()).removeView(webView);
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}

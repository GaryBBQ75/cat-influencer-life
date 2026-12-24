package com.garylegrill.catinfluencerlife;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.net.http.SslError;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.SslErrorHandler;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import java.io.IOException;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

/** Le jeu en plein écran. En ligne : la dernière version du site. Sans connexion : la copie embarquée, avec les mêmes parties. */
public class JeuActivity extends Activity {
    private static final String HOTE = "cat.garylegrill.com";
    private static final String ADRESSE = "https://" + HOTE + "/";
    private static final int GARDER = 1, REMETTRE = 2;

    private WebView vue;
    private volatile boolean secours = false;
    private boolean affiche = false;
    private String copie;
    private ValueCallback<Uri[]> choix;

    @Override
    protected void onCreate(Bundle etat) {
        super.onCreate(etat);
        if (Build.VERSION.SDK_INT >= 28) {
            WindowManager.LayoutParams p = getWindow().getAttributes();
            p.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            getWindow().setAttributes(p);
        }
        vue = new WebView(this);
        vue.setBackgroundColor(getColor(R.color.fond));
        setContentView(vue);
        WebSettings r = vue.getSettings();
        r.setJavaScriptEnabled(true);
        r.setDomStorageEnabled(true);
        r.setAllowFileAccess(false);
        r.setAllowContentAccess(true); // pour lire la copie choisie par le joueur
        r.setTextZoom(100);
        vue.addJavascriptInterface(new Pont(), "AppAndroid");
        vue.setWebViewClient(new Client());
        vue.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> retour, FileChooserParams params) {
                if (choix != null) choix.onReceiveValue(null);
                choix = retour;
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
                try {
                    startActivityForResult(i, REMETTRE);
                } catch (ActivityNotFoundException e) {
                    choix = null;
                    return false;
                }
                return true;
            }
        });
        vue.loadUrl(ADRESSE);
        vue.postDelayed(() -> { if (!affiche) passerEnSecours(); }, 12000); // réseau trop lent
    }

    private class Client extends WebViewClient {
        @Override
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest q) {
            return !HOTE.equals(q.getUrl().getHost()); // on ne sort jamais du jeu
        }

        @Override
        public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest q) {
            if (!secours || !HOTE.equals(q.getUrl().getHost())) return null;
            String c = q.getUrl().getPath();
            c = c == null || c.equals("/") ? "index.html" : c.substring(1);
            try {
                return new WebResourceResponse(type(c), "utf-8", getAssets().open(c));
            } catch (IOException e) {
                return new WebResourceResponse("text/plain", "utf-8", 404, "Absent", null, null);
            }
        }

        @Override
        public void onReceivedError(WebView v, WebResourceRequest q, WebResourceError e) {
            if (q.isForMainFrame()) passerEnSecours();
        }

        @Override
        public void onReceivedSslError(WebView v, SslErrorHandler h, SslError e) {
            h.cancel(); // adresse mal sécurisée : jamais ouverte, on joue sur la copie embarquée
            passerEnSecours();
        }

        @Override
        public void onPageCommitVisible(WebView v, String u) {
            affiche = true;
        }

        @Override
        public void onReceivedHttpError(WebView v, WebResourceRequest q, WebResourceResponse e) {
            if (q.isForMainFrame()) passerEnSecours();
        }
    }

    private void passerEnSecours() {
        if (secours || isDestroyed()) return;
        secours = true;
        vue.post(() -> vue.loadUrl(ADRESSE));
    }

    private static String type(String c) {
        if (c.endsWith(".html")) return "text/html";
        if (c.endsWith(".js")) return "text/javascript";
        if (c.endsWith(".png")) return "image/png";
        if (c.endsWith(".woff2")) return "font/woff2";
        if (c.endsWith(".webmanifest")) return "application/manifest+json";
        return "application/octet-stream";
    }

    /** Bouton « Garder une copie » : le joueur choisit où ranger le fichier (téléphone, Drive…). */
    private class Pont {
        @JavascriptInterface
        public void enregistrer(String nom, String texte) {
            runOnUiThread(() -> {
                copie = texte;
                Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                        .setType("application/json").putExtra(Intent.EXTRA_TITLE, nom);
                try {
                    startActivityForResult(i, GARDER);
                } catch (ActivityNotFoundException e) {
                    dire("Impossible d'enregistrer sur cet appareil.");
                }
            });
        }
    }

    @Override
    protected void onActivityResult(int quoi, int ok, Intent d) {
        super.onActivityResult(quoi, ok, d);
        Uri u = ok == RESULT_OK && d != null ? d.getData() : null;
        if (quoi == REMETTRE && choix != null) {
            choix.onReceiveValue(u == null ? null : new Uri[]{u});
            choix = null;
        } else if (quoi == GARDER && u != null && copie != null) {
            try (OutputStream s = getContentResolver().openOutputStream(u)) {
                if (s == null) throw new IOException();
                s.write(copie.getBytes(StandardCharsets.UTF_8));
                dire("Copie gardée !");
            } catch (IOException e) {
                dire("La copie n'a pas pu être enregistrée.");
            }
            copie = null;
        }
    }

    private void dire(String t) {
        Toast.makeText(this, t, Toast.LENGTH_LONG).show();
    }

    @Override
    public void onWindowFocusChanged(boolean la) {
        super.onWindowFocusChanged(la);
        if (la) getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    @Override
    protected void onPause() {
        super.onPause();
        // on sauve la partie avant de mettre le jeu en pause
        vue.evaluateJavascript("try{document.getElementById('home').hidden&&jeu.save()}catch(e){}", r -> {
            if (!hasWindowFocus()) vue.onPause();
        });
    }

    @Override
    protected void onResume() {
        super.onResume();
        vue.onResume();
    }

    @Override
    public void onBackPressed() {
        moveTaskToBack(true);
    }

    @Override
    protected void onDestroy() {
        vue.destroy();
        super.onDestroy();
    }
}

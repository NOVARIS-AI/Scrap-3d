package com.novaris.scrap3d;

import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.Toast;

import org.libsdl.app.SDLActivity;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;

/**
 * Scrap 3D Android host.
 *
 * SDL owns the native lifecycle, input dispatch and surface bridge. The small
 * Android toolbar uses the Storage Access Framework; it requests access only
 * to the document explicitly selected by the user.
 */
public final class Scrap3DActivity extends SDLActivity {
    private static final int REQUEST_OPEN_DOCUMENT = 0x5101;
    private static final int REQUEST_CREATE_DOCUMENT = 0x5102;

    private Uri pendingSaveUri;

    @Override
    protected String[] getLibraries() {
        return new String[] { "SDL3", "main" };
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        addDocumentToolbar();
        FrameLayout root = findViewById(android.R.id.content);
        if (root != null) {
            Scrap3DMobileWorkspace.attach(this, root, this::resetGestureDemo);
        }
    }

    private void resetGestureDemo() {
        nativeResetGestureState();
        Toast.makeText(this, "Gesture demo reset.", Toast.LENGTH_SHORT).show();
    }

    private void addDocumentToolbar() {
        FrameLayout root = findViewById(android.R.id.content);
        if (root == null) {
            return;
        }

        LinearLayout toolbar = new LinearLayout(this);
        toolbar.setOrientation(LinearLayout.HORIZONTAL);
        toolbar.setGravity(Gravity.CENTER);
        toolbar.setPadding(dp(6), dp(4), dp(6), dp(4));
        toolbar.setBackgroundColor(0xCC111827);

        Button open = new Button(this);
        open.setText("Open");
        open.setOnClickListener(view -> openDocument());

        Button save = new Button(this);
        save.setText("Save As");
        save.setOnClickListener(view -> createDocument());

        toolbar.addView(open, new LinearLayout.LayoutParams(dp(104), dp(48)));
        toolbar.addView(save, new LinearLayout.LayoutParams(dp(112), dp(48)));

        FrameLayout.LayoutParams params = new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.WRAP_CONTENT,
                FrameLayout.LayoutParams.WRAP_CONTENT,
                Gravity.TOP | Gravity.CENTER_HORIZONTAL);
        params.topMargin = dp(8);
        root.addView(toolbar, params);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private void openDocument() {
        Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("*/*");
        intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION |
                Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
        startActivityForResult(intent, REQUEST_OPEN_DOCUMENT);
    }

    private void createDocument() {
        Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("application/octet-stream");
        intent.putExtra(Intent.EXTRA_TITLE, "Untitled.blend");
        intent.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION |
                Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
        startActivityForResult(intent, REQUEST_CREATE_DOCUMENT);
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (resultCode != RESULT_OK || data == null || data.getData() == null) {
            return;
        }

        Uri uri = data.getData();
        int granted = data.getFlags() &
                (Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
        try {
            if ((granted & (Intent.FLAG_GRANT_READ_URI_PERMISSION |
                    Intent.FLAG_GRANT_WRITE_URI_PERMISSION)) != 0) {
                getContentResolver().takePersistableUriPermission(uri, granted);
            }

            if (requestCode == REQUEST_OPEN_DOCUMENT) {
                File cachedCopy = copySelectedDocumentToCache(uri);
                nativeOnDocumentSelected(cachedCopy.getAbsolutePath(), false);
                Toast.makeText(this, "Document selected for the Blender loader integration.",
                        Toast.LENGTH_LONG).show();
            }
            else if (requestCode == REQUEST_CREATE_DOCUMENT) {
                pendingSaveUri = uri;
                nativeOnDocumentSelected(uri.toString(), true);
                Toast.makeText(this, "Save destination selected. The Blender file writer is not connected yet.",
                        Toast.LENGTH_LONG).show();
            }
        }
        catch (Exception exception) {
            Toast.makeText(this, "Could not access that document: " + exception.getMessage(),
                    Toast.LENGTH_LONG).show();
        }
    }

    private File copySelectedDocumentToCache(Uri uri) throws Exception {
        File target = File.createTempFile("scrap3d-open-", ".blend", getCacheDir());
        try (InputStream input = getContentResolver().openInputStream(uri);
             OutputStream output = new FileOutputStream(target)) {
            if (input == null) {
                throw new IllegalStateException("The selected document could not be opened.");
            }
            byte[] buffer = new byte[16 * 1024];
            int count;
            while ((count = input.read(buffer)) != -1) {
                output.write(buffer, 0, count);
            }
        }
        return target;
    }

    /**
     * Called by the future Blender save adapter after it has written a local
     * .blend file. The selected SAF destination is never treated as a raw path.
     */
    public void exportDocument(String localFilePath) {
        if (pendingSaveUri == null) {
            Toast.makeText(this, "Choose Save As first.", Toast.LENGTH_SHORT).show();
            return;
        }
        try (InputStream input = new java.io.FileInputStream(localFilePath);
             OutputStream output = getContentResolver().openOutputStream(pendingSaveUri, "wt")) {
            if (output == null) {
                throw new IllegalStateException("The selected destination is not writable.");
            }
            byte[] buffer = new byte[16 * 1024];
            int count;
            while ((count = input.read(buffer)) != -1) {
                output.write(buffer, 0, count);
            }
            Toast.makeText(this, "Document exported.", Toast.LENGTH_SHORT).show();
        }
        catch (Exception exception) {
            Toast.makeText(this, "Export failed: " + exception.getMessage(),
                    Toast.LENGTH_LONG).show();
        }
    }

    private static native void nativeOnDocumentSelected(String value, boolean saveDestination);
    private static native void nativeResetGestureState();
}

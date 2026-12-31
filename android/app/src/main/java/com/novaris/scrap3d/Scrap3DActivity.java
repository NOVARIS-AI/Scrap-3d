package com.novaris.scrap3d;

import org.libsdl.app.SDLActivity;

/**
 * Scrap 3D Android host.
 *
 * SDL owns the Android lifecycle, input dispatch, and native surface bridge.
 * Keep this Activity thin; do not fork or copy SDLActivity itself.
 */
public final class Scrap3DActivity extends SDLActivity {
    @Override
    protected String[] getLibraries() {
        return new String[] { "SDL3", "main" };
    }
}

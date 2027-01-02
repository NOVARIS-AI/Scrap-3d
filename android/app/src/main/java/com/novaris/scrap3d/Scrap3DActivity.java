package com.novaris.scrap3d;

import org.libsdl.app.SDLActivity;

/**
 * Thin Android platform entry point.
 *
 * The visible application UI must remain Blender's existing UI from the
 * fork. This Activity only supplies SDL's Android lifecycle, input and
 * native-surface bridge; it must not add a second toolbar or workspace.
 */
public final class Scrap3DActivity extends SDLActivity {
    @Override
    protected String[] getLibraries() {
        return new String[] { "SDL3", "main" };
    }
}

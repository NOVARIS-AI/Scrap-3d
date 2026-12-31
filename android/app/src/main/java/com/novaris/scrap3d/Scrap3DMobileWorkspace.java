package com.novaris.scrap3d;

import android.app.Activity;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;

/**
 * Touch-first Android workspace chrome.
 *
 * This is deliberately a host-level UI layer. It does not pretend to provide
 * Blender tools until the Blender engine and real viewport are linked.
 */
final class Scrap3DMobileWorkspace {
    private static final String PREFS = "scrap3d_mobile_workspace";
    private static final String KEY_COLLAPSED = "guide_collapsed";

    private Scrap3DMobileWorkspace() {}

    static void attach(Activity activity, FrameLayout root, Runnable resetGestureDemo) {
        SharedPreferences prefs = activity.getSharedPreferences(PREFS, Activity.MODE_PRIVATE);
        LinearLayout panel = new LinearLayout(activity);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(activity, 12), dp(activity, 8), dp(activity, 12), dp(activity, 10));
        panel.setBackgroundColor(0xE6192435);
        panel.setElevation(dp(activity, 10));

        LinearLayout header = new LinearLayout(activity);
        header.setGravity(Gravity.CENTER_VERTICAL);
        header.setOrientation(LinearLayout.HORIZONTAL);

        TextView title = text(activity, "SCRAP 3D  •  MOBILE WORKSPACE", 13, true);
        header.addView(title, new LinearLayout.LayoutParams(0, dp(activity, 44), 1));

        Button collapse = button(activity, prefs.getBoolean(KEY_COLLAPSED, false) ? "Show" : "Hide");
        collapse.setContentDescription("Show or hide mobile workspace guide");
        header.addView(collapse, new LinearLayout.LayoutParams(dp(activity, 88), dp(activity, 48)));
        panel.addView(header);

        LinearLayout guide = new LinearLayout(activity);
        guide.setOrientation(LinearLayout.VERTICAL);

        TextView gestures = text(activity,
                "1 finger  •  Orbit       2 fingers  •  Pan       Pinch  •  Zoom",
                14, true);
        gestures.setPadding(0, dp(activity, 4), 0, dp(activity, 8));
        guide.addView(gestures);

        TextView boundary = text(activity,
                "Preview host only — Blender viewport, scene tools and .blend loading are not connected yet.",
                12, false);
        boundary.setTextColor(0xFFFFD28A);
        boundary.setPadding(0, 0, 0, dp(activity, 6));
        guide.addView(boundary);

        Button reset = button(activity, "Reset gesture demo");
        reset.setOnClickListener(view -> resetGestureDemo.run());
        guide.addView(reset, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(activity, 50)));

        panel.addView(guide);
        if (prefs.getBoolean(KEY_COLLAPSED, false)) {
            guide.setVisibility(View.GONE);
        }

        collapse.setOnClickListener(view -> {
            boolean nowCollapsed = guide.getVisibility() != View.GONE;
            guide.setVisibility(nowCollapsed ? View.GONE : View.VISIBLE);
            collapse.setText(nowCollapsed ? "Show" : "Hide");
            prefs.edit().putBoolean(KEY_COLLAPSED, nowCollapsed).apply();
        });

        FrameLayout.LayoutParams params = new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.WRAP_CONTENT,
                Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL);
        params.leftMargin = dp(activity, 10);
        params.rightMargin = dp(activity, 10);
        params.bottomMargin = dp(activity, 10);
        root.addView(panel, params);
    }

    private static TextView text(Activity activity, String value, int size, boolean bold) {
        TextView view = new TextView(activity);
        view.setText(value);
        view.setTextColor(Color.WHITE);
        view.setTextSize(size);
        if (bold) view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        view.setGravity(Gravity.CENTER_VERTICAL);
        return view;
    }

    private static Button button(Activity activity, String value) {
        Button button = new Button(activity);
        button.setText(value);
        button.setTextSize(13);
        button.setAllCaps(false);
        button.setMinHeight(dp(activity, 48));
        return button;
    }

    private static int dp(Activity activity, int value) {
        return Math.round(value * activity.getResources().getDisplayMetrics().density);
    }
}

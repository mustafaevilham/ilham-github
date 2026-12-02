package uz.ilham.xabarbot;

import android.content.Intent;
import android.os.Build;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;

// Bridges the web page (consent-tracking.ejs) to a foreground Android
// service that keeps reporting GPS location while the app is backgrounded or
// the screen is off. The service always shows a persistent notification, so
// the employee can see tracking is active even when not looking at the page —
// this is what makes "no need to keep the page open" still consent-visible.
@CapacitorPlugin(
    name = "GpsBackground",
    permissions = {
        @Permission(
            alias = "location",
            strings = {
                android.Manifest.permission.ACCESS_FINE_LOCATION,
                android.Manifest.permission.ACCESS_COARSE_LOCATION
            }
        ),
        // Android 13+ (API 33) requires this separately before ANY
        // notification can be shown, the foreground-service one included.
        // Without it the service can start with no visible notification at
        // all — silently breaking the "tracking is always visible" guarantee
        // this app exists to provide. So: notification permission is
        // requested FIRST, and a denial stops tracking from starting rather
        // than letting it run invisibly.
        @Permission(
            alias = "notifications",
            strings = { android.Manifest.permission.POST_NOTIFICATIONS }
        ),
        // Android 10+ (API 29) requires this, separate from "location" above
        // and only requestable after it, for location updates to keep
        // arriving once the employee switches away from the app or locks the
        // screen — otherwise tracking would silently stop working the moment
        // the app isn't the one in front, despite the notification still
        // (misleadingly) showing "active". Best-effort: a denial doesn't
        // block starting, since the foreground service still gets updates
        // while the app itself is in the foreground.
        @Permission(
            alias = "backgroundLocation",
            strings = { android.Manifest.permission.ACCESS_BACKGROUND_LOCATION }
        )
    }
)
public class GpsBackgroundPlugin extends Plugin {

    @PluginMethod
    public void start(PluginCall call) {
        String token = call.getString("token");
        if (token == null || token.isEmpty()) {
            call.reject("token is required");
            return;
        }
        if (needsNotificationPermission()) {
            saveCall(call);
            requestPermissionForAlias("notifications", call, "notificationsPermsCallback");
            return;
        }
        proceedToLocationPermission(call);
    }

    private boolean needsNotificationPermission() {
        return Build.VERSION.SDK_INT >= 33 // Build.VERSION_CODES.TIRAMISU
                && getPermissionState("notifications") != com.getcapacitor.PermissionState.GRANTED;
    }

    @PermissionCallback
    private void notificationsPermsCallback(PluginCall call) {
        if (needsNotificationPermission()) {
            call.reject("Bildirishnoma ruxsati berilmadi — kuzatuv doim ko'rinib turishi " +
                    "shart bo'lgani uchun bildirishnomasiz boshlanmaydi");
            return;
        }
        proceedToLocationPermission(call);
    }

    private void proceedToLocationPermission(PluginCall call) {
        if (getPermissionState("location") != com.getcapacitor.PermissionState.GRANTED) {
            saveCall(call);
            requestPermissionForAlias("location", call, "locationPermsCallback");
            return;
        }
        proceedToBackgroundLocationPermission(call);
    }

    @PermissionCallback
    private void locationPermsCallback(PluginCall call) {
        if (getPermissionState("location") != com.getcapacitor.PermissionState.GRANTED) {
            call.reject("Location permission was not granted");
            return;
        }
        proceedToBackgroundLocationPermission(call);
    }

    private void proceedToBackgroundLocationPermission(PluginCall call) {
        if (Build.VERSION.SDK_INT >= 29 // Build.VERSION_CODES.Q
                && getPermissionState("backgroundLocation") != com.getcapacitor.PermissionState.GRANTED) {
            saveCall(call);
            requestPermissionForAlias("backgroundLocation", call, "backgroundLocationPermsCallback");
            return;
        }
        finishStarting(call);
    }

    @PermissionCallback
    private void backgroundLocationPermsCallback(PluginCall call) {
        // Best-effort: proceed either way (see the comment on the
        // backgroundLocation @Permission above).
        finishStarting(call);
    }

    private void finishStarting(PluginCall call) {
        startServiceWithToken(call.getString("token"), call.getString("title"));
        JSObject ret = new JSObject();
        ret.put("started", true);
        call.resolve(ret);
    }

    @PluginMethod
    public void stop(PluginCall call) {
        Intent intent = new Intent(getContext(), LocationTrackingService.class);
        getContext().stopService(intent);
        JSObject ret = new JSObject();
        ret.put("stopped", true);
        call.resolve(ret);
    }

    private void startServiceWithToken(String token, String title) {
        Intent intent = new Intent(getContext(), LocationTrackingService.class);
        intent.putExtra("token", token);
        if (title != null && !title.isEmpty()) {
            intent.putExtra("title", title);
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            getContext().startForegroundService(intent);
        } else {
            getContext().startService(intent);
        }
    }
}

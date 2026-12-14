package com.ahmad.englishhub;

import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import android.content.Context;

@CapacitorPlugin(name = "GlowProgress")
public class GlowProgressPlugin extends Plugin {
    @PluginMethod public void update(PluginCall call) {
        Context c = getContext();
        var p = c.getSharedPreferences("glow.widget",Context.MODE_PRIVATE);
        p.edit().putInt("xp", Math.max(0,call.getInt("xp",0)))
          .putInt("streak", Math.max(0,call.getInt("streak",0)))
          .putString("lastDay", call.getString("lastDay",""))
          .putString("today", call.getString("today",""))
          .putInt("todayXP", Math.max(0,call.getInt("todayXP",0)))
          .putInt("lessons", Math.max(0,call.getInt("lessons",0)))
          .putInt("total", Math.max(0,call.getInt("total",0)))
          .putString("theme", call.getString("theme","violet")).apply();
        GlowWidgetProvider.refresh(c);
        call.resolve();
    }
}

package com.ahmad.englishhub;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.widget.RemoteViews;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

public class GlowWidgetProvider extends AppWidgetProvider {
    static final DateTimeFormatter DAY = DateTimeFormatter.ofPattern("EEE MMM dd uuuu",Locale.US);
    static void refresh(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        for (int id : m.getAppWidgetIds(new ComponentName(c,GlowWidgetProvider.class))) m.updateAppWidget(id,views(c));
    }
    @Override public void onUpdate(Context c,AppWidgetManager m,int[] ids) {
        for(int id : ids) m.updateAppWidget(id,views(c));
    }
    @Override public void onReceive(Context c, Intent i) {
        super.onReceive(c,i);
        if (Intent.ACTION_DATE_CHANGED.equals(i.getAction()) || Intent.ACTION_TIMEZONE_CHANGED.equals(i.getAction()) || Intent.ACTION_TIME_CHANGED.equals(i.getAction())) refresh(c);
    }
    static RemoteViews views(Context c) {
        var s=c.getSharedPreferences("glow.widget",Context.MODE_PRIVATE);
        LocalDate now=LocalDate.now();
        String last=s.getString("lastDay","");
        int streak=(DAY.format(now).equals(last)||DAY.format(now.minusDays(1)).equals(last))?s.getInt("streak",0):0;
        int xp=DAY.format(now).equals(s.getString("today",""))?s.getInt("todayXP",0):0;
        var v=new RemoteViews(c.getPackageName(),R.layout.glow_widget);
        String theme=s.getString("theme","violet");
        boolean light="paper".equals(theme)||"day".equals(theme);
        int bg=switch(theme){case "paper" -> 0xfff6f1fc;case "day" -> 0xffe6f5e9;case "ocean" -> 0xff132931;default -> 0xff241941;};
        int text=light?0xff291e3c:Color.WHITE;
        v.setInt(R.id.glow_widget_root,"setBackgroundColor",bg);
        for (int id : new int[]{R.id.glow_widget_title,R.id.glow_widget_streak,R.id.glow_widget_stats}) v.setTextColor(id,text);
        v.setTextViewText(R.id.glow_widget_streak,c.getResources().getQuantityString(R.plurals.glow_streak,streak,streak));
        v.setTextViewText(R.id.glow_widget_stats,c.getString(R.string.glow_widget_stats,Math.min(xp,20),s.getInt("lessons",0),s.getInt("total",0)));
        v.setProgressBar(R.id.glow_widget_bar,20,Math.min(xp,20),false);
        var open=new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        v.setOnClickPendingIntent(R.id.glow_widget_root,PendingIntent.getActivity(c,0,open,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT));
        return v;
    }
}

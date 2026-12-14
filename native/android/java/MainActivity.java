package com.ahmad.englishhub;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;
import androidx.activity.OnBackPressedCallback;

public class MainActivity extends BridgeActivity {
    @Override public void onCreate(Bundle state) {
        registerPlugin(GlowProgressPlugin.class);
        registerPlugin(GlowSpeechPlugin.class);
        super.onCreate(state);
        getOnBackPressedDispatcher().addCallback(this,new OnBackPressedCallback(true) {
            @Override public void handleOnBackPressed() {
                if(getBridge()==null||getBridge().getWebView()==null){leave();return;}
                getBridge().getWebView().evaluateJavascript("(()=>{if(window.glowBack?.())return true;if(location.pathname.endsWith('/classic.html')){location.assign('index.html');return true;}return false;})()",used->{if(!"true".equals(used))leave();});
            }
            private void leave(){setEnabled(false);try{getOnBackPressedDispatcher().onBackPressed();}finally{setEnabled(true);}}
        });
    }
}

package com.ahmad.englishhub;

import android.Manifest;
import android.content.Intent;
import android.os.Bundle;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;
import java.util.ArrayList;
import java.util.Locale;
import android.speech.tts.TextToSpeech;

@CapacitorPlugin(name="GlowSpeech",permissions={@Permission(alias="mic",strings={Manifest.permission.RECORD_AUDIO})})
public class GlowSpeechPlugin extends Plugin {
    private TextToSpeech voice;
    private boolean ready=false;
    @Override public void load(){getActivity().runOnUiThread(()->voice=new TextToSpeech(getContext(),status->{ready=status==TextToSpeech.SUCCESS&&voice!=null&&voice.setLanguage(Locale.UK)>=TextToSpeech.LANG_AVAILABLE;}));}
    @PluginMethod public void say(PluginCall c){getActivity().runOnUiThread(()->{var result=new JSObject();boolean ok=false;if(ready&&voice!=null){voice.setSpeechRate(c.getFloat("rate",1f));ok=voice.speak(c.getString("text",""),TextToSpeech.QUEUE_FLUSH,null,"glow")!=TextToSpeech.ERROR;}result.put("ok",ok);c.resolve(result);});}
    @PluginMethod public void silence(PluginCall c){getActivity().runOnUiThread(()->{if(voice!=null)voice.stop();c.resolve();});}
    private SpeechRecognizer recognizer;
    private PluginCall active;
    private String requested = "";
    @PluginMethod public void start(PluginCall call) {
        getActivity().runOnUiThread(()->{
            cancelActive();
            requested=call.getString("id","");
            if(getPermissionState("mic")==PermissionState.GRANTED) startListening(call);
            else requestPermissionForAlias("mic",call,"permissionResult");
        });
    }
    @PermissionCallback private void permissionResult(PluginCall call) {
        if(!requested.equals(call.getString("id",""))) { reply(call,"","aborted"); return; }
        if(getPermissionState("mic")==PermissionState.GRANTED) startListening(call);
        else reply(call,"","not-allowed");
    }
    private void startListening(PluginCall call) {
        if(!SpeechRecognizer.isRecognitionAvailable(getContext())) { reply(call,"","service-not-allowed"); return; }
        try {
            var current=SpeechRecognizer.createSpeechRecognizer(getContext());
            recognizer=current; active=call;
            current.setRecognitionListener(new RecognitionListener(){
                public void onReadyForSpeech(Bundle x){} public void onBeginningOfSpeech(){} public void onRmsChanged(float x){} public void onBufferReceived(byte[] b){} public void onEndOfSpeech(){} public void onPartialResults(Bundle x){} public void onEvent(int x, Bundle b){}
                public void onError(int e){ finish(current,"",switch(e){case SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS->"not-allowed";case SpeechRecognizer.ERROR_NO_MATCH,SpeechRecognizer.ERROR_SPEECH_TIMEOUT->"no-speech";case SpeechRecognizer.ERROR_NETWORK,SpeechRecognizer.ERROR_NETWORK_TIMEOUT->"network";case SpeechRecognizer.ERROR_AUDIO->"audio-capture";default->"service-not-allowed";}); }
                public void onResults(Bundle b){ArrayList<String> matches=b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);finish(current,matches==null||matches.isEmpty()?"":matches.get(0),"");}
            });
            var i=new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE,"en-GB");
            i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS,1);
            current.startListening(i);
        } catch(RuntimeException err){ if(recognizer!=null)finish(recognizer,"","service-not-allowed");else reply(call,"","service-not-allowed"); }
    }
    private void finish(SpeechRecognizer current,String text,String err){if(recognizer!=current)return;var call=active;active=null;recognizer=null;current.destroy();if(call!=null)reply(call,text,err);}
    private void cancelActive(){if(recognizer!=null){var r=recognizer;finish(r,"","aborted");}}
    @PluginMethod public void stop(PluginCall c){getActivity().runOnUiThread(()->{if(requested.equals(c.getString("id",""))){if(recognizer!=null)recognizer.stopListening();else requested="";}c.resolve();});}
    @PluginMethod public void cancel(PluginCall c){getActivity().runOnUiThread(()->{if(requested.equals(c.getString("id",""))){requested="";cancelActive();}c.resolve();});}
    @Override protected void handleOnPause(){if(recognizer!=null){requested="";cancelActive();}}
    @Override protected void handleOnDestroy(){requested="";cancelActive();if(voice!=null){voice.shutdown();voice=null;}}
    static void reply(PluginCall c,String text,String err){var obj=new JSObject();obj.put("text",text);obj.put("error",err);c.resolve(obj);}
}

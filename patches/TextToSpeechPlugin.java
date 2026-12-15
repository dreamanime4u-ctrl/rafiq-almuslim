package __PKG__;

import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.Locale;

@CapacitorPlugin(name = "TextToSpeech")
public class TextToSpeechPlugin extends Plugin {
  private TextToSpeech engine;
  private boolean ready = false;

  @PluginMethod
  public void speak(PluginCall call) {
    String text = call.getString("text", "");
    String language = call.getString("lang", "ar-SA");
    if (text == null || text.trim().isEmpty()) {
      call.reject("النص المطلوب قراءته فارغ");
      return;
    }

    if (engine != null && ready) {
      speakNow(call, text, language);
      return;
    }

    if (engine != null) {
      engine.shutdown();
      engine = null;
      ready = false;
    }

    engine = new TextToSpeech(getContext().getApplicationContext(), status -> {
      if (status != TextToSpeech.SUCCESS) {
        ready = false;
        call.reject("تعذر تشغيل محرك تحويل النص إلى كلام على الهاتف");
        return;
      }
      ready = true;
      speakNow(call, text, language);
    });
  }

  private void speakNow(PluginCall call, String text, String language) {
    if (engine == null || !ready) {
      call.reject("محرك القراءة الصوتية غير جاهز");
      return;
    }

    Locale locale = Locale.forLanguageTag(language == null ? "ar-SA" : language);
    int availability = engine.setLanguage(locale);
    if (availability == TextToSpeech.LANG_MISSING_DATA ||
        availability == TextToSpeech.LANG_NOT_SUPPORTED) {
      call.reject("صوت اللغة العربية غير مثبت. ثبّت بيانات اللغة العربية في إعدادات تحويل النص إلى كلام.");
      return;
    }

    engine.setSpeechRate(0.88f);
    String utteranceId = "dhikr-" + System.nanoTime();
    engine.setOnUtteranceProgressListener(new UtteranceProgressListener() {
      @Override
      public void onStart(String id) {}

      @Override
      public void onDone(String id) {
        if (utteranceId.equals(id)) call.resolve();
      }

      @Override
      public void onError(String id) {
        if (utteranceId.equals(id)) call.reject("تعذرت قراءة الذكر صوتياً");
      }

      @Override
      public void onStop(String id, boolean interrupted) {
        if (utteranceId.equals(id)) call.resolve();
      }
    });
    int result = engine.speak(text, TextToSpeech.QUEUE_FLUSH, null, utteranceId);
    if (result == TextToSpeech.ERROR) call.reject("تعذرت قراءة الذكر صوتياً");
  }

  @PluginMethod
  public void stop(PluginCall call) {
    if (engine != null) engine.stop();
    call.resolve();
  }

  @Override
  protected void handleOnDestroy() {
    if (engine != null) {
      engine.stop();
      engine.shutdown();
      engine = null;
      ready = false;
    }
    super.handleOnDestroy();
  }
}

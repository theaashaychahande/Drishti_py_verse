import time
import threading
from queue import Queue, Empty
import subprocess

class DrishtiVoiceNarrator:
    def __init__(self):
        self._queue = Queue()
        self._worker = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker.start()
        self._last_spoken_time = 0
        self._cooldown_period = 2
        
    def setup_voice(self):
        pass
    
    def speak(self, text):
        print(f"[DEBUG] Voice narrator speak() called with: {text}")
        if not text:
            print("[DEBUG] Empty text, returning")
            return
        
        current_time = time.time()
        time_since_last = current_time - self._last_spoken_time
        print(f"[DEBUG] Time since last speak: {time_since_last}, cooldown period: {self._cooldown_period}")
        if time_since_last < self._cooldown_period:
            print(f"[DEBUG] Cooldown period active, skipping.")
            return
        print("[DEBUG] Cooldown check passed")
            
        try:
            while True:
                self._queue.get_nowait()
        except Empty:
            pass
        print("[DEBUG] Adding text to queue")
        self._queue.put(text)

    def _worker_loop(self):
        while True:
            text = self._queue.get()
            try:
                print(f"[SPEAKER] Speaking: {text}")
                escaped_text = text.replace("'", "''")
                ps_cmd = (
                    "Add-Type -AssemblyName System.Speech; "
                    "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                    "$s.Rate = -1; $s.Volume = 100; "
                    "$s.Speak('{}')".format(escaped_text)
                )
                print(f"[SPEAKER] TTS cmd: {ps_cmd}")
                result = subprocess.run([
                    "powershell", "-NoProfile", "-NonInteractive", "-Command", ps_cmd
                ], check=False, shell=True, capture_output=True, text=True)
                print(f"[SPEAKER] TTS return code: {result.returncode}")
                if result.stdout:
                    print(f"[SPEAKER] TTS stdout: {result.stdout}")
                if result.stderr:
                    print(f"[SPEAKER] TTS stderr: {result.stderr}")
                print("[SPEAKER] TTS completed")
                self._last_spoken_time = time.time()
            except Exception as e:
                print(f"TTS error: {e}")
            finally:
                time.sleep(0.05)
    
    def narrate_environment(self, objects, text):
        if objects:
            self.speak(f"I see {', '.join(objects)}")
            return f"I see {', '.join(objects)}"
        elif text:
            self.speak("Text detected")
            return "Text detected"
        return ""
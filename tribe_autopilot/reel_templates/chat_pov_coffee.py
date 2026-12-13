"""Chat-POV-Variante "Heute ist Coffee Walk" (13.12.2026): gleiche Mechanik wie chat_pov.py,
nur andere Texte und Fotos. Aufruf wie chat_pov.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_pov as c

c.HOOK_TAG = "HEUTE · COFFEE WALK"
c.HOOK = "Sonntagmorgen."
c.MSGS = [("L", "img:wandern-gruppe-ausblick.jpg"),
          ("L", "Heute jemand Lust auf Kaffee und ne Runde laufen?"),
          ("R", "Würd gern, kenn aber noch keinen"),
          ("L", "Perfekt. Heute ist Coffee Walk!"),
          ("L", "img:cafe-tisch-gruppe.jpg"),
          ("L", "Kaffee holen, laufen, quatschen. Allein kommen ist ausdrücklich erlaubt."),
          ("L", "img:wandern-selfie-baum.jpg"),
          ("R", "Okay. Ich lauf mit!"),
          ("L", "Den Treffpunkt stimmen wir in der Community ab")]
c.END_LINES = ("Heute ist", "Coffee Walk", "Kaffee, laufen, neue Leute kennenlernen.")

if __name__ == "__main__":
    c.main(sys.argv[1])

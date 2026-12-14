"""Story-Balken-Variante "Neu in der Stadt?" (14.12.2026, Montag frei): gleiche Mechanik wie
story_balken.py, Frage-Hook statt Ansage, Stempel nummeriert statt Datum (die Fotos sind nicht von heute).
Aufruf wie story_balken.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_balken as s

s.HOOK = ("Neu in", "der Stadt?")
s.TAG = "THE TRIBE · BIELEFELD & MÜNSTER"
s.SEGS = [("party-selfie-1.jpg", 0.42, False, "Niemand zum Ausgehen?", "N° 01"),
          ("bar-tisch-lachen.jpg", 0.45, False, "Hier findest du Leute.", "N° 02"),
          ("rooftop-gruppe.jpg", 0.45, False, "Allein kommen? Gerne.", "N° 03"),
          ("wandern-gruppe-ausblick.jpg", 0.45, True, "Jede Woche ist was los.", "N° 04")]
s.END = ("NEU HIER?", "Komm", "einfach mit.", "Events finden. Leute finden. Rausgehen.",
         "Bielefeld & Münster · kostenlos", "WhatsApp-Community", "Link in Bio",
         "Schick das jemandem, der neu hier ist.")

if __name__ == "__main__":
    s.main(sys.argv[1])

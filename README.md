# Aktepe Evening News

Content for a family TV app: a daily evening news edition with read-aloud audio, the 500 most common words in the Quran, and a daily verse and hadith.

- `live` branch: today's edition (`latest.json`) and its recordings. Replaced every day.
- `quran/words`: one picture per word, most common first.
- `quran/pairs`: the Arabic text of the daily verses and hadith.
- `quran/scenes`: illustrations for the daily verses and hadith.
- `quran/daily`: older Arabic pictures, used by version 2.0 of the app.
- `tools/publish.py`: publishes an edition.

## Sources
- Word counts: Quranic Arabic Corpus morphology, via [quran-morphology](https://github.com/mustafa0x/quran-morphology).
- Sample verse translations: English Translation, Rowwad Translation Center, [QuranEnc.com](https://quranenc.com/en/browse/english_rwwad), v1.0.22, unchanged.
- Verse of the day: translations and recitation are fetched from Quran.com when the TV shows them.
- Hadith: Arabic text and numbers checked against [hadith-api](https://github.com/fawazahmed0/hadith-api), numbered as on [Sunnah.com](https://sunnah.com).
- Arabic font: Amiri Quran, SIL Open Font License.
- News is written from the outlets named in each story. The recordings use an AI voice.

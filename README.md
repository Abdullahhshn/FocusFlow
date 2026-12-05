# FocusFlow

Windows için yerel çalışan odak ve zaman takip uygulaması (Python, PySide6, SQLite).

## Özellikler
- Aktif uygulamayı otomatik algılar, uygulama başına süre tutar
- Boşta kalma, ekran kilidi ve uyku süresini saymaz
- Pomodoro ve serbest odak oturumları, mola bildirimleri
- Günlük odak ve çalışma hedefleri, hedef geçmişi
- Haftalık ve aylık raporlar, önceki dönemle karşılaştırma
- Kategoriler, uygulama kuralları, takip dışı uygulamalar
- Sistem tepsisi, Windows ile otomatik başlama, karanlık tema

## Kurulum (Windows 10/11)
1. Python 3.12+ kurun ("Add python.exe to PATH" işaretli).
2. `setup.bat` (bir kez)
3. `run.bat`

EXE üretmek için `build.bat`; çıktı `dist\FocusFlow.exe`.
EXE'yi kalıcı bir klasöre taşıyıp bir kez çalıştırın: otomatik başlatma yolu o konuma yazılır.

Pencereyi kapatmak uygulamayı kapatmaz. Çıkmak için tepsi simgesine sağ tıklayıp **Çıkış** deyin.

## Mimari
```
main.py                  giriş noktası, tek örnek kontrolü
app/controller.py        saniyelik motor (arayüzden bağımsız)
app/tracking/windows.py  Windows API (ctypes): aktif pencere, boşta, kilit
app/tracking/tracker.py  ölçümleri oturumlara çevirir
app/focus/pomodoro.py    odak ve mola durum makinesi
app/database/            SQLAlchemy modelleri ve repository
app/analytics.py         istatistikler
app/system/autostart.py  Windows başlangıç kaydı
app/ui/                  tema, ortak bileşenler, sayfalar
tests/                   birim testleri
```

## Gizlilik
Veriler `%LOCALAPPDATA%\FocusFlow` altında kalır, ağ bağlantısı yoktur.
Pencere başlıkları varsayılan olarak kaydedilmez; tuş vuruşları hiç kaydedilmez.

## Bilinen sınırlar
- Klavye/fare kullanmadan video izlemek, eşik dolunca "boşta" sayılır.
- Tarayıcıda site bazında ayrım yoktur; tarayıcı tek uygulama olarak sayılır.
- Kategori değişikliği geçmiş kayıtlara da yansır.
- Yönetici olarak çalışan bazı uygulamaların adı okunamayabilir.

## Testler
`.venv\Scripts\python -m pytest`
